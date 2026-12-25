"""Tonal palettes."""
from __future__ import annotations
import math
from . import algebra as alg
from . import util
from .cat import WHITES
from .spaces import Labish, LChish
from .types import AnyColor
from collections.abc import Sequence

WHITE = util.xy_to_xyz(WHITES['2deg']['D65'])
BLACK = [0.0, 0.0, 0.0]

# CIELab D65 lightness gives tones with predictable contrast
TONE_SPACE = 'lab-d65'
TONES = (0, 5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 95, 98, 99, 100)
# Allowed deviation from the requested tone
TOLERANCE = 1e-4


def tonal_palette(
    color: AnyColor,
    tones: Sequence[float] | None,
    space: str,
    gamut: str,
    tone_space: str | None = None,
    tolerance: float | None = None
) -> list[AnyColor]:
    """
    Generate a tonal palette.

    Hue and chroma are taken from the color in the provided Lab-like or LCh-like space. Tone is the lightness of the
    tone space scaled such that black is 0 and SDR white is 100. As the lightness of the two spaces may not align, solve
    for the lightness that, after chroma is reduced to fit the gamut, yields the tone.
    """

    if tolerance is None:
        tolerance = TOLERANCE

    if tone_space is None:
        tone_space = TONE_SPACE

    for name in (space, tone_space):
        if not isinstance(color.CS_MAP[name], (Labish, LChish)):
            raise ValueError(f"Tonal palettes require a Lab-like or LCh-like color space, '{name}' is not supported")

    # Tones only cover the SDR range, but the peak white of an HDR gamut is well above SDR white. This keeps chroma from
    # being reduced as we approach SDR white. If the linear version of the gamut is limited to SDR, fit colors in it.
    fit_space = gamut
    target = color.CS_MAP[gamut]
    if target.DYNAMIC_RANGE == 'hdr':
        linear = target.linear()
        if linear in color.CS_MAP and color.CS_MAP[linear].DYNAMIC_RANGE == 'sdr':
            fit_space = linear

    seed = color.convert(space, norm=False)
    l = seed._space.lightness_index()  # type: ignore[attr-defined]
    black = color.new('xyz-d65', BLACK, seed[-1])
    white = color.new('xyz-d65', WHITE, seed[-1])
    low, high = black.convert(space)[l], white.convert(space)[l]

    tl = color.CS_MAP[tone_space].lightness_index()  # type: ignore[attr-defined]
    tone_low = black.convert(tone_space)[tl]
    tone_scale = 100 / (white.convert(tone_space)[tl] - tone_low)

    # Only lightness varies while solving, so remember the fitted color and tone for each lightness.
    # The ends of the search are needed for every tone, and the solution is needed again once found.
    cache = {}  # type: dict[float, tuple[AnyColor, float]]

    def fit(lightness: float) -> tuple[AnyColor, float]:
        """Set the lightness and reduce chroma to fit the gamut, returning the color and its tone."""

        result = cache.get(lightness)
        if result is None:
            c = seed.clone()
            c[l] = lightness
            c.fit(fit_space, method='raytrace', pspace=space)
            result = cache[lightness] = (c, (c.convert(tone_space, norm=False)[tl] - tone_low) * tone_scale)
        return result

    def difference(lightness: float, tone: float) -> float:
        """Get the difference between the actual tone and the target tone."""

        return fit(lightness)[1] - tone

    # A few spaces can yield the same tone at more than one lightness when fitting colors near a cusp.
    # Splitting the search at the original color ensures it is what is returned for its own tone.
    middle = alg.clamp(low if math.isnan(seed[l]) else seed[l], low, high)
    middle_tone = fit(middle)[1]

    palette = []
    for tone in (TONES if tones is None else tones):
        start, end = (middle, high) if tone >= middle_tone else (low, middle)
        lightness = alg.solve_illinois(start, end, difference, args=(tone,), rtol=0.0, atol=tolerance)[0]
        if not math.isnan(lightness):
            c = fit(lightness)[0]
        else:
            # The tone is beyond the ends. Chroma can cause the ends to fall just short of black or white.
            c = (black if tone < middle_tone else white).clone().fit(fit_space, method='raytrace', pspace=space)
        # Never return the cached color itself as it may be needed again.
        palette.append(c.clone().convert(gamut, in_place=True))
    return palette
