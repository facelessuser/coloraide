"""
Evenlab.

https://meetevenlab.vercel.app/details.html
"""
from __future__ import annotations
from ..cat import WHITES
from ..channels import Channel, FLG_MIRROR_PERCENT
from .. import algebra as alg
from ..types import Vector
from .lab import EPSILON, EPSILON3, KAPPA, Lab
import math


def f(t: float) -> float:
    """
    Apply CIELAB's non-linear response curve to a white relative, linear channel.

    Evenlab writes the line as `t * (841 / 108) + 4 / 29`, which is the same as Lab's form below.
    """

    return alg.nth_root(t, 3) if t > EPSILON else (KAPPA * t + 16) / 116


def g(u: float) -> float:
    """Undo CIELAB's non-linear response curve, the inverse of `f`."""

    return u ** 3 if u > EPSILON3 else (116 * u - 16) / KAPPA


def squeeze(a: float, b: float) -> tuple[float, float]:
    """Compress chroma, the more vivid the color, the stronger the compression."""

    k = 1.3 / (1 + 1.5 * math.sqrt(a ** 2 + b ** 2))
    return a * k, b * k


def unsqueeze(a: float, b: float) -> tuple[float, float]:
    """
    Undo the chroma compression.

    Compressed chroma never reaches `1.3 / 1.5`, so the divisor is limited to handle values that
    are close to or exceed this.
    """

    k = 1 / max(1.3 - 1.5 * math.sqrt(a ** 2 + b ** 2), 0.1)
    return a * k, b * k


def evenlab_to_xyz(lab: Vector) -> Vector:
    """Evenlab to XYZ D65."""

    L, a, b = lab
    a, b = unsqueeze(a, b)
    h = (100 * L + 16) / 116
    y = g(h)
    l = g(h + 0.2500098741273519 * a + 0.08049228058028937 * b)
    s = g(h + 0.02676873399747404 * a - 0.5230137451840137 * b)
    return [
        1.143032907686368 * l - 0.4229854694089552 * y + 0.23040848877425898 * s,
        y,
        -0.017568415791139477 * l - 0.37129871333518444 * y + 1.4779248798862024 * s
    ]


def xyz_to_evenlab(xyz: Vector) -> Vector:
    """XYZ D65 to Evenlab."""

    x, y, z = xyz

    # Mix XYZ into the channels that are compared, each relative to white
    l = f(0.8727741242262121 * x + 0.31864983275499004 * y - 0.1360654859668665 * z)
    s = f(0.01037485660795855 * x + 0.2550176204610762 * y + 0.675006936106607 * z)
    y = f(y)
    a, b = squeeze(
        3.935 * (l - y) - 0.6056 * (y - s),
        0.2014 * (l - y) + 1.881 * (y - s)
    )
    return [(116 * y - 16) / 100, a, b]


class Evenlab(Lab):
    """Evenlab class."""

    BASE = "xyz-d65"
    NAME = "evenlab"
    SERIALIZE = ("--evenlab",)
    CHANNELS = (
        Channel("l", 0.0, 1.0),
        Channel("a", -0.5, 0.5, flags=FLG_MIRROR_PERCENT),
        Channel("b", -0.5, 0.5, flags=FLG_MIRROR_PERCENT)
    )
    CHANNEL_ALIASES = {
        "lightness": "l"
    }
    WHITE = WHITES['2deg']['D65']

    def to_base(self, coords: Vector) -> Vector:
        """To XYZ."""

        return evenlab_to_xyz(coords)

    def from_base(self, coords: Vector) -> Vector:
        """From XYZ."""

        return xyz_to_evenlab(coords)
