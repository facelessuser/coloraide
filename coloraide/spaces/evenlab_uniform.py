"""
Evenlab Uniform.

A transform of Evenlab in which Euclidean distance approximates how different two colors look.
A distance of 1 is about a barely visible step.

https://meetevenlab.vercel.app/details.html
https://meetevenlab.vercel.app/evenlab.js
"""
from __future__ import annotations
import math
from .evenlab import squeeze, unsqueeze
from .lab import Lab
from ..cat import WHITES
from ..channels import Channel, FLG_MIRROR_PERCENT
from ..types import Vector

# Lightness: weight and how fast it drops away from middle gray
KL = 135
SL = 1.46
# Stretch along `a`, and shrink along `b`
KA = 1.06
# Chroma: weight, fade, and power of the fade
KC = 304
FC = 211
PC = 0.688
# Change of chroma's weight with hue
H1 = 0.0852
H2 = 0.0641

# Offset that places black at zero, white is twice this value
L_OFFSET = KL / SL * math.atan(SL / 2)


def hue_weight(a: float, b: float, c: float) -> float:
    """Get how the weight of chroma changes with hue, `c` is the length of `a` and `b` and must not be zero."""

    return 1 + (H1 * b + 2 * H2 * a * b / c) / c


def evenlab_to_uniform(lab: Vector) -> Vector:
    """Evenlab to Evenlab Uniform."""

    l, a, b = lab

    a, b = unsqueeze(a, b)
    a *= KA
    b /= KA

    c = math.sqrt(a ** 2 + b ** 2)
    k = KC / (FC * PC) * ((1 + FC * c) ** PC - 1) * hue_weight(a, b, c) / c if c else 0.0

    return [KL / SL * math.atan(SL * (l - 0.5)) + L_OFFSET, a * k, b * k]


def uniform_to_evenlab(ulab: Vector) -> Vector:
    """Evenlab Uniform to Evenlab."""

    l, a, b = ulab

    # Hue weight only depends on direction, which is the same before and after scaling
    c = math.sqrt(a ** 2 + b ** 2)
    k = ((1 + c * FC * PC / (KC * hue_weight(a, b, c))) ** (1 / PC) - 1) / FC / c if c else 0.0

    a, b = squeeze(a * k / KA, b * k * KA)

    return [0.5 + math.tan((l - L_OFFSET) * SL / KL) / SL, a, b]


class EvenlabUniform(Lab):
    """Evenlab Uniform class."""

    BASE = "evenlab"
    NAME = "evenlab-uniform"
    SERIALIZE = ("--evenlab-uniform",)
    CHANNELS = (
        Channel("l", 0.0, 2 * L_OFFSET),
        Channel("a", -65.0, 65.0, flags=FLG_MIRROR_PERCENT),
        Channel("b", -65.0, 65.0, flags=FLG_MIRROR_PERCENT)
    )
    CHANNEL_ALIASES = {
        "lightness": "l"
    }
    WHITE = WHITES['2deg']['D65']

    def to_base(self, coords: Vector) -> Vector:
        """To Evenlab."""

        return uniform_to_evenlab(coords)

    def from_base(self, coords: Vector) -> Vector:
        """From Evenlab."""

        return evenlab_to_uniform(coords)
