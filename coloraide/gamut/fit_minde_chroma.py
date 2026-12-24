"""Fit by compressing chroma in LCh."""
from __future__ import annotations
import functools
from . import Fit, clip_channels
from ..cat import WHITES
from .. import util
import math
from .. import algebra as alg
from .tools import HUE_INDEPENDENT, adaptive_lightness
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:  #pragma: no cover
    from ..color import Color

XYZ = 'xyz-d65'
WHITE = util.xy_to_xyz(WHITES['2deg']['D65'])
BLACK = [0.0, 0.0, 0.0]


@functools.lru_cache(maxsize=10)
def calc_epsilon(jnd: float) -> float:
    """Calculate the epsilon to 2 degrees smaller than the specified JND."""

    return (1 * 10.0 ** (alg.order(jnd) - 2))


def minde_chroma(
    color: Color,
    space: str,
    *,
    pspace: str = 'oklch',
    jnd: float = 0.02,
    de_options: dict[str, Any] | None = None,
    adaptive: float = 0.0,
    adaptive_mode: str = HUE_INDEPENDENT,
    min_convergence: float = 0.0001
) -> None:
    """
    Gamut map a color by reducing chroma with MINDE.

    Adjust chroma (using binary search) which helps preserve perceptual hue and lightness.
    Compress chroma until we are right at the JND edge while still out of gamut.
    Raise the lower chroma bound while we are in gamut or outside of gamut but still under the JND.
    Lower the upper chroma bound anytime we are out of gamut and above the JND.
    Too far under the JND we'll reduce chroma too aggressively.

    With a JND of zero, no distance checks are performed and the result is the closest out of gamut
    sample, clipped, so that the result lies on the gamut surface.

    The color is updated in place.
    """

    # Identify the perceptual space and determine if it is rectangular or polar
    polar = color.CS_MAP[pspace].is_polar()
    orig = color.space()
    mapcolor = color.convert(pspace, norm=False) if orig != pspace else color.clone().normalize(nans=False)
    gamutcolor = mapcolor.convert(space, norm=False)
    if polar:
        l, c, h = mapcolor._space.indexes()
    else:
        l, a, b = mapcolor._space.indexes()
    lightness = mapcolor[l]
    sdr = gamutcolor._space.DYNAMIC_RANGE == 'sdr'
    epsilon = calc_epsilon(jnd)

    if de_options is None:
        de_options = {"method": "ok"}

    temp = color.new(XYZ, WHITE, mapcolor[-1]).convert(pspace, in_place=True)
    max_light = temp[l]

    # Return white or black if lightness is out of dynamic range for lightness.
    # Extreme light case only applies to SDR, but dark case applies to all ranges.
    if not adaptive:
        if sdr and (lightness >= max_light or math.isclose(lightness, max_light, abs_tol=1e-6)):
            clip_channels(color.update(temp))
            return
        elif lightness <= temp.update(XYZ, BLACK, mapcolor[-1])[l]:
            clip_channels(color.update(temp))
            return

        low = 0.0
        high, hue = (mapcolor[c], mapcolor[h]) if polar else alg.rect_to_polar(mapcolor[a], mapcolor[b])
    else:
        chroma, hue = (mapcolor[c], mapcolor[h]) if polar else alg.rect_to_polar(mapcolor[a], mapcolor[b])
        light = mapcolor[l]
        alight = adaptive_lightness(
            color, pspace, space, (light, chroma, hue), max_light, adaptive, adaptive_mode
        )
        achroma = low = 0.0
        high = 1.0

    clip_channels(gamutcolor)

    # Adjust chroma if we are not under the JND yet.
    if not jnd or mapcolor.delta_e(gamutcolor, **de_options) > jnd:
        # Perform "in gamut" checks until we know our lower bound is no longer in gamut.
        lower_in_gamut = True

        # If high and low get too close to converging,
        # we need to quit in order to prevent infinite looping.
        while (high - low) > min_convergence:
            value = (high + low) * 0.5
            if not adaptive:
                if polar:
                    mapcolor[c] = value
                else:
                    mapcolor[a], mapcolor[b] = alg.polar_to_rect(value, hue)
            else:
                mapcolor[l], c_ =  alg.lerp(alight, light, value), alg.lerp(achroma, chroma, value)
                if polar:
                    mapcolor[c] = c_
                else:
                    mapcolor[a], mapcolor[b] = alg.polar_to_rect(c_, hue)

            # Avoid doing expensive delta E checks if in gamut
            temp = mapcolor.convert(space, norm=False)
            if lower_in_gamut and temp.in_gamut(tolerance=0):
                low = value
            else:
                gamutcolor = temp
                clip_channels(gamutcolor)
                # Bypass distance check if JND is 0
                de = mapcolor.delta_e(gamutcolor, **de_options) if jnd else 0.0
                if de < jnd:
                    # Kick out as soon as we are close enough to the JND.
                    # Too far below and we may reduce chroma too aggressively.
                    if (jnd - de) < epsilon:
                        break

                    # Our lower bound is now out of gamut, so all future searches are
                    # guaranteed to be out of gamut. Now we just want to focus on tuning
                    # chroma to get as close to the JND as possible.
                    if lower_in_gamut:
                        lower_in_gamut = False
                    low = value
                else:
                    # We are still outside the gamut and outside the JND
                    high = value

    color.update(gamutcolor)


class MINDEChroma(Fit):
    """
    Chroma reduction with MINDE.

    This is the same as the CSS algorithm as described here: https://www.w3.org/TR/css-color-4/#binsearch.
    There are some small adjustments to handle HDR colors as the CSS algorithm assumes SDR color spaces.
    Additionally, this uses LCh instead of OkLCh, but we also offer a derived version that uses OkLCh.

    See `minde_chroma` for details.
    """

    NAME = "minde-chroma"
    JND = 0.02
    DE_OPTIONS: dict[str, Any] = {"method": "ok"}
    PSPACE = "oklch"
    MIN_CONVERGENCE = 0.0001

    def fit(
        self,
        color: Color,
        space: str,
        *,
        pspace: str | None = None,
        jnd: float | None = None,
        de_options: dict[str, Any] | None = None,
        adaptive: float = 0.0,
        adaptive_mode: str = HUE_INDEPENDENT,
        **kwargs: Any
    ) -> None:
        """Gamut mapping via CIELCh chroma."""

        minde_chroma(
            color,
            space,
            pspace=self.PSPACE if pspace is None else pspace,
            jnd=self.JND if jnd is None else jnd,
            de_options=self.DE_OPTIONS if de_options is None else de_options,
            adaptive=adaptive,
            adaptive_mode=adaptive_mode,
            min_convergence=self.MIN_CONVERGENCE
        )
