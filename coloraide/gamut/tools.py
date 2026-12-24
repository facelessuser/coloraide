"""Common gamut related tools."""
from __future__ import annotations
import math
from functools import lru_cache
from itertools import pairwise
from . import coerce_to_rgb
from .. import algebra as alg
from ..spaces import Space, Prism, Luminant, Labish, LChish
from ..types import Vector
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:  #pragma: no cover
    from ..color import Color

# The number of segments each edge is initially split into when looking for hue reversals
CUSP_SEGMENTS = 24
# Distance to step off an edge, as a ratio of the edge length, when checking if chroma increases inside a face
CUSP_STEP = 1e-4
# Iterations when searching for the extremum of a function
CUSP_ITER = 30
# How close, in degrees, the hue must be when solving for the cusp on an edge. This is more than sufficient for gamut
# mapping as the error in the cusp's lightness and chroma is well under 0.01% of the lightness of white.
CUSP_HUE_TOLERANCE = 1e-4
# Maximum iterations when solving for the cusp on an edge
CUSP_SOLVE_ITER = 50
INV_PHI = (math.sqrt(5) - 1) / 2

HUE_INDEPENDENT = 'hue-independent'
HUE_DEPENDENT = 'hue-dependent'


def adaptive_hue_independent(l: float, c: float, alpha: float = 0.05) -> float:
    """
    Calculate a hue independent lightness anchor for the chroma compression.

    https://bottosson.github.io/posts/gamutclipping/#adaptive-%2C-hue-independent

    Copyright (c) 2021 Björn Ottosson

    Permission is hereby granted, free of charge, to any person obtaining a copy of
    this software and associated documentation files (the "Software"), to deal in
    the Software without restriction, including without limitation the rights to
    use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
    of the Software, and to permit persons to whom the Software is furnished to do
    so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
    """

    ld = l - 0.5
    abs_ld = abs(ld)
    e1 = 0.5 + abs_ld + alpha * c
    return 0.5 * (1 + alg.sgn(ld) * (e1 - math.sqrt(e1 ** 2 - 2.0 * abs_ld)))


def adaptive_hue_dependent(l: float, c: float, cusp: float, alpha: float = 0.05) -> float:
    """
    Calculate a hue dependent lightness anchor for the chroma compression using the lightness of the cusp.

    https://bottosson.github.io/posts/gamutclipping/#adaptive-%2C-hue-dependent

    This is a generalized form of `adaptive_hue_independent`, see it for license, and is equivalent if `cusp` is 0.5.
    """

    ld = l - cusp
    abs_ld = abs(ld)
    k = 2.0 * (1.0 - cusp if ld > 0 else cusp)
    e1 = 0.5 * k + abs_ld + alpha * c / k
    return cusp + 0.5 * (alg.sgn(ld) * (e1 - math.sqrt(e1 ** 2 - 2.0 * k * abs_ld)))


def adaptive_lightness(
    color: Color,
    space: str,
    gamut: str,
    coords: tuple[float, float, float],
    max_light: float,
    alpha: float,
    mode: str
) -> float:
    """
    Calculate the lightness anchor for the given lightness, chroma, and hue.

    `max_light` is the lightness of SDR white. As the cusp can exceed this in an HDR gamut, the hue dependent approach
    is relative to the lightness of the gamut's white instead.
    """

    if mode not in (HUE_INDEPENDENT, HUE_DEPENDENT):
        raise ValueError(f"'{mode}' is not a valid adaptive lightness mode")

    l, c, h = coords
    c = max(c, 0.0)

    if mode == HUE_DEPENDENT:
        try:
            finder = get_cusp_finder(type(color), space, gamut)
        except ValueError:
            # The gamut is not an RGB gamut, so there is no way to find the cusp
            pass
        else:
            cusp = finder.find(h * finder.scale)[0] / finder.max_light
            if 0.0 < cusp < 1.0:
                return adaptive_hue_dependent(
                    l / finder.max_light, c / finder.max_light, cusp, alpha
                ) * finder.max_light

    # Either this was requested, or there is no usable cusp
    return adaptive_hue_independent(l / max_light, c / max_light, alpha) * max_light


def hue_diff(h1: float, h2: float) -> float:
    """Get the signed, shortest angular distance from `h2` to `h1`."""

    return (h1 - h2 + 180.0) % 360.0 - 180.0


def ease(t: float) -> float:
    """
    Ease in and out of the ends of an edge.

    Many perceptual spaces apply something close to a cube root to the RGB response, so hue can change almost
    instantaneously as a channel leaves zero. Easing along the edge cubically makes hue change much more evenly.
    This both exposes hue reversals that hide close to the corners and helps the solver converge.
    """

    return 4.0 * t ** 3 if t < 0.5 else 1.0 - 4.0 * (1.0 - t) ** 3


