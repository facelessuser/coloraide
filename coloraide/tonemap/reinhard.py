"""
Tone map using the extended Reinhard operator.

The source's peak luminance is mapped to the target's. Unlike BT.2390, every color is darkened to some degree.

https://www-old.cs.utah.edu/docs/techreports/2002/pdf/UUCS-02-001.pdf
"""
from __future__ import annotations
from . import ToneCurve


class Reinhard(ToneCurve):
    """Extended Reinhard."""

    NAME = 'reinhard'

    def curve(self, value: float, source: float, target: float) -> float:
        """Apply the curve."""

        x = value / target
        white = source / target
        return target * x * (1 + x / white ** 2) / (1 + x)
