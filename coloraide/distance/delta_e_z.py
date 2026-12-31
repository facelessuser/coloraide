"""
Delta E z.

https://www.osapublishing.org/oe/fulltext.cfm?uri=oe-25-13-15131&id=368272
"""
from __future__ import annotations
import math
from . import DeltaE
from ..types import AnyColor
from typing import Any


class DEZ(DeltaE):
    """Delta E z class."""

    NAME = "jz"

    def get_space(self, **kwargs: Any) -> str:
        """Get the color space the distance is measured in."""

        return 'jzazbz'

    def distance(self, color: AnyColor, sample: AnyColor, **kwargs: Any) -> float:
        """Delta E z color distance formula."""

        jz1, az1, bz1 = color.convert('jzazbz').coords(nans=False)
        jz2, az2, bz2 = sample.convert('jzazbz').coords(nans=False)

        cz1 = math.sqrt(az1 ** 2 + bz1 ** 2)
        cz2 = math.sqrt(az2 ** 2 + bz2 ** 2)

        hz1 = math.atan2(bz1, az1)
        hz2 = math.atan2(bz2, az2)

        djz = jz1 - jz2
        dcz = cz1 - cz2
        dhz = 2 * math.sqrt(cz1 * cz2) * math.sin((hz1 - hz2) / 2)

        return math.sqrt(djz ** 2 + dcz ** 2 + dhz ** 2)