def find_peak(a: float, b: float, f: Callable[[float], float]) -> float:
    """Find the input that yields the peak within the range using a golden section search."""

    x1 = b - (b - a) * INV_PHI
    x2 = a + (b - a) * INV_PHI
    f1 = f(x1)
    f2 = f(x2)
    for _ in range(CUSP_ITER):
        if f1 > f2:
            b, x2, f2 = x2, x1, f1
            x1 = b - (b - a) * INV_PHI
            f1 = f(x1)
        else:
            a, x1, f1 = x1, x2, f2
            x2 = a + (b - a) * INV_PHI
            f2 = f(x2)
    return x1 if f1 > f2 else x2


class CuspFinder:
    """
    Find the cusp, for any hue, of an RGB gamut in a given Lab-ish or LCh-ish space.

    With hue held constant, chroma can only peak on the surface of the RGB cube, and it is almost always found where
    one channel is at its maximum and another is at its minimum. This describes a path along 6 of the cube's edges:
    red -> yellow -> green -> cyan -> blue -> magenta -> red. Finding the cusp then only requires finding where the
    path crosses the hue.

    There are two complications:

    1.  Hue can reverse direction along the path, so the path can cross a hue more than once. To account for this, the
        path is split at each reversal ensuring every segment crosses a given hue no more than once.
    2.  In some spaces, chroma may continue to increase just off the path, inside one of the neighboring faces. Segments
        are tested for this up front so that only the hues that need it must search the face.

    The path only has to be evaluated once per combination of space and gamut. Segments are indexed by hue so that only
    the few that are near a given hue need to be considered.
    """

    def __init__(self, color: type[Color], space: Space, rgb: Space, name: str, mn: float, mx: float) -> None:
        """Initialize."""

        self.color = color
        self.polar = space.is_polar()
        self.indexes = space.indexes()
        # Not all spaces specify hue in degrees
        self.scale = 360.0 / space.channels[self.indexes[2]].high if self.polar else 1.0
        self.coerced = rgb if rgb.NAME != name else None
        self.chain = color._get_convert_chain(
            rgb if self.coerced is None else color.CS_MAP[name],
            space.NAME
        )
        self.mn = mn
        self.mx = mx
        # Subtractive spaces have white and black reversed
        self.max_light = max(self.lch([x] * 3)[0] for x in (0.0, 1.0))
        self.segments = []  # type: list[tuple[int, float, float, float, float, bool]]
        for edge in range(6):
            self.add_edge(edge)

        # Index the segments by which whole degrees of hue they touch
        self.lookup = [[] for _ in range(360)]  # type: list[list[tuple[int, float, float, float, float, bool]]]
        for segment in self.segments:
            h1 = segment[3]
            h2 = h1 + hue_diff(segment[4], h1)
            for i in range(math.floor(min(h1, h2) - 1e-9), math.floor(max(h1, h2) + 1e-9) + 1):
                self.lookup[i % 360].append(segment)

    def lch(self, unit: Vector) -> Vector:
        """
        Get the lightness, chroma, and hue of a point in the unit RGB cube.

        This is called many times, so follow the conversion chain directly (see `coloraide.convert.convert`) to avoid
        the overhead of creating color objects.
        """

        coords = [self.mn + (self.mx - self.mn) * x for x in unit]
        if self.coerced is not None:
            coords = self.coerced.to_base(coords)
        for a, b, direction, adapt in self.chain:
            if direction:
                if adapt:
                    coords = self.color.chromatic_adaptation(a.WHITE, b.WHITE, coords)
                coords = b.from_base(coords)
            else:
                coords = a.to_base(coords)
                if adapt:
                    coords = self.color.chromatic_adaptation(a.WHITE, b.WHITE, coords)
        l, c, h = (coords[i] for i in self.indexes)
        if not self.polar:
            c, h = alg.rect_to_polar(c, h)
        return [l, c, h * self.scale]

    @staticmethod
    def channels(edge: int) -> tuple[int, int, int]:
        """Get the channel index that varies along the edge, the one at the maximum, and the one at the minimum."""

        # Even edges increase the channel and odd edges decrease the channel
        high = ((edge + 1) // 2) % 3
        vary = (high + 1) % 3 if edge % 2 == 0 else (high + 2) % 3
        return vary, high, 3 - vary - high

    def point(self, edge: int, t: float, face: int = -1, depth: float = 0.0) -> Vector:
        """Get the point along the edge, optionally offset by some depth into one of its two neighboring faces."""

        vary, high, low = self.channels(edge)
        unit = [0.0] * 3
        unit[vary] = ease(t if edge % 2 == 0 else 1.0 - t)
        unit[high] = 1.0
        unit[low] = 0.0
        if face == high:
            unit[high] -= depth
        elif face == low:
            unit[low] += depth
        return unit

    def add_edge(self, edge: int) -> None:
        """Split an edge into segments whose hue only moves in one direction."""

        def hue(t: float) -> float:
            return self.lch(self.point(edge, t))[2]

        def turn(ref: float, sign: float) -> Callable[[float], float]:
            return lambda t: sign * hue_diff(hue(t), ref)

        ts = [i / CUSP_SEGMENTS for i in range(CUSP_SEGMENTS + 1)]
        hues = [hue(t) for t in ts]

        # If hue suddenly slows down, it may have reversed, and reversed back, between two samples. Take a closer look.
        steps = [abs(hue_diff(h2, h1)) for h1, h2 in pairwise(hues)]
        for i in range(CUSP_SEGMENTS - 2, 0, -1):
            if steps[i] < 0.5 * min(steps[i - 1], steps[i + 1]):
                extra = [alg.lerp(ts[i], ts[i + 1], j / 8) for j in range(1, 8)]
                ts[i + 1:i + 1] = extra
                hues[i + 1:i + 1] = [hue(t) for t in extra]

        # Insert the turning point where the hue changes direction.
        # The turn could be on either side of the sample where the change was noticed.
        knots = [(ts[0], hues[0])]
        for i in range(1, len(ts) - 1):
            prev = hue_diff(hues[i], hues[i - 1])
            if prev * hue_diff(hues[i + 1], hues[i]) < 0:
                sign = math.copysign(1.0, prev)
                ref = hues[i]
                t = find_peak(ts[i - 1], ts[i + 1], turn(ref, sign))
                if t > ts[i]:
                    knots.append((ts[i], hues[i]))
                knots.append((t, hue(t)))
                if t < ts[i]:
                    knots.append((ts[i], hues[i]))
            else:
                knots.append((ts[i], hues[i]))
        knots.append((ts[-1], hues[-1]))

        for (t1, h1), (t2, h2) in pairwise(knots):
            faces = {face for i in (0.05, 0.5, 0.95) for face in self.find_faces(edge, alg.lerp(t1, t2, i))}
            self.segments.append((edge, t1, t2, h1, h2, bool(faces)))

    def find_faces(self, edge: int, t: float) -> list[int]:
        """Find which of the neighboring faces, if any, gain chroma when stepping off the edge at the same hue."""

        vary, *faces = self.channels(edge)
        unit = self.point(edge, t)
        _, c, h = self.lch(unit)
        step = CUSP_STEP * (1 if unit[vary] < 0.5 else -1)
        unit[vary] += step
        _, c2, h2 = self.lch(unit)
        dh = hue_diff(h2, h)
        if not dh:  # pragma: no cover
            return []
        slope = (c2 - c) / dh

        # Determine the change in chroma after compensating for the change in hue.
        found = []
        for face in faces:
            _, c2, h2 = self.lch(self.point(edge, t, face, CUSP_STEP))
            if (c2 - c) - slope * hue_diff(h2, h) > 0:
                found.append(face)
        return found

    def search_face(self, edge: int, face: int, hue: float, best: Vector) -> Vector:
        """Search a face for more chroma."""

        def solve(depth: float) -> Vector:
            d = depth ** 3

            def f(t: float) -> float:
                return hue_diff(self.lch(self.point(edge, t, face, d))[2], hue)

            t = alg.solve_illinois(0.0, 1.0, f, atol=1e-10)[0]
            lch = self.lch(self.point(edge, 0.0 if math.isnan(t) else t, face, d))
            # Reject the result if the hue does not exist at this depth
            return lch if abs(hue_diff(lch[2], hue)) < 1e-6 else [0.0, -math.inf, 0.0]

        count = 8
        samples = [solve(i / count)[1] for i in range(1, count)]
        i = max(range(len(samples)), key=samples.__getitem__) + 1
        result = solve(find_peak((i - 1) / count, (i + 1) / count, lambda d: solve(d)[1]))
        return result if result[1] > best[1] else best

    def solve_edge(self, edge: int, t1: float, t2: float, d1: float, d2: float, hue: float) -> tuple[float, Vector]:
        """
        Solve for where an edge's segment crosses the hue.

        This uses the same approach as `algebra.solve_illinois`, but takes advantage of already knowing the difference
        in hue at both ends, and returns the coordinates of the solution so they do not have to be calculated again.
        """

        # The hue is at the end of the segment
        for t, d in ((t1, d1), (t2, d2)):
            if abs(d) <= CUSP_HUE_TOLERANCE:
                return t, self.lch(self.point(edge, t))

        side = 0
        for _ in range(CUSP_SOLVE_ITER):
            t = (d1 * t2 - d2 * t1) / (d1 - d2)
            lch = self.lch(self.point(edge, t))
            d = hue_diff(lch[2], hue)
            if abs(d) <= CUSP_HUE_TOLERANCE:
                break

            if (d < 0) == (d2 < 0):
                t2, d2 = t, d
                if side == -1:
                    d1 *= 0.5
                side = -1
            else:
                t1, d1 = t, d
                if side == 1:
                    d2 *= 0.5
                side = 1
        return t, lch

    def find(self, hue: float) -> Vector:
        """Find the lightness and chroma of the cusp."""

        best = [0.0, -math.inf, 0.0]
        search = []  # type: list[tuple[int, int]]
        for edge, t1, t2, h1, h2, check in self.lookup[math.floor(hue) % 360]:
            d1 = hue_diff(h1, hue)
            d2 = hue_diff(h2, hue)

            # Skip if the segment does not cross the hue, or if it only appears to by crossing on the opposite side.
            if d1 * d2 > 0 or abs(d1 - d2) >= 180.0:
                continue

            t, lch = self.solve_edge(edge, t1, t2, d1, d2, hue)
            if lch[1] > best[1]:
                best = lch
            if check:
                search.extend((edge, face) for face in self.find_faces(edge, t))

        for edge, face in search:
            best = self.search_face(edge, face, hue, best)

        return best[:2] if best[1] >= 0 else [math.nan, math.nan]


@lru_cache(maxsize=20)
def build_cusp_finder(color: type[Color], space: Space, gamut: Space, cat: str) -> CuspFinder:
    """Build and cache the cusp finder, `cat` only ensures we don't use results from a different CAT."""

    if not isinstance(space, (Labish, LChish)):
        raise ValueError(f"Cusps can only be found in Lab-ish and LCh-ish spaces, not '{space.NAME}'")

    name = gamut.NAME
    rgb = gamut  # type: Space | None
    if not isinstance(gamut, Prism) or isinstance(gamut, Luminant):
        rgb = coerce_to_rgb(gamut)
    # Spaces with unbounded channels, such as XYZ, have no gamut
    if rgb is None or not rgb.channels[0].bound:
        raise ValueError(f"'{name}' does not have an RGB gamut and cannot be coerced to one")

    # Prefer the linear version of the RGB space as it requires less work to convert.
    mn, mx = rgb.channels[0].low, rgb.channels[0].high
    linear = rgb.linear()
    if linear and linear in color.CS_MAP:
        subtractive = rgb.SUBTRACTIVE
        rgb = color.CS_MAP[linear]
        white = mn if subtractive != rgb.SUBTRACTIVE else mx
        mx = color(name, [white] * 3).convert(linear, in_place=True)[0]
        mn = rgb.channels[0].low
        name = linear

    return CuspFinder(color, space, rgb, name, mn, mx)


def get_cusp_finder(color: type[Color], space: str, gamut: str) -> CuspFinder:
    """Get the cusp finder for the space and gamut."""

    cs = color.CS_MAP[space]
    gs = color.CS_MAP[gamut]
    if gs.GAMUT_CHECK:
        gs = color.CS_MAP[gs.GAMUT_CHECK]
    return build_cusp_finder(color, cs, gs, color.CHROMATIC_ADAPTATION)


def find_cusp(color: type[Color], space: str, gamut: str, hue: float) -> Vector:
    """
    Find the cusp, the lightness and chroma where chroma is at its greatest, for a hue within an RGB gamut.

    This is for internal use by gamut mapping and is not part of the public API.

    `space` can be any Lab-ish or LCh-ish space and `gamut` any RGB space, or a space that can be treated as one.
    Hue should be in the units of the given space, and in degrees for Lab-ish spaces.

    The first call for a given space and gamut must evaluate the edges of the gamut and will be slower. Hues whose
    cusp is not found on an edge of the RGB cube will also be noticeably slower. A peak in chroma that is completely
    disconnected from the edges, which can occur with imaginary primaries or irregular spaces, will not be found.
    If the hue cannot be found at all, NaN will be returned for both lightness and chroma.
    """

    finder = get_cusp_finder(color, space, gamut)
    return finder.find(0.0 if math.isnan(hue) else hue * finder.scale)
