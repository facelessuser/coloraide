"""Distance and Delta E."""
from __future__ import annotations
import math
from .. import algebra as alg
from abc import ABCMeta, abstractmethod
from ..types import ColorInput, Plugin, AnyColor
from collections.abc import Sequence
from typing import Any


def closest(color: AnyColor, colors: Sequence[ColorInput], method: str | None = None, **kwargs: Any) -> AnyColor:
    """Get the closest color."""

    if method is None:
        method = color.DELTA_E

    algorithm = color.DE_MAP.get(method)
    if not algorithm:
        raise ValueError(f"'{method}' is not currently a supported distancing algorithm.")

    lowest = math.inf
    closest = None
    for c in colors:
        color2 = color._handle_color_input(c)
        de = algorithm.distance(color, color2, **kwargs)
        if de < lowest:
            lowest = de
            closest = color2

    if closest is None:
        raise ValueError('No colors to compare')

    return closest


def distance_euclidean(color: AnyColor, sample: AnyColor, space: str = "lab-d65") -> float:
    """
    Euclidean distance.

    https://en.wikipedia.org/wiki/Euclidean_distance
    """

    # convert to the specified space
    c1 = color.convert(space, norm=False)
    c2 = sample.convert(space, norm=False)
    coords1 = c1.coords(nans=False)
    coords2 = c2.coords(nans=False)

    # Convert polar coordinate into rectangular coordinates
    if c1._space.is_polar():
        hi = c1._space.hue_index()  # type: ignore[attr-defined]
        ri = c1._space.radial_index()  # type: ignore[attr-defined]
        h_max = c1._space.channels[hi].high
        scale = 360 / h_max
        a, b = alg.polar_to_rect(coords1[ri], coords1[hi] * scale)
        coords1[hi] = a
        coords1[ri] = b
        a, b = alg.polar_to_rect(coords2[ri], coords2[hi] * scale)
        coords2[hi] = a
        coords2[ri] = b

    return math.sqrt(sum((x - y) ** 2.0 for x, y in zip(coords1, coords2)))


class DeltaE(Plugin, metaclass=ABCMeta):
    """Delta E plugin class."""

    NAME = ''

    def get_space(self, **kwargs: Any) -> str | None:
        """
        Get the color space the distance is measured in when given the same `kwargs` as `distance`.

        When a color is compared many times, it can be converted to this space once, ahead of time.
        If `None`, colors are always passed to `distance` as they are.
        """

        return None

    @abstractmethod
    def distance(self, color: AnyColor, sample: AnyColor, **kwargs: Any) -> float:
        """Get distance between color and sample."""
