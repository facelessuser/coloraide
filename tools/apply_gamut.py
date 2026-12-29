"""Modify a picture by increasing chroma, tone mapping, and applying gamut mapping."""
from functools import lru_cache
from PIL import Image
from PIL import ImageCms
import time
import json
import argparse
import sys
import os

# We want to load ColorAide from the working directory to pick up the version under development
sys.path.insert(0, os.getcwd())

try:
    from coloraide_extras.everything import ColorAll as Color
except ImportError:
    from coloraide.everything import ColorAll as Color

GMAP = {}
TMAP = {}


def printt(t):
    """Print time."""

    print('Completed in: ', end='')
    s = t // 1e+9
    m = t // 1e+6
    u = t // 1000
    if s:
        s = t / 1e+9
        h = m = 0
        m = s // 60
        if m:
            s -= m * 60
            h = m // 60
            if h:
                m -= h * 60
        if h:
            print(f'{h} hours ', end='')
        if m:
            print(f'{m} minutes ', end='')
        print(f'{s} sec')
    elif m:
        print(f'{t / 1e+6} msec')
    elif u:
        print(f'{t / 1000} usec')
    else:
        print(f'{t} nsec')


class Radiance:
    """Radiance HDR image (`.hdr`). Pixels are linear RGB."""

    def __init__(self, img):
        """Read the image."""

        with open(img, 'rb') as f:
            if not f.readline().startswith(b'#?'):
                raise ValueError(f'{img} is not a Radiance HDR image')
            while line := f.readline().strip():
                if line.startswith(b'FORMAT=') and line != b'FORMAT=32-bit_rle_rgbe':
                    raise ValueError('Only RGBE is supported')
            size = f.readline().split()
            if len(size) != 4 or size[0] != b'-Y' or size[2] != b'+X':
                raise ValueError('Only images stored from top to bottom and left to right are supported')
            self.size = (int(size[3]), int(size[1]))
            data = f.read()

        self.rows = []
        width = self.size[0]
        at = 0
        for _ in range(self.size[1]):
            if data[at:at + 4] == bytes([2, 2, width >> 8, width & 255]) and 8 <= width < 32768:
                # Each channel is compressed separately
                at += 4
                channels = []
                for _ in range(4):
                    channel = bytearray()
                    while len(channel) < width:
                        count = data[at]
                        if count > 128:
                            channel += data[at + 1:at + 2] * (count - 128)
                            at += 2
                        else:
                            channel += data[at + 1:at + 1 + count]
                            at += 1 + count
                    channels.append(channel)
            else:
                row = data[at:at + width * 4]
                at += width * 4
                channels = [row[c::4] for c in range(4)]
            self.rows.append(channels)

    def __getitem__(self, pos):
        """Get the pixel."""

        r, g, b, e = (channel[pos[0]] for channel in self.rows[pos[1]])
        scale = 2 ** (e - 136) if e else 0
        return (r * scale, g * scale, b * scale)


@lru_cache(maxsize=1024 * 1024)
def apply_gamut_map(amount, p, gamut, scale=255):
    """Apply filter."""

    has_alpha = len(p) > 3
    color = Color(gamut, [x / scale for x in p[:3]], p[3] / 255 if has_alpha else 1)
    if amount:
        color.set('oklch.c', lambda c: c * amount)
    # Compress the brightness, this must be done before gamut mapping
    if TMAP:
        color.tonemap(**TMAP)
    # Fit the color back into the color gamut and return the results
    return tuple(round(x * 255) for x in color.convert('srgb').fit(**GMAP)[:4 if has_alpha else -1])


def process_pixels(source, pixels, size, amount, gamut, scale=255):
    """Process all pixels from the source."""

    start = time.perf_counter_ns()
    total = size[0] * size[1]
    factor = 100 / total
    i = j = 0
    print(f'Pixels: {total}')
    print('> 0%', end='\r')
    for i in range(size[0]):
        for j in range(size[1]):
            pixels[i, j] = apply_gamut_map(amount, source[i, j], gamut, scale)
        print(f'> {int((i * j) * factor)}%', end="\r")
    print('> 100%')
    t = time.perf_counter_ns() - start
    printt(t)


def save(im, output):
    """Save the image as sRGB."""

    im.save(output, icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(), quality=100)


def process_image(img, output, amount, gamut, exposure):
    """Process the image applying the requested filter."""

    if img.lower().endswith('.hdr'):
        source = Radiance(img)
        im = Image.new('RGB', source.size)
        process_pixels(source, im.load(), im.size, amount, gamut or 'srgb-linear', 2 ** -exposure)
        save(im, output)
        return

    with Image.open(img) as im:

        # Make sure we are writing in transparent mode for the opacity filter
        if im.format == 'PNG':
            if im.mode not in ('RGBA',):
                im = im.convert('RGBA')

        pixels = im.load()
        process_pixels(pixels, pixels, im.size, amount, gamut or 'srgb')
        save(im, output)


def parse_method(value):
    """Parse a method with optional parameters: `name:{"json": "parameters"}`."""

    name, _, options = value.partition(':')
    return {'method': name.strip(), **(json.loads(options) if options else {})}


def main():
    """Main."""

    parser = argparse.ArgumentParser(
        prog='apply_gamut.py',
        description=(
            'Apply gamut mapping to an image. '
            'Optionally force an artificial higher chroma to the image and/or tone map it before gamut mapping.'
        )
    )
    parser.add_argument('--input', '-i', help='Input image. Radiance HDR images (.hdr) are supported as well.')
    parser.add_argument('--output', '-o', help='Output name and location.')
    parser.add_argument('--amount', '-a', type=float, help='Amount to increase chroma.')
    parser.add_argument('--gamut', help="Photo's current gamut (default is srgb, or srgb-linear for .hdr images).")
    parser.add_argument('--gmap', '-g', default="clip", help="Specify GMA method to use (default is clip).")
    parser.add_argument(
        '--peak', '-p', type=float, help="Tone map the image using this peak luminance in cd/m^2 (default is off)."
    )
    parser.add_argument(
        '--tmap', '-t', default='bt2390',
        help=(
            "Specify tone mapping method to use with --peak (default is bt2390). "
            "Parameters can be added as JSON: 'bt2390:{\"blend\": 0.25}'."
        )
    )
    parser.add_argument(
        '--exposure', '-e', type=float, default=0.0,
        help="Exposure in stops, only for .hdr images. With no exposure, 1 is SDR white (default is 0)."
    )
    args = parser.parse_args()

    global GMAP, TMAP
    GMAP = parse_method(args.gmap)
    if args.peak is not None:
        TMAP = {'source': args.peak, **parse_method(args.tmap)}

    process_image(
        args.input,
        args.output,
        args.amount,
        args.gamut,
        args.exposure
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
