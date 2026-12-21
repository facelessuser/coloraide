"""
Gamut mapping by using OkLCh and a cubic solver.

MIT License

Copyright (c) 2021 Lea Verou, Chris Lilley

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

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
from __future__ import annotations
import math
from functools import lru_cache
from . import Fit, clip_channels
from .fit_minde_chroma import minde_chroma
from .fit_raytrace import get_conversion_matrices
from .. import util
from ..cat import WHITES, CAT
from .. import algebra as alg
from ..spaces import Space, RGBish
from ..types import VectorLike, Matrix
from ..spaces.oklab import OKLAB_TO_LMS3
from typing import Any, TYPE_CHECKING  # noqa: F401

if TYPE_CHECKING:  #pragma: no cover
    from ..color import Color

WHITE = util.xy_to_xyz(WHITES['2deg']['D65'])


def get_max_chroma(
    name: str,
    cs: Space,
    cat: str,
    adapt: CAT,
    l: float,
    h: float,
    mn: float = 0.0,
    mx: float = 1.0
) -> float:
    """
    Solve for the best chroma using the Cardano's Method, which is a precise, non-iterative Cubic solver.

    `mn` and `mx` are the minimum and maximum linear channel values of the gamut (usually `0` and `1`, but
    `mx` is larger for HDR gamuts).
    """

    gamut = get_conversion_matrices(name, cs, cat, adapt)[0]
    rad = math.radians(h)
    q = alg.matmul_x3(
        OKLAB_TO_LMS3,
        [0, math.cos(rad), math.sin(rad)],
        dims=alg.D2_D1
    )

    ql, qm, qs = q
    l2 = l * l
    l3 = l * l2
    lx3 = l * 3
    l2x3 = l2 * 3
    ql2 = ql * ql
    ql3 = ql2 * ql
    qm2 = qm * qm
    qm3 = qm2 * qm
    qs2 = qs * qs
    qs3 = qs2 * qs

    pc = 0.5 * max(1.0, l)
    best = math.inf
    for i in range(3):
        w0, w1, w2 = gamut[i]
        c1 = ql3 * w0 + qm3 * w1 + qs3 * w2
        c2 = lx3 * (ql2 * w0 + qm2 * w1 + qs2 * w2)
        c3 = l2x3 * (ql * w0 + qm * w1 + qs * w2)
        c4 = l3 * (w0 + w1 + w2)

        if mn == 0:
            # Are we closer to to the maximum or zero?
            # Use `c = 0.5` which is far enough outside the visible spectrum
            # without OkLCh becoming distorted in the blue region. The gamut grows with L,
            # so for HDR lightness (L > 1), scale the probe point to stay outside the gamut.
            s = ((c1 * pc + c2) * pc + c3) * pc + c4
            targets: tuple[float, ...] = (mx,) if abs(s - mx) < abs(s) else (0.0,)
        else:
            # The probe above is only tuned for a zero minimum, so solve for both bounds.
            targets = (mn, mx)

        # Solve for channel maximum (`mx`) and/or minimum (`mn`)
        for target in targets:
            for _x in alg.solve_poly([c1, c2, c3, c4 - target]):
                if 0 <= _x <= best:
                    best = _x
    return best


def get_max_chroma_cached(
    name: str,
    cs: Space,
    cat: str,
    adapt: CAT,
    l: float,
    c: float,
    h: float,
    mn: float = 0.0,
    mx: float = 1.0
) -> float:
    """
    Solve using Cardano's Method, but cache hue context for overall faster repeat solving on the same hue.

    `mn` and `mx` are the minimum and maximum linear channel values of the gamut (usually `0` and `1`, but
    `mx` is larger for HDR gamuts). The bounds are applied per color, so the hue cache is unaffected.
    """

    m, t_lower, turn = (
        get_hue_data(name, cs, cat, adapt, h)
    )
    # Work in `t = c/L`. The cap starts at the input chroma. When the minimum is zero, it also
    # includes the (hue-only) lower exit; the bounds below can only pull it lower.
    max_t = min(c / l, t_lower) if mn == 0 else c / l
    # Lower bound: `channelᵢ = mn ⟺ Pᵢ = mn / L³`. Callers guarantee `L³ > mn`,
    # so this is always below `Pᵢ(0) = 1`.
    # Zero is already covered by `t_lower`; any other minimum depends on L and must be solved per color.
    low_target = mn / (l ** 3)
    # Upper bound: `channelᵢ = mx ⟺ Pᵢ = mx / L³`. Callers guarantee `L < mx^(1/3)`,
    # so this is always above `Pᵢ(0) = 1`.
    target = mx / (l ** 3)
    for i, v in enumerate(m):
        # Must come before the upper bound shortcuts below, which may skip the channel
        if mn != 0:
            max_t = min(max_t, first_root([v[0], 3 * v[1], 3 * v[2], 1 - low_target], 1e-9, max_t))
        if turn[i] > max_t:
            if v[2] < 0:
                continue
            p_max_t = ((v[0] * max_t + 3 * v[1]) * max_t + 3 * v[2]) * max_t + 1
            if p_max_t < target:
                continue
        max_t = min(max_t, first_root([v[0], 3 * v[1], 3 * v[2], 1 - target], 1e-9, max_t))

    return l * max_t


def first_root(coeff: VectorLike, mn: float, mx: float) -> float:
    """Get the best/smallest root that is within the specified range."""

    best = math.inf
    for r in alg.solve_poly(coeff):
        if mn < r < mx and r < best:
            best = r
    return best


@lru_cache(maxsize=1024)
def get_hue_data(name: str, cs: Space, cat: str, adapt: CAT, h: float) -> tuple[Matrix, float, list[float]]:
    """
    Get hue data.

    At fixed L and H, each linear RGB channel is exactly cubic in chroma c:

    ```
    channelᵢ(c) = Aᵢ·c³ + 3L·Bᵢ·c² + 3L²·Dᵢ·c + L³
    ```

    because `l'ₖ = L + Qₖ·c` is affine in c (the a, b axes enter Oklab→LMS
    linearly), and `channelᵢ = Σₖ Tᵢₖ·l'ₖ³`. The constant is `L³` since `c = 0` is
    gray and the rows of LMS to RGB sum to 1.
    """

    gamut = get_conversion_matrices(name, cs, cat, adapt)[0]
    rad = math.radians(h)
    q1, q2, q3 = alg.matmul_x3(
        OKLAB_TO_LMS3,
        [0, math.cos(rad), math.sin(rad)],
        dims=alg.D2_D1
    )
    m2 = alg.matmul_x3(
        gamut,
        [
            [q1 ** 3, q1 ** 2, q1],
            [q2 ** 3, q2 ** 2, q2],
            [q3 ** 3, q3 ** 2, q3]
        ],
        dims=alg.D2
    )

    # Substituting `c = L·t` factors L out entirely: `channelᵢ(c) = L³·Pᵢ(t)` with
    #
    # ```
    # Pᵢ(t) = Aᵢ·t³ + 3Bᵢ·t² + 3Dᵢ·t + 1
    # ```
    #
    # so `Pᵢ` - hence the lower-gamut exit and the monotonicity structure - depends
    # only on H and is pre-computed here, once per hue. Only the white bound stays
    # per color (it lands at `Pᵢ = L⁻³`); see compute.
    #
    # Lower exit: smallest `t > 0` where any channel reaches the black bound
    # (`channelᵢ = 0 ⟺ Pᵢ = 0`). Every channel starts at `Pᵢ(0) = 1`, so the first
    # such t is where the gamut is first left downward, whatever the lightness.
    t_lower = math.inf
    # First turning point of each channel in t-space (infinity if monotonic)
    turn = [0.0] * 3
    for i, v in enumerate(m2):
        t_lower = min(t_lower, first_root([v[0], 3 * v[1], 3 * v[2], 1], 1e-9, 1))
        turn[i] = first_root([0, v[0], 2 * v[1], v[2]], 1e-12, math.inf)
    return m2, t_lower, turn


class OkLChCubic(Fit):
    """
    Gamut mapping by using a OkLCh cubic solver.

    It is based on the observation that at fixed L and H each linear-P3 channel is exactly a cubic equation in chroma
    (l' is affine in C, then cubed), so the C boundary is the smallest chroma at which any channel reaches 0 or 1 -
    found via standard closed form cubic equation solving formulas and optimized further through some observations about
    the types of equations produced and a lazily populated hue cache (which is not necessary, just an additional
    optimization).

    We apply this approach to all linear gamuts.
    """

    NAME = "oklch-cubic"

    def fit(
        self,
        color: Color,
        space: str,
        *,
        cache: bool = False,
        clear_cache: bool = False,
        **kwargs: Any
    ) -> None:
        """Scale the color within its gamut but preserve L and h as much as possible."""

        orig_space = space
        cs = color.CS_MAP[space]

        if clear_cache:
            get_hue_data.cache_clear()

        # Get the channel range, usually `[0, 1]`, but the maximum may be larger in linear light for HDR spaces
        # (`rec2100-hlg` at `1` is ~`3.7741` in `rec2100-linear`).
        mn = cs.CHANNELS[0].low
        mx = cs.CHANNELS[0].high

        # If there is a linear version of the RGB space, results will be better if we use that.
        # Recalculate the bounding box relative to the linear version.
        linear = cs.linear()
        if linear and linear in color.CS_MAP:
            mn = color.new(space, [mn] * 3).convert(linear, in_place=True)[0]
            mx = color.new(space, [mx] * 3).convert(linear, in_place=True)[0]
            if mn > mx:  # pragma: no cover
                mn, mx = mx, mn
            space = linear
            cs = color.CS_MAP[space]

        if not isinstance(cs, RGBish) or not hasattr(cs, 'TO_RGB'):
            minde_chroma(color, space, pspace='oklch', jnd=0.0)
            raise ValueError(f"'{space}' is not supported in OkLCh Cubic")

        orig = color.space()
        mapcolor = color.convert('oklch', norm=False) if orig != 'oklch' else color.clone().normalize(nans=False)
        l, c, h = mapcolor[:-1]

        # In Oklab, a neutral of linear value `Y` has `L = Y^(1/3)`, so the lightness range of the gamut is
        # `[mn^(1/3), mx^(1/3)]`. A negative minimum is below the black point, so lightness is limited to zero.
        min_l = mn ** (1 / 3) if mn > 0 else 0.0
        max_l = mx ** (1 / 3)

        if l <= min_l:
            color.update('xyz-d65', [max(mn, 0.0) * w for w in WHITE], mapcolor[-1])
            return
        elif l >= max_l:
            color.update('xyz-d65', [mx * w for w in WHITE], mapcolor[-1])
            return

        cat = color.CHROMATIC_ADAPTATION
        adapt = color.CAT_MAP[cat]

        if cache:
            mapcolor[1] = get_max_chroma_cached(space, cs, cat, adapt, l, c, h, mn, mx)
        else:
            mapcolor[1] = get_max_chroma(space, cs, cat, adapt, l, h, mn, mx)

        clip_channels(mapcolor.convert(orig_space, in_place=True))
        color.update(mapcolor)
