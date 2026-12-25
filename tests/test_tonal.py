"""Test tonal palettes."""
from coloraide import Color as Base
from coloraide.everything import ColorAll as Color
from coloraide.tonal import TONES
from . import util
import pytest
import unittest

SEEDS = ['gray', 'red', 'orange', 'yellow', 'green', 'cyan', 'blue', 'indigo', 'violet']
SPACES = [
    'oklch', 'oklab', 'lch', 'lab', 'lch-d65', 'lchuv', 'jzczhz', 'lch99o', 'cam16-jmh', 'cam16-ucs', 'hct', 'zcam-jmh',
    'evenlch', 'ictcp', 'ipt', 'igpgtg'
]
GAMUTS = ['srgb', 'display-p3', 'rec2020', 'prophoto-rgb', 'rec2100-linear', 'rec2100-pq', 'rec2100-hlg']
HDR = ['rec2100-pq', 'rec2100-hlg']


def tone(color):
    """Get the tone."""

    return color.convert('lab-d65')['l']


class TestTones(util.ColorAssertsPyTest):
    """Test tonal palettes."""

    @pytest.mark.parametrize('gamut', GAMUTS)
    @pytest.mark.parametrize('space', SPACES)
    def test_tone(self, space, gamut):
        """Test that tones are accurate, regardless of space and white point, and that colors are in gamut."""

        for seed in SEEDS:
            palette = Color(seed).tones(space=space, gamut=gamut)
            assert len(palette) == len(TONES)
            for t, c in zip(TONES, palette, strict=True):
                assert c.space() == gamut
                assert c.in_gamut()
                assert tone(c) == pytest.approx(t, abs=2e-4), (seed, t)

    @pytest.mark.parametrize('space', SPACES)
    def test_seed_tone(self, space):
        """Test that the original color is returned at its own tone."""

        for seed in SEEDS:
            color = Color(seed)
            result = color.tones([tone(color)], space=space)[0]
            assert color.delta_e(result, method='2000') < 0.01, seed

    @pytest.mark.parametrize('space', ['oklch', 'lch', 'lch-d65', 'jzczhz', 'hct', 'cam16-jmh'])
    def test_hue(self, space):
        """Test that hue is held in the specified space, avoiding near white where hue loses meaning."""

        for seed in SEEDS[1:]:
            hue = Color(seed).convert(space)['hue']
            for c in Color(seed).tones([20, 30, 40, 50, 60, 70, 80, 90], space=space):
                diff = abs(c.convert(space)['hue'] - hue) % 360
                assert min(diff, 360 - diff) < 1, seed

    @pytest.mark.parametrize('gamut', HDR)
    @pytest.mark.parametrize('space', ['oklch', 'lch', 'jzczhz', 'hct'])
    def test_hdr(self, space, gamut):
        """Test that HDR palettes match the SDR palette with the same primaries and do not exceed SDR white."""

        white = Color('white').convert(gamut)
        for seed in SEEDS:
            palette = Color(seed).tones(space=space, gamut=gamut)
            expected = Color(seed).tones(space=space, gamut='rec2020')
            for c1, c2 in zip(palette, expected, strict=True):
                assert max(c1[:-1]) <= white[0] + 1e-6, seed
                self.assertColorEqual(c1, c2.convert(gamut))
            self.assertColorEqual(palette[0], Color('black').convert(gamut))
            self.assertColorEqual(palette[-1], white)

    @pytest.mark.parametrize('gamut', ['srgb', 'rec2100-pq'])
    @pytest.mark.parametrize('space', ['oklch', 'hct', 'jzczhz'])
    @pytest.mark.parametrize('tone_space', ['oklch', 'oklab', 'oklrch', 'hct', 'jzazbz', 'cam16-jmh', 'ictcp', 'lch'])
    def test_tone_space(self, tone_space, space, gamut):
        """Test that tones are scaled between black and SDR white in the specified tone space."""

        l = Color.CS_MAP[tone_space].lightness_index()
        low, high = (Color(c).convert(tone_space)[l] for c in ('black', 'white'))
        for seed in SEEDS:
            palette = Color(seed).tones(space=space, gamut=gamut, tone_space=tone_space)
            for t, c in zip(TONES, palette, strict=True):
                actual = (c.convert(tone_space)[l] - low) / (high - low) * 100
                assert actual == pytest.approx(t, abs=2e-4), (seed, t)


