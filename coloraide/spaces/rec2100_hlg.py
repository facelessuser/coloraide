"""
Rec 2100 HLG color class.

https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2100-3-202502-I!!PDF-E.pdf

https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2390-10-2021-PDF-E.pdf (page 25)

> Report ITU-R BT.2408 indicates that, for HLG HDR, diffuse white should be set at a signal level of
> 75%. This can be configured by making the output from an 18% grey card correspond to a signal
> level of 38%, rather than the 42.5% stated above.

https://lists.w3.org/Archives/Public/public-colorweb/2021Sep/0008.html

Suggests the scale of 0.26496256042100724 to satisfy the above requirement.

"""
from __future__ import annotations
from ..cat import WHITES
from .srgb_linear import RGB
from .. import algebra as alg
from ..types import Vector
import math

# Sets 18% grey card to ~38% (37.7...) in order to set diffused white to 75%.
SCALE = 0.26496256042100724


class Environment:
    """Class to calculate and contain any required environmental data."""

    def __init__(
        self,
        *,
        lw: float,
        lb: float,
        scale: float
    ):
        """Initialize environmental data."""

        self.a = 0.17883277
        self.b = 0.28466892  # `1 - 4 * a`
        self.c = 0.55991073  # `0.5 - a * math.log(4 * a)`
        self.beta = hlg_black_level_lift(lw, lb)
        self.scale = scale
        self.inv_scale = 1 / scale


def hlg_gamma(lw: float = 1000.0) -> float:
    """
    Return the reference HLG system gamma.

    Ranges should be `lw >= 1000 cd / m^2`.
    """

    return 1.2 + 0.42 * math.log10(lw / 1000.0)


def hlg_black_level_lift(lw: float = 1000.0, lb: float = 0.0) -> float:
    """
    Return beta (the black level lift) using the nominal peak level luminance and display luminance for black.

    Ranges should be `lw >= 1000 cd / m^2` and `lb <= 0.005 cd / m^2`.
    """

    return math.sqrt(3 * (lb / lw) ** (1 / hlg_gamma(lw)))


def oetf_hlg(values: Vector, env: Environment) -> Vector:
    """HLG OETF."""

    adjusted: Vector = []
    for v in values:
        v = alg.nth_root(3 * v, 2) if v <= 1 / 12 else env.a * math.log(12 * v - env.b) + env.c
        adjusted.append((v - env.beta) / (1 - env.beta))
    return adjusted


def inverse_oetf_hlg(values: Vector, env: Environment) -> Vector:
    """
    HLG inverse OETF.

    The specifications only define this for non-negative values. As the OETF preserves the sign of negative values,
    the inverse must as well in order to round trip. This intentionally differs from the CSS sample code, which uses
    an unsigned square.
    """

    adjusted: Vector = []
    for v in values:
        v = (1 - env.beta) * v + env.beta
        adjusted.append((alg.spow(v, 2) / 3) if v <= 0.5 else (math.exp((v - env.c) / env.a) + env.b) / 12)
    return adjusted


class Rec2100HLG(RGB):
    """Rec. 2100 HLG class."""

    BASE = "rec2100-linear"
    NAME = "rec2100-hlg"
    SERIALIZE = ('rec2100-hlg', '--rec2100-hlg',)
    WHITE = WHITES['2deg']['D65']
    DYNAMIC_RANGE = 'hdr'
    ENV = Environment(
        lw=1000,
        lb=0,
        scale=SCALE
    )

    def linear(self) -> str:
        """Return linear version of the RGB (if available)."""

        return self.BASE

    def to_base(self, coords: Vector) -> Vector:
        """To base from Rec 2100 HLG."""

        return [c * self.ENV.inv_scale for c in inverse_oetf_hlg(coords, self.ENV)]

    def from_base(self, coords: Vector) -> Vector:
        """From base to Rec. 2100 HLG."""

        return oetf_hlg([c * self.ENV.scale for c in coords], self.ENV)
