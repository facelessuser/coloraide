"""
Tone mapping.

Compress the brightness of colors so that content with a given peak luminance fits a target with a lower one. This does
not ensure a color is in gamut, so it should be done before gamut mapping.

Luminance is specified in cd/m^2. As colors are relative to SDR white, its luminance must be known as well. By default,
it is assumed to be 203 cd/m^2, just as it is in the HDR color spaces that are provided.
"""
from __future__ import annotations
from abc import ABCMeta, abstractmethod
from .. import algebra as alg
from ..types import Plugin
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:  #pragma: no cover
    from ..color import Color

__all__ = ('ToneCurve', 'ToneMap')

# Default SDR white in cd/m^2
YW = 203.0


class ToneMap(Plugin, metaclass=ABCMeta):
    """Tone map plugin class."""

    NAME = ''

    @abstractmethod
    def tonemap(self, color: Color, source: float, target: float, *, white: float = YW, **kwargs: Any) -> None:
        """
        Tone map the color from the source peak luminance to the target peak luminance.

        `white` is the luminance of SDR white, which is 1 in linear light. All are in cd/m^2.
        """


class ToneCurve(ToneMap):
    """Tone map by applying the same curve to every color."""

    @abstractmethod
    def curve(self, value: float, source: float, target: float) -> float:
        """
        Get the new luminance.

        `value` will always be greater than zero and no more than `source`, and `source` is always greater than
        `target`.
        """

    def tonemap(
        self,
        color: Color,
        source: float,
        target: float,
        *,
        white: float = YW,
        apply: str = 'max',
        blend: float = 0.0,
        space: str = 'rec2100-linear',
        **kwargs: Any
    ) -> None:
        """
        Apply the tone curve.

        `apply` controls what the curve is applied to:

        - `max`: the brightest channel, all channels are scaled by the same amount.
        - `luminance`: the luminance, all channels are scaled by the same amount.
        - `channels`: each channel individually.

        `blend` only applies to `max`, and is how much of `channels` to mix in, from 0 to 1. The brightest channel is
        the same with both, so this only controls how much bright colors fade.

        `space` is the space in which colors are scaled, and must be a linear RGB space.
        """

        if apply not in ('max', 'luminance', 'channels'):
            raise ValueError(f"Tone curves cannot be applied to '{apply}'")

        # Everything already fits
        if source <= target:
            return

        mapped = color.convert(space, norm=False).normalize(nans=False)
        coords = mapped[:-1]

        if apply == 'channels':
            result = [c * self.scale(c, source, target, white) for c in coords]
        else:
            value = mapped.convert('xyz-d65')[1] if apply == 'luminance' else max(coords)
            factor = self.scale(value, source, target, white)
            result = [c * factor for c in coords]
            if blend and apply == 'max':
                result = [
                    alg.lerp(r, c * self.scale(c, source, target, white), blend) for r, c in zip(result, coords)
                ]

        # Avoid the round trip, and resolving undefined channels, if nothing changed
        if result != coords:
            mapped[:-1] = result
            color.update(mapped)

    def scale(self, value: float, source: float, target: float, white: float) -> float:
        """Get the amount by which to scale a value that is relative to SDR white."""

        value *= white
        if value <= 0.0:
            return 1.0

        return self.curve(min(value, source), source, target) / value
