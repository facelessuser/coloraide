---
icon: lucide/ruler
---
# Delta E

## Description

∆E plugins allow for getting color differences with different methods. ColorAide provides a number of methods by default
which are documented under [Color Distance and Delta E](../distance.md). All of the default ∆E methods are provided as
plugins, and users can create their own as well.

## Plugin Class

∆E plugins are subclassed from `#!py3 coloraide.distance.DeltaE`.

```py
class DeltaE(Plugin, metaclass=ABCMeta):
    """Delta E plugin class."""

    NAME = ''

    def get_space(self, **kwargs: Any) -> str | None:
        """Get the color space the distance is measured in when given the same `kwargs` as `distance`."""

        return None

    @abstractmethod
    def distance(self, color: AnyColor, sample: AnyColor, **kwargs: Any) -> float:
        """Get distance between color and sample."""
```

Once registered, the plugin can then be used via `delta_e` by passing its `NAME` via the `method` parameter along with
any additional key word arguments to override default behavior. The return will be a float indicating the distance.

```py
color.delta_e(sample, method=NAME, **kwargs)
```

If a method measures distance in a specific color space, `get_space` can optionally be overridden to return the name of
that color space. It is given the same key word arguments that `distance` is. This allows operations that compare the
same color many times, such as `steps` with `max_delta_e`, to convert the color once ahead of time. `distance` must still
accept colors in any color space. By default, `None` is returned and colors are always passed to `distance` as they are.

> [!new] New in 8.21
> `get_space` was added in 8.21.

If you'd like the user to be able to set specific defaults, you can define an `__init__` method and manage defaults
accordingly. Defaults can be passed in when instantiating a new plugin.

```py
Color.register(Plugin(**kwargs))
```
