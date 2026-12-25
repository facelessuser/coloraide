"""
Evenlch.

https://meetevenlab.vercel.app/details.html
https://meetevenlab.vercel.app/evenlab.js
"""
from __future__ import annotations
import math
from .evenlab import unsqueeze
from .lch import LCh
from .. import util
from ..cat import WHITES
from ..channels import Channel, FLG_ANGLE
from ..types import Vector

# How the hue correction changes with chroma (`HF`) and lightness (`HG`): coefficients of `[1, cos h, sin h]`
HF = (-0.0292, -0.1398, -0.0754)
HG = (0.0557, -0.0988, -0.2376)
# Additional correction around blue: change with chroma and with lightness
HB = (-0.5594, 0.1603)


def hue_coefficients(l: float, c: float) -> tuple[float, float, float, float]:
    """
    Get the hue correction coefficients for the given lightness and chroma.

    ```
    angle = h - (k0 + k1 * cos(h) + k2 * sin(h) + k3 * exp(-4 * (1 + sin(h))))
    ```
    """

    # The correction was fitted to chroma without compression
    c = unsqueeze(c, 0.0)[0]
    q = c / (1 + c)
    w = l - 0.5
    return (
        q * HF[0] + w * HG[0],
        q * HF[1] + w * HG[1],
        q * HF[2] + w * HG[2],
        q * HB[0] + w * HB[1]
    )


def hue_to_angle(l: float, c: float, h: float) -> float:
    """Convert the hue to the angle in the a-b plane, both in radians."""

    k0, k1, k2, k3 = hue_coefficients(l, c)
    sin = math.sin(h)
    return h - k0 - k1 * math.cos(h) - k2 * sin - k3 * math.exp(-4 * (1 + sin))


def angle_to_hue(l: float, c: float, angle: float) -> float:
    """
    Convert the angle in the a-b plane to the hue, both in radians.

    There is no direct inverse, so `hue_to_angle` is solved for the hue with Newton's method.
    """

    k0, k1, k2, k3 = hue_coefficients(l, c)
    h = angle
    for _ in range(7):
        cos = math.cos(h)
        sin = math.sin(h)
        bump = k3 * math.exp(-4 * (1 + sin))
        d = 1 + k1 * sin - k2 * cos + 4 * cos * bump
        if d == 0:  # pragma: no cover
            break
        step = (h - k0 - k1 * cos - k2 * sin - bump - angle) / d
        h -= step
        # Evenlab stops at 1e-6, we go further to better utilize 64 bit precision
        if abs(step) < 1e-12:
            break
    return h


def evenlab_to_evenlch(lab: Vector) -> Vector:
    """Evenlab to Evenlch."""

    l, a, b = lab
    c = math.sqrt(a ** 2 + b ** 2)
    h = math.degrees(angle_to_hue(l, c, math.atan2(b, a)))
    return [l, c, util.constrain_hue(h)]


def evenlch_to_evenlab(lch: Vector) -> Vector:
    """Evenlch to Evenlab."""

    l, c, h = lch

    # The correction is only defined for positive chroma
    if c < 0:
        c = -c
        h += 180.0

    angle = hue_to_angle(l, c, math.radians(h))
    return [l, c * math.cos(angle), c * math.sin(angle)]


class Evenlch(LCh):
    """Evenlch class."""

    BASE = "evenlab"
    NAME = "evenlch"
    SERIALIZE = ("--evenlch",)
    CHANNELS = (
        Channel("l", 0.0, 1.0),
        Channel("c", 0.0, 0.5),
        Channel("h", flags=FLG_ANGLE)
    )
    CHANNEL_ALIASES = {
        "lightness": "l",
        "chroma": "c",
        "hue": "h"
    }
    WHITE = WHITES['2deg']['D65']

    def to_base(self, coords: Vector) -> Vector:
        """To Evenlab."""

        return evenlch_to_evenlab(coords)

    def from_base(self, coords: Vector) -> Vector:
        """From Evenlab."""

        return evenlab_to_evenlch(coords)
