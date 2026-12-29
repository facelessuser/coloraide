---
icon: lucide/sun-dim
---
# Tone Mapping

## Description

Tone map plugins compress the brightness of a color such that content with a given peak luminance fits a target with a
lower one. All default tone mapping methods provided by ColorAide are provided via plugins.

## Plugin Class

Plugins are created by subclassing `#!py3 coloraide.tonemap.ToneMap`.

```py
class ToneMap(Plugin, metaclass=ABCMeta):
    """Tone map plugin class."""

    NAME = ''

    @abstractmethod
    def tonemap(self, color: Color, source: float, target: float, *, white: float = 203.0, **kwargs: Any) -> None:
        """Tone map the color from the source peak luminance to the target peak luminance."""
```

Once registered, the plugin can then be used via `tonemap` by passing its `NAME` via the `method` parameter along with
any additional key word arguments to override default behavior. The `source` and `target` are in cd/m^2^, and the current
`color` should be updated accordingly. `white` is the luminance of [SDR white](../tonemap.md#sdr-white), also in cd/m^2^,
and is always passed in. As a linear value of `1` is SDR white, multiplying linear values by `white` gives cd/m^2^.

```py
color.tonemap(source, target, method=NAME, **kwargs)
```

If you'd like the user to be able to set specific defaults, you can define an `__init__` method and manage defaults
accordingly. Defaults can be passed in when instantiating a new plugin.

```py
Color.register(Plugin(**kwargs))
```

## Tone Curves

If a method is nothing more than a curve that maps one luminance to another, `#!py3 coloraide.tonemap.ToneCurve` can be
subclassed instead. Only `curve` must be defined, and all of the options that
[control how a curve is applied](../tonemap.md#applying-the-curve) are automatically supported.

```py
class ToneCurve(ToneMap):
    """Tone map by applying the same curve to every color."""

    @abstractmethod
    def curve(self, value: float, source: float, target: float) -> float:
        """Get the new luminance."""
```

All values are in cd/m^2^, so `white` is already accounted for. `value` is always greater than zero and never exceeds `source`, and `source` is always greater
than `target`. As an example, we can create a method that simply cuts off everything that is too bright.

```py play
from coloraide.tonemap import ToneCurve

class Cut(ToneCurve):
    NAME = 'cut'

    def curve(self, value, source, target):
        return min(value, target)

class Custom(Color): ...

Custom.register(Cut())

colors = [Custom('rec2100-linear', [i, i * 0.5, i * 0.1]) for i in (0.25, 0.5, 1, 2, 3, 4, 4.9)]
Steps([c.clone().tonemap(1000, method='cut').fit('srgb') for c in colors])
```
