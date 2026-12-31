"""
Delta E Evenlab.

https://meetevenlab.vercel.app/details.html
https://meetevenlab.vercel.app/evenlab.js
"""
from __future__ import annotations
import math
from . import DeltaE
from ..spaces.evenlab import unsqueeze
from ..types import AnyColor
from typing import Any

# Distance at which the near and far formulas count the same, and the weight of a far step
NEAR = 0.0094
FAR = 0.115


class DEEvenlab(DeltaE):
    """Delta E Evenlab class."""

    NAME = "evenlab"

    def get_space(self, **kwargs: Any) -> str:
        """Get the color space the distance is measured in."""

        return 'evenlab'

    def distance(self, color: AnyColor, sample: AnyColor, **kwargs: Any) -> float:
        """
        Delta E Evenlab color distance formula.

        Close colors are judged by weighted lightness, chroma, and hue differences, distant colors by
        something closer to Euclidean distance, with the latter gradually taking over. 1 is a barely
        visible step, but as larger differences are compressed, white against black is only 25.
        """

        l1, a1, b1 = color.convert("evenlab", norm=False).coords(nans=False)
        l2, a2, b2 = sample.convert("evenlab", norm=False).coords(nans=False)

        # The formula was fitted to chroma without compression
        a1, b1 = unsqueeze(a1, b1)
        a2, b2 = unsqueeze(a2, b2)

        dl2 = (l1 - l2) ** 2
        dab2 = (a1 - a2) ** 2 + (b1 - b2) ** 2

        # Split the difference into chroma and hue with `a` slightly stretched and `b` slightly shrunk
        a1 *= 1.07
        a2 *= 1.07
        b1 /= 1.07
        b2 /= 1.07
        c1 = math.sqrt(a1 ** 2 + b1 ** 2)
        c2 = math.sqrt(a2 ** 2 + b2 ** 2)
        c = (c1 + c2) / 2
        dc2 = (c1 - c2) ** 2
        dh2 = max(0.0, (a1 - a2) ** 2 + (b1 - b2) ** 2 - dc2)

        # Sine of the hue between the two colors, and of twice that hue. Hue stops counting near gray.
        a = a1 + a2
        b = b1 + b2
        length = math.sqrt(a ** 2 + b ** 2) + 1e-9
        sin = b / length
        sin2 = 2 * a * b / length ** 2
        colorful = c / (c + 0.05)

        # Near distance
        wl = 1 / (1 + 0.535 * (l1 + l2 - 1) ** 2)
        wc = 1.57 * (1 + colorful * 0.0673 * sin2) / (1 + 36.1 * c) ** (5 / 12)
        wh = 1.51 * (1 + colorful * (0.12 * sin + 0.134 * sin2)) / (1 + 13.9 * c) ** (1 / 3)
        near = math.sqrt(wl ** 2 * dl2 + wc ** 2 * dc2 + wh ** 2 * dh2)

        # Far distance
        far = FAR * math.sqrt(dl2 + (1 + 0.501 * c) ** 2 * dab2)

        # Blend the two
        g = 1 / (1 + math.sqrt(dl2 + dab2) / NEAR)
        r = g * near + (1 - g) * far

        # Find the step between grays, at middle gray, that looks as large. Both forms are the same
        # solution, but each avoids losing precision for its range.
        u = r - NEAR
        root = math.sqrt(u ** 2 + 4 * FAR * NEAR * r)
        step = (u + root) / (2 * FAR) if u > 0 else 2 * NEAR * r / (root - u)

        return math.pow(100 * step, 0.7)