class TestTonesAPI(util.ColorAsserts, unittest.TestCase):
    """Test the API."""

    def test_default(self):
        """Test defaults."""

        self.assertEqual(
            [c.to_string() for c in Base('blue').tones()],
            [c.to_string() for c in Base('blue').tones(TONES, space='oklch', gamut='srgb')]
        )

    def test_override_default_space(self):
        """Test overriding the default space."""

        class Custom(Base):
            TONAL = 'lch-d65'

        result = Custom('blue').tones([70])[0]
        self.assertIsInstance(result, Custom)
        self.assertColorEqual(result, Base('blue').tones([70], space='lch-d65')[0])

    def test_empty(self):
        """Test no tones."""

        self.assertEqual(Base('blue').tones([]), [])

    def test_order(self):
        """Test tones are returned in the order requested."""

        palette = Base('blue').tones([80, 20, 50])
        for t, c in zip([80, 20, 50], palette, strict=True):
            self.assertCompare(tone(c), t, 3)

    def test_ends(self):
        """Test that the ends are black and white, even when the gamut allows for chroma close to white."""

        for space, gamut in (('oklch', 'srgb'), ('jzczhz', 'prophoto-rgb'), ('hct', 'prophoto-rgb')):
            black, white = Color('red').tones([0, 100], space=space, gamut=gamut)
            self.assertColorEqual(black, Color(gamut, [0, 0, 0]))
            self.assertColorEqual(white, Color(gamut, [1, 1, 1]))

    def test_original_unchanged(self):
        """Test the original color is not modified."""

        color = Base('oklch(70% 0.2 30)')
        color.tones()
        self.assertColorEqual(color, Base('oklch(70% 0.2 30)'))

    def test_alpha(self):
        """Test alpha is preserved."""

        for c in Base('rgb(255 0 0 / 0.5)').tones():
            self.assertEqual(c['alpha'], 0.5)

    def test_undefined(self):
        """Test undefined channels are handled."""

        for t, c in zip(TONES, Base('oklch(none none none)').tones(), strict=True):
            self.assertCompare(tone(c), t, 3)

    def test_tone_space_default(self):
        """Test that CIELab D65 is the default tone space, and that HCT, which shares its lightness, matches it."""

        for tone_space in ('lab-d65', 'hct'):
            for c1, c2 in zip(Color('blue').tones(), Color('blue').tones(tone_space=tone_space), strict=True):
                self.assertColorEqual(c1, c2)

    def test_repeated_tones(self):
        """Test that repeated tones give equal, but independent colors."""

        c1, c2 = Base('blue').tones([50, 50])
        self.assertColorEqual(c1, c2)
        c1['red'] = 1
        self.assertNotEqual(c1, c2)

    def test_no_repeated_fits(self):
        """Test that the same color is never fit more than once."""

        fits = []

        class Counter(Base):
            def fit(self, *args, **kwargs):
                fits.append(tuple(self[:]))
                return super().fit(*args, **kwargs)

        Counter('blue').tones()
        self.assertEqual(len(fits), len(set(fits)))

    def test_bad_tone_space(self):
        """Test unsupported tone spaces."""

        for tone_space in ('srgb', 'hsl', 'xyz-d65'):
            with self.assertRaises(ValueError):
                Base('red').tones(tone_space=tone_space)

    def test_bad_space(self):
        """Test unsupported spaces."""

        for space in ('srgb', 'hsl', 'xyz-d65'):
            with self.assertRaises(ValueError):
                Base('red').tones(space=space)
