# Color API

## `#!py coloraide.NaN` {#nan}

/// define
Description

-   `NaN` is a convenience constant for `#!py float('nan')`.

Import path

-   `NaN` is imported from the `coloraide` library:

    ```py
    from coloraide import NaN
    ```
///

## `#!py coloraide.stop` {#stop}

```py
class stop:
    def __init__(
        self,
        color: ColorInput,
        value: float
    ) -> None:
        ...
```

/// define
Description

-   `stop` objects are used in [`interpolate`](#interpolate) methods. They allow a user to specify a color stop for a
    given color during the interpolation process.

Import Path

-  `stop` is imported from `coloraide` library:

    ```py
    from coloraide import stop
    ```

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, a dictionary describing the color, or another `Color` class object.
    `value`    |              | A numerical value specifying the new color stop for the given color.
///

## `#!py coloraide.hint` {#hint}

```py
def hint(
    mid: float,
) -> Callable[..., float]:
    ...
```

/// define
Description

-  `hint` returns an easing function that adjusts the midpoint between two color stops.

Import Path

-  `hint` is imported from `coloraide` library:

    ```py
    from coloraide import hint
    ```

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `mid`      |              | A numerical value, relative to the two color stops it occurs between. The value will be used as the new midpoint.
///

## `#!py coloraide.Color` {#color}

```py
class Color:
    def __init__(
        self,
        color: ColorInput,
        data: VectorLike | None = None,
        alpha: float = util.DEF_ALPHA,
        **kwargs: Any
    ) -> None:
        ...
```

/// define
Description

-   The `Color` class object is a wrapper around the internal color space objects. `Color` is the base Color object and
    only registers a select number of color spaces by default. It provides an API interface to allow users to specify
    and manipulate colors.

Import path

-  `Color` is imported from the `coloraide` library:

    ```py
    from coloraide import Color
    ```

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, a dictionary describing the color, or another `Color` class object. If given `data`, a string must be used and should represent the color space to use.
    `data`     | `#!py None`  | `data` accepts a list of numbers representing the coordinates of the color. If provided, `color` must be a string specifying the color space.
    `alpha`    | `#!py 1`     | `alpha` accepts a number specifying the `alpha` channel. Must be used in conjunction with `data` or it will be ignored.
///

## `#!py coloraide.everything.ColorAll` {#colorall}

```py
class ColorAll(Color):
    def __init__(
        self,
        color: ColorInput,
        data: VectorLike | None = None,
        alpha: float = util.DEF_ALPHA,
        **kwargs: Any
    ) -> None:
        ...
```

/// define
Description

-   The `ColorAll` class object is derived from [`Color`](#color) and extends the registered color spaces to include all
    offered by ColorAide.

Import path

-  `ColorAll` is imported from the `coloraide` library:

    ```py
    from coloraide.everything import ColorAll
    ```

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, a dictionary describing the color, or another `ColorAll` class object. If given `data`, a string must be used and should represent the color space to use.
    `data`     | `#!py None`  | `data` accepts a list of numbers representing the coordinates of the color. If provided, `color` must be a string specifying the color space.
    `alpha`    | `#!py 1`     | `alpha` accepts a number specifying the `alpha` channel. Must be used in conjunction with `data` or it will be ignored.
///

## `#!py Color.register` {#register}

```py
def register(
    cls,
    plugin: Plugin | Sequence[Plugin],
    *,
    overwrite: bool = False,
    silent: bool = False
) -> None:
    ...
```

/// define
Description

-   Register one or more plugins.

Parameters

- 
    Parameters  | Defaults      | Description
    ----------- | ------------- | -----------
    `plugin`    |               | A plugin instance or list of plugin instances to register.
    `overwrite` | `#!py False`  | `overwrite` will allow an already registered plugin to be overwritten if the plugin to register specifies a `name` that is already used for registration.
    `silent`    | `#!py False`  | `silent` will avoid throwing an error if the `name` is already found and `overwrite` is set to `#!py False` in the specified category.
///

## `#!py Color.deregister` {#deregister}

```py
@classmethod
def deregister(
    cls,
    plugin: str | Sequence[str], *,
    silent: bool = False
) -> None:
    ...
```

/// define
Description

-   Remove an already registered plugin(s).

Parameters

- 
    Parameters  | Defaults       | Description
    ----------- | -------------- | -----------
    `plugin`    |                | A string or list of strings that describe the plugin(s) to be removed. Strings should be in the format `category:name` where `category` is either `space`, `delta-e`, `cat`, `filter`, `contrast`, `interpolate`, `cct`, `fit`, `gamut`, or `tonemap` and `name` is the name the plugin was registered under. `*` will remove all plugins and `category:*` will remove all within a specific category.
    `silent`    | `#!py False`   | `silent` will avoid throwing an error if the `name` can not be found in the specified category.
///

## `#!py Color.match` {#match}

```py
@classmethod
def match(
    cls,
    string: str,
    start: int = 0,
    fullmatch: bool = False
) -> ColorMatch | None:
    ...
```

/// define
Description

-   The `match` class method provides access to the color matching interface and allows a user to provide a color string
    and get back a `ColorMatch` object. `ColorMatch` objects contain three properties:

    ```py
    class ColorMatch:
        def __init__(
            self,
            color: Color,
            start: int,
            end: int
        ) -> None:
            ...
    ```

    Parameter | Description
    --------- | -----------
    `color`   | The `Color` object.
    `start`   | The starting point within the string buffer where the color was found.
    `end`     | The ending point within the string buffer where the color was found.

    Match does not search the entire buffer, but simply matches at the location specified by `start`.

Parameters

- 
    Parameters  | Defaults      | Description
    ----------- | ------------- | -----------
    `string`    |               | A string representing the color.
    `start`     | `#!py 0`      | Accepts an integer offset into the provided string buffer to start the match.
    `fullmatch` | `#!py False`  | A boolean which defines whether match must match to the end of the string buffer.

Return

-   Returns a `ColorMatch` object or `#!py None` if there is no match.
///

## `#!py Color.new` {#new}

```py
@classmethod
def new(
    cls,
    color: ColorInput,
    data: VectorLike | None = None,
    alpha: float = util.DEF_ALPHA,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   The `new` class method exposes the interface of creating new color objects. Using `new` is the same as using
    [`Color()`](#color).

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, or other `Color` class object. If given `data`, a string must be used and should represent the color space to use.
    `data`     | `#!py None`  | `data` accepts a list of numbers representing the coordinates of the color. If provided, `color` must be a string specifying the color space.
    `alpha`    | `#!py 1`     | `alpha` accepts a number specifying the `alpha` channel. Must be used in conjunction with `data` or it will be ignored.

Return

-   Returns a [`Color`](#color) object.
///

## `#!py Color.random` {#random}

```py
@classmethod
def random(
    cls,
    space: str,
    *,
    limits: Sequence[Sequence[float] | None] | None = None
) -> Self:
    ...
```

/// define
Description

-   Generate a random color in the provided `space`. The color space's channel range will be used as a limit for the
    channel. For color spaces with no clearly defined gamut, these values can be arbitrary. In such cases, it may be
    advisable to fit the returned color to a displayable gamut.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `space`    |              | The color space name in which to generate a random color.
    `limits`   | `#!py None`  | An optional list of constraints for various color channels. Each entry should either be a sequence containing a minimum and maximum value, or should be `#!py  None`. `#!py None` values will be ignored and the color space's specified channel range will be used instead. Any missing entries will be treated as `#!py None`.

Return

-   Returns a [`Color`](#color) object.
///

## `#!py Color.clone` {#clone}

```py
def clone(
    self
) -> Self:
    ...
```

/// define
Description

-   The `clone` method provides a way to create a duplicate of the current `Color` instance.

Return

-   Returns a [`Color`](#color) object.
///


## `#!py Color.update` {#update}

```py
def update(
    self,
    color: ColorInput,
    data: VectorLike | None = None,
    alpha: float = util.DEF_ALPHA,
    *,
    norm: bool = True,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   The `update` method provides a way to update the underlying color space with coordinates from any color space. The
    method's signature is the same as [`new`](#new) except that it adds an additional `norm` parameter used to skip
    achromatic hue normalization when converting to the current color space. The object itself will assume the
    equivalent color in the current color space that matches the input color's value (assuming no algorithmic
    limitations preventing an equivalent color).

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, or other `Color` class object. If given `data`, a string must be used and should represent the color space to use.
    `data`     | `#!py None`  | `data` accepts a list of numbers representing the coordinates of the color. If provided, `color` must be a string specifying the color space.
    `alpha`    | `#!py 1`     | `alpha` accepts a number specifying the `alpha` channel. Must be used in conjunction with `data` or it will be ignored.
    `norm`     | `#!py True`  | When set to `#!py False`, this prevents achromatic normalization when updating from a different color space. If no update occurs, nothing is done.

Return

-   Returns a reference to the current `Color` object.
///

## `#!py Color.mutate` {#mutate}


```py
def mutate(
    self,
    color: ColorInput,
    data: VectorLike | None = None,
    alpha: float = util.DEF_ALPHA,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   The `mutate` method is similar to [`update`](#update) except that it does not convert the input color to the current
    color space, but instead replaces the current color space and values with the input color's color space and values.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, or other `Color` class object. If given `data`, a string must be used and should represent the color space to use.
    `data`     | `#!py None`  | `data` accepts a list of numbers representing the coordinates of the color. If provided, `color` must be a string specifying the color space.
    `alpha`    | `#!py 1`     | `alpha` accepts a number specifying the `alpha` channel. Must be used in conjunction with `data` or it will be ignored.

Return

-   Returns a reference to the current [`Color`](#color) object.
///

## `#!py Color.convert` {#convert}

```py
def convert(
    self,
    space: str,
    *,
    in_place: bool = False,
    norm: bool = True
) -> Self:
    ...
```

/// define
Description

-   Converts a [`Color`](#color) object from one color space to another. If the current color space matches the
    specified color space, a clone of the current color will be returned with no changes to the channel values. If
    `in_place` is `#!py True`, the current object will be modified in place.

Parameters

- 
    Parameters | Defaults      | Description
    ---------- | ------------- | -----------
    `space`    |               | A string representing the desired final color space.
    `in_place` | `#!py False`  | Boolean specifying whether the convert should alter the current [`Color`](#color) object or return a new one.
    `norm`     | `#!py True`   | When set to `#!py False`, this prevents achromatic normalization when converting from a different color space. If no update occurs, nothing is done.

Return

-   Returns a reference to the converted [`Color`](#color) object. If `in_place` is `True`, the return will be a
    reference to the current [`Color`](#color) object.
///

## `#!py Color.space` {#space}

```py
def space(
    self
) -> str:
    ...
```

/// define
Description

-   Retrieves the current color space name as specified by the underlying color space object.

Return

-   Returns a string with the name of the current color space.
///

## `#!py Color.normalize` {#normalize}

```py
def normalize(
    self,
    *,
    nans: bool = True
) -> Self:
    ...
```

/// define
Description

-   Force normalization of a color's channels by forcing cylindrical colors with negative chroma/saturation to their
    positive form and setting hue to undefined if the color is achromatic. If `nans` is set to `#!py False`, the hue
    normalization step (setting hue to undefined) will be skipped. Normalize modifies the current color in place.

Parameters

- 
    Parameters | Defaults      | Description
    ---------- | ------------- | -----------
    `nans`    | `#!py True`    | Perform hue normalization (setting hue to undefined if the color is achromatic).

Return

-   Returns a reference to the current [`Color`](#color) object after normalizing the channels for undefined hues.
///

## `#!py Color.to_dict` {#to_dict}

```py
def to_dict(
    self,
    *,
    nans: bool = True,
    precision: int | Sequence[int] | None = None,
    rounding: str | None = None
) -> Mapping[str, Any]:
    ...
```

/// define
Description

-   Dump the color object to a simple dictionary.

    ```py
    {
        'space': 'srgb',            # Color space name
        'coords': [1.0, 0.0, 0.0],  # Color channel values
        'alpha': 1.0                # Alpha channel value
    }
    ```

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `nans`     | `#!py True`  | Determines whether undefined values are allowed to be returned. If disabled, undefined values will be resolved before returning.
    `precision`| `#!py None`  | Return value rounded to the specified precision. `0` will result in integer rounding. If `#!py None`, the value is returned as is. If the precision is a sequence, each returned coordinate will be rounded according to the precision at the corresponding index in the sequence.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.

Return

-   A dictionary containing the color space name and channel values.
///

## `#!py Color.serialize` {#serialize}

```py
def serialize(
    self,
    *,
    fit: bool = False,
    **kwargs: Any
) -> str:
    ...
```

/// define
Description

-   Method that converts the current color to an output format supported by the color space. While a number of the
    parameters are common, some may be specific to the color space. The [usage guide](../strings.md#) covers color space
    specific options in more detail.

Parameters

-   Common parameters:

    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `alpha`    | `#!py None`  | Boolean or `#!py3 None` value which determines whether the output includes `alpha`. If `#!py3 None`, the default alpha will only be shown if less than 1. If `#!py3 True`, alpha will always be shown. If `#!py3 False`, alpha will be omitted.
    `precision`| `#!py None`  | An integer, or sequence of integers (one per channel), that sets the [precision](../strings.md#precision) of the output. If `0`, values will be rounded to the nearest integer. If `-1`, when using the `digits` or `sigfig` rounding mode, numbers will be output at the highest precision. If `#!py None`, the class object's default precision will be used, which is `#!py 5` by default.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.
    `fit`      | `#!py False` | A boolean, string, or dictionary that controls whether gamut mapping is performed on string creation. By default, colors will **not** be fit to their own color space. A string can be used to set a specific gamut mapping method, or a dictionary that defines the method with parameters.
    `color`    | `#!py False` | A boolean that will determine if the `color(space coord+ / alpha)` format is used for string output. Has highest precedence.
    `none`     | `#!py False` | A boolean that determines if undefined channels are output as `none`. If `#!py False`, undefined channels will be resolved as defined values.
    `percent`  | `#!py False` | A boolean, or sequence of booleans (one per channel), that will output color channels as percents. Not all color spaces support percents, or may support percents only in certain scenarios. Legacy HSL output (`comma=True`) always uses percents for saturation and lightness. Legacy RGB output only uses percents if enabled for all three color channels.

    sRGB specific parameters:

    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `hex`      | `#!py False` | String output will be in `#RRGGBBAA` format.
    `names`    | `#!py False` | Boolean indicating a preference for CSS color names. When translating a color to its closest hex form, if that hex value matches a CSS color name, that color name will be returned as the output. `hex` does not have to be `#!py3 True` for this to apply.
    `compress` | `#!py False` | If `hex` is `#!py3 True` and `compress` is `#!py3 True`, hex values will be compressed if possible: `#RRGGBBAA` --> `#RGBA`.
    `upper`    | `#!py False` | If `hex` is `#!py3 True` and `upper` is `#!py3 True`, hex values will be output in uppercase.

    Space dependent parameters:

    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `comma`    | `#!py False` | If supported by the color space and the current output format, commas will be used instead of space format: `rgb(0 0 0 / 1)` --> `rgba(0, 0, 0, 1)`.
    `angle`    | `#!py 'deg'` | If the color space has an angular channel, controls the unit used for the output: `deg`, `rad`, `grad`, or `turn`. Spaces defined with other units, such as Msh, may use a different default.

Return

-   Returns a string representation of the current color.
///

## `#!py Color.to_string` {#to_string}

```py
def to_string(
    self,
    **kwargs: Any
) -> str:
    ...
```

/// define
Description

-   Method that converts the current color to an output format supported by the color space. While a number of the
    parameters are common, some may be specific to the color space. The [usage guide](../strings.md#) covers color space
    specific options in more detail.

Parameters

-   Common parameters:

    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `alpha`    | `#!py None`  | Boolean or `#!py3 None` value which determines whether the output includes `alpha`. If `#!py3 None`, the default alpha will only be shown if less than 1. If `#!py3 True`, alpha will always be shown. If `#!py3 False`, alpha will be omitted.
    `precision`| `#!py None`  | An integer, or sequence of integers (one per channel), that sets the [precision](../strings.md#precision) of the output. If `0`, values will be rounded to the nearest integer. If `-1`, when using the `digits` or `sigfig` rounding mode, numbers will be output at the highest precision. If `#!py None`, the class object's default precision will be used, which is `#!py 5` by default.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.
    `fit`      | `#!py True`  | A boolean, string, or dictionary that controls whether gamut mapping is performed on string creation. By default, colors will be fit to their own color space. This can be disabled by setting to `#!py3 False`. A string can be used to set a specific gamut mapping method, or a dictionary that defines the method with parameters.
    `color`    | `#!py False` | A boolean that will determine if the `color(space coord+ / alpha)` format is used for string output. Has highest precedence.
    `none`     | `#!py False` | A boolean that determines if undefined channels are output as `none`. If `#!py False`, undefined channels will be resolved as defined values.
    `percent`  | `#!py False` | A boolean, or sequence of booleans (one per channel), that will output color channels as percents. Not all color spaces support percents, or may support percents only in certain scenarios. Legacy HSL output (`comma=True`) always uses percents for saturation and lightness. Legacy RGB output only uses percents if enabled for all three color channels.

    sRGB specific parameters:

    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `hex`      | `#!py False` | String output will be in `#RRGGBBAA` format.
    `names`    | `#!py False` | Boolean indicating a preference for CSS color names. When translating a color to its closest hex form, if that hex value matches a CSS color name, that color name will be returned as the output. `hex` does not have to be `#!py3 True` for this to apply.
    `compress` | `#!py False` | If `hex` is `#!py3 True` and `compress` is `#!py3 True`, hex values will be compressed if possible: `#RRGGBBAA` --> `#RGBA`.
    `upper`    | `#!py False` | If `hex` is `#!py3 True` and `upper` is `#!py3 True`, hex values will be output in uppercase.

    Space dependent parameters:

    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `comma`    | `#!py False` | If supported by the color space and the current output format, commas will be used instead of space format: `rgb(0 0 0 / 1)` --> `rgba(0, 0, 0, 1)`.
    `angle`    | `#!py 'deg'` | If the color space has an angular channel, controls the unit used for the output: `deg`, `rad`, `grad`, or `turn`. Spaces defined with other units, such as Msh, may use a different default.

Return

-   Returns a string representation of the current color.
///

## `#!py Color.luminance` {#luminance}

```py
def luminance(
    self,
    *,
    white: VectorLike | None = cat.WHITES['2deg']['D65']
) -> float:
    ...
```

/// define
Description

-   Get the relative luminance. Relative luminance is obtained from the Y coordinate in the XYZ color space. XYZ, in
    this case, has a D65 white point.

Parameters

- 
    Parameters  | Defaults                         | Description
    ----------- | -------------------------------- | -----------
    `white`     | `#!py cat.WHITES['2deg']['D65']` | Specify the white in which to chromatically adapt the points from, if none is specified, the current color's white point is assumed.

Return

-   Returns a float indicating the relative luminance.
///

## `#!py Color.contrast` {#contrast}

```py
def contrast(
    self,
    color: ColorInput,
    method: str | None = None
) -> float:
    ...
```

/// define
Description

-   Get the contrast ratio based on the relative luminance between two colors.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | -------------| -----------
    `color`    |              | A color string, [`Color`](#color) object, or dictionary representing a color.
    `method`   | `#!py None`  | Specify the method used to obtain the contrast value. If `#!py None`, the default specified by the class will be used.

Return

-   Returns a float indicating the contrast ratio between two colors.
///

## `#!py Color.distance` {#distance}

```py
def distance(
    self,
    color: ColorInput,
    *,
    space: str = "lab"
) -> float:
    ...
```

/// define
Description

-   Performs a euclidean distance algorithm on two colors.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `color`    |              | A color string, [`Color`](#color) object, or dictionary representing a color.
    `space`    | `#!py3 "lab"`| Color space to perform distancing algorithm in.

Return

-   Returns a float indicating euclidean distance between the two colors.
///

## `#!py Color.delta_e` {#delta_e}

```py
def delta_e(
    self,
    color: ColorInput,
    *,
    method: str | None = None,
    **kwargs: Any
) -> float:
    ...
```

/// define
Description

-   Performs a delta E distance algorithm on two colors. Default algorithm that is used is Delta E 1976 (`76`). Some
    methods have additional weighting that can be configured through method specific options which are represented by
    `**kwargs`.

    Available methods:

    Name                                     | Input           | Parameters
    ---------------------------------------- | --------------- | --------------------
    [∆E^\*^~ab~][de76]\ (CIE76)              | `76`            | `space="lab-d65"`
    [∆E^\*^~cmc~][decmc]\ (CMC\ l:c\ (1984)) | `cmc`           | `l=2, c=1, space="lab-d65"`
    [∆E^\*^~94~][de94]\ (CIE94)              | `94`            | `kl=1, k1=0.045, k2=0.015, space="lab-d65"`
    [∆E^\*^~00~ ][de2000]\ (CIEDE2000)       | `2000`          | `kl=1, kc=1, kh=1, space="lab-d65"`
    [∆E~HyAB~][dehyab]\ (HyAB)               | `hyab`          | `space="lab-d65"`
    ∆E~ok~                                   | `ok`            | `scalar=1`
    [∆E~itp~][deitp]\ (ICtCp)                | `itp`           | `scalar=720`
    [∆E~z~][dez]\ (Jzazbz)                   | `jz`            |
    [∆E~99o~][de99o]\ (DIN99o)               | `99o`           |
    ∆E~cam02~                                | `cam02`         | `space="cam02-ucs"`
    ∆E~cam16~                                | `cam16`         | `space="cam16-ucs"`
    ∆E~HCT~                                  | `hct`           |
    ∆E~helmlab~                              | `helmlab`       |
    [∆E~evenlab~][deevenlab]\ (Evenlab)      | `evenlab`       |

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `color`    |              | A color string, [`Color`](#color) object, or dictionary representing a color.
    `method`   | `#!py None`  | String that specifies the method to use. If `#!py3 None`, the default will be used.
    `**kwargs` |              | Any distancing specific parameters to pass to ∆E method.

Return

-   Returns a float indicating the delta E distance between the two colors.
///

## `#!py Color.closest` {#closest}

```py
def closest(
    self,
    colors: Sequence[ColorInput],
    *,
    method: str | None = None,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Given a list of colors, calculates the closest color to the calling color object.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `colors`   |              | A list of color strings, [`Color`](#color) objects, and/or dictionaries representing a color.
    `method`   | `#!py None`  | String that specifies the method of color distancing to use.
    `**kwargs` |              | Any distancing specific parameters to pass to ∆E method.

Return

-   The [`Color`](#color) that is closest to the calling color object. If an empty list is passed in, a
    `#!py3 ValueError` will be raised.
///

## `#!py Color.mask` {#mask}

```py
def mask(
    self,
    channel: str | Sequence[str],
    *,
    invert: bool = False,
    in_place: bool = False
) -> Self:
    ...
```

/// define
Description

-   The `mask` method will set any and all specified channels to `NaN`. If `invert` is set to `#!py True`, `mask` will
    set any and all channels not specified to `NaN`.

Parameters

- 
    Parameters  | Defaults      | Description
    ----------- | ------------- | -----------
    `channel`   |               | A string specifying a channel, or a list of strings specifying multiple channels. Specified channels will be masked (or the only channels not masked if `invert` is `#!py3 True`).
    `invert`    | `#!py False`  | Use inverse masking logic and mask all channels that are not specified.
    `in_place`  | `#!py False`  | Boolean used to determine if the current color should be modified "in place" or a new [`Color`](#color) object should be returned.

Return

-   Returns a reference to the masked [`Color`](#color) object. If `in_place` is `True`, the return will be a
    reference to the current [`Color`](#color) object.
///

## `#!py Color.interpolate` {#interpolate}

```py
@classmethod
def interpolate(
    cls,
    colors: Sequence[ColorInput | interpolate.stop | Callable[..., float]],
    *,
    space: str | None = None,
    out_space: str | None = None,
    progress: Mapping[str, Callable[..., float]] | Callable[..., float] | None = None,
    hue: str = util.DEF_HUE_ADJ,
    premultiplied: bool = True,
    extrapolate: bool = False,
    domain: Vector | None = None,
    method: str | None = None,
    padding: float | tuple[float, float] | None = None,
    carryforward: bool | None = None,
    powerless: bool | None = None,
    **kwargs: Any
) -> Interpolator[Self]:
    ...
```

/// define
Description

-   The `interpolate` method creates a function that takes a value between 0 - 1 and interpolates a new color based on
    the input value.

    If more than one color is provided, the returned function will span the interpolations between all the provided
    colors with the same range of 0 - 1.

    Interpolation can be customized by limiting the interpolation to specific color channels, providing custom
    interpolation functions, and even adjusting the hue logic used.

    [`stop`](#stop) objects can be wrapped around colors to specify new color stops and easing functions can be placed
    between colors to alter the transition progress between the two colors.

    Hue\ Evaluation | Description
    --------------- | -----------
    `shorter`       | Angles are adjusted so that θ₂ - θ₁ ∈ [-180, 180].
    `longer`        | Angles are adjusted so that θ₂ - θ₁ ∈ {[-360, -180], [180, 360]}.
    `increasing`    | Angles are adjusted so that θ₂ - θ₁ ∈ [0, 360].
    `decreasing`    | Angles are adjusted so that θ₂ - θ₁ ∈ [-360, 0]
    `specified`     | No fixup is performed. Angles are interpolated in the same way as every other component.

    The method of interpolation can also be selected via the `method` parameter.

    Method                | Description
    --------------------- | -----------
    `linear`              | A linear interpolation that employs piecewise logic to interpolate between two or more colors.
    `continuous`          | A piecewise linear interpolation that interpolates undefined values through, and between, multiple colors.
    `bspline`             | An interpolation method that employs cubic B-spline curves to calculate an interpolation path through multiple colors.
    `natural`             | A natural interpolation spline based on the cubic B-spline curve.
    `monotone`            | An interpolation method that utilizes a monotonic cubic spline based on the Hermite spline.
    `catrom`              | Interpolation based on the Catmull-Rom cubic spline.
    `spectral`            | A paint like approach to mixing.
    `spectral-continuous` | The same as `spectral`, but undefined values are handled like they are in `continuous`.

Parameters

- 
    Parameters      | Defaults          | Description
    --------------- | ----------------- | -----------
    `colors`        |                   | A list of color strings, [`Color`](#color) objects, dictionaries representing a color, [`stop`](#stop) objects, or easing functions.
    `space`         | `#!py None`       | Color space to interpolate in. If `#!py None`, the class object's default interpolation space will be used, which is `#!py "oklab"` by default.
    `out_space`     | `#!py None`       | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified by `space`.
    `progress`      | `#!py None`       | An optional function that allows for custom logic to perform non-linear interpolation.
    `hue`           | `#!py "shorter"`  | Define how color spaces which have hue angles are interpolated. Default evaluates between the shortest angle.
    `premultiplied` | `#!py True`       | Use premultiplied alpha when interpolating.
    `extrapolate`   | `#!py False`      | Interpolations should extrapolate when values exceed the domain range ([0, 1] by default).
    `domain`        | `#!py None`       | A list of numbers defining the domain range of the interpolation.
    `method`        | `#!py None`       | The interpolation method to use. If `#!py None`, the class object's default interpolation method will be used, which is `#!py "linear"` by default.
    `padding`       | `#!py None`       | Adjust the padding of the interpolation range.
    `carryforward`  | `#!py None`       | Carry forward undefined channels when converting to the interpolation space. If `#!py None`, will use the class default, [`CARRYFORWARD`](../color.md#override-default-settings), which is `#!py False` by default.
    `powerless`     | `#!py None`       | Treat explicitly defined hues as powerless when the color is considered achromatic. If `#!py None`, will use the class default, [`POWERLESS`](../color.md#override-default-settings), which is `#!py False` by default.

Return

-   Returns a function that takes a range within the specified domain, the default being `[0..1]`. The function returns
    a new, interpolated [`Color`](#color) object.
///

## `#!py Color.steps` {#steps}

```py
@classmethod
def steps(
    cls,
    colors: Sequence[ColorInput | interpolate.stop | Callable[..., float]],
    *,
    steps: int = 2,
    max_steps: int | None = 1000,
    max_delta_e: float = 0,
    delta_e: str | None = None,
    delta_e_args: dict[str, Any] | None = None,
    **interpolate_args: Any
) -> list[Self]:
    ...
```

/// define
Description

-   Creates an `interpolate` function and iterates through it with user defined step parameters to produce discrete
    color steps. Will attempt to provide the minimum number of `steps` without exceeding `max_steps`. If `max_delta_e`
    is provided, the distance between each stop will be cut in half until there are no colors with a distance greater
    than the specified `max_delta_e`. The default ∆E method is used by default, but it can be changed with the `delta_e`
    parameter.

    If more than one color is provided, the steps will be returned from the interpolations between all the provided
    colors.

    Like [`interpolate`](#interpolate), the default interpolation space is `oklab`.

Parameters

- 
    Parameters                 | Defaults                           | Description
    -------------------------- | ---------------------------------- | -----------
    `colors`                   |                                    | A list of color strings, [`Color`](#color) objects, dictionaries representing a color, [`stop`](#stop) objects, or easing functions.
    `steps`                    | `#!py 2`                           | Minimum number of steps.
    `max_steps`                | `#!py 1000`                        | Maximum number of steps.
    `max_delta_e`              | `#!py 0`                           | Maximum delta E distance between the color stops. A value of `0` or less will be ignored.
    `delta_e`                  | `#!py None`                        | A string indicating which [∆E method](../distance.md#delta-e) to use. If nothing is supplied, the class object's current default ∆E method will be used.
    `delta_e_args`             | `#!py None`                        | A dictionary containing keyword arguments to be passed to the `delta_e` method.
    `#!py **interpolate_args`  | See\ [`interpolate`](#interpolate) | Keyword arguments defined in [`interpolate`](#interpolate).

Return

-   List of [`Color`](#color) objects.
///

## `#!py Color.discrete` {#discrete}

```py
@classmethod
def discrete(
    cls,
    colors: Sequence[ColorInput | interpolate.stop | Callable[..., float]],
    *,
    space: str | None = None,
    out_space: str | None = None,
    steps: int | None = None,
    max_steps: int | None = 1000,
    max_delta_e: float = 0,
    delta_e: str | None = None,
    delta_e_args: dict[str, Any] | None = None,
    domain: Vector | None = None,
    **interpolate_args: Any
) -> Interpolator[Self]:
    ...
```

/// define
Description

-   Generates an `interpolate` function with a discrete color scale. By default it assumes as many discrete colors as
    the user inputs, but `steps` can be used to generate more or less using the input colors. As `discrete` is built on
    [`steps`](#steps), it takes all the same arguments.

    Like [`interpolate`](#interpolate), the default interpolation space is `oklab`.

Parameters

- 
    Parameters                       | Defaults                           | Description
    -------------------------------- | ---------------------------------- | -----------
    `colors`                         |                                    | A list of color strings, [`Color`](#color) objects, dictionaries representing a color, [`stop`](#stop) objects, or easing functions.
    `space`                          | `#!py None`                        | Color space to interpolate in. If `#!py None`, the class object's default interpolation space will be used, which is `#!py "oklab"` by default.
    `out_space`                      | `#!py None`                        | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified by `space`.
    `steps`                          | `#!py None`                        | Minimum number of steps. If `#!py None`, steps will be set to the number of input colors.
    `max_steps`                      | `#!py 1000`                        | Maximum number of steps.
    `max_delta_e`                    | `#!py 0`                           | Maximum delta E distance between the color stops. A value of `0` or less will be ignored.
    `delta_e`                        | `#!py None`                        | A string indicating which [∆E method](../distance.md#delta-e) to use. If nothing is supplied, the class object's current default ∆E method will be used.
    `delta_e_args`                   | `#!py None`                        | A dictionary containing keyword arguments to be passed to the `delta_e` method.
    `domain`                         | `#!py None`                        | A list of numbers defining the domain range of the interpolation.
    `#!py **interpolate_args`        | See\ [`interpolate`](#interpolate) | Keyword arguments defined in [`interpolate`](#interpolate).

Return

-   Returns a function that takes a range within the specified domain, the default being `[0..1]`. The function returns
    a new, interpolated [`Color`](#color) object.
///

## `#!py Color.mix` {#mix}

```py
def mix(
    self,
    color: ColorInput,
    percent: float = util.DEF_MIX,
    *,
    in_place: bool = False,
    **interpolate_args: Any
) -> Self:
    ...
```

/// define
Description

-   Interpolates between two colors returning a color that represents the mixing of the base color and the provided
    `color` mixed at the provided `percent`, where `percent` applies to how much the provided `color` contributes to the
    final result.

Parameters

- 
    Parameters                 | Defaults                           | Description
    -------------------------- | ---------------------------------- | -----------
    `color`                    |                                    | A color string, [`Color`](#color) object, or dictionary representing a color.
    `percent`                  | `#!py 0.5`                         | A numerical value between 0 - 1 representing the percentage at which the parameter `color` will be mixed.
    `in_place`                 | `#!py False`                       | Boolean used to determine if the current color should be modified "in place" or a new [`Color`](#color) object should be returned.
    `#!py **interpolate_args`  | See\ [`interpolate`](#interpolate) | Keyword arguments defined in [`interpolate`](#interpolate).

Return

-   Returns a reference to the new [`Color`](#color) object or a reference to the current [`Color`](#color) if
    `in_place` is `#!py3 True`.
///

## `#!py3 Color.weighted_mix` {#weighted_mix}

```py
@classmethod
def weighted_mix(
    cls,
    colors: Sequence[ColorInput],
    weights: Iterable[float] | None = None,
    *,
    space: str | None = None,
    out_space: str | None = None,
    method: str | None = None,
    premultiplied: bool = True,
    carryforward: bool | None = None,
    powerless: bool | None = None,
    hue: str = 'shorter',
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Apply the mixing of multiple colors using weights.

Parameters

- 
    Parameters      | Defaults         | Description
    --------------- | ---------------- | -----------
    `colors`        |                  | An iterable of color strings, [`Color`](#color) objects, and/or dictionaries representing a color.
    `weights`       | `#!py None`      | An iterable of floats representing weights for the given `colors`.
    `space`         | `#!py None`      | An optional string to specify what color space the colors should be mixed in. If none is provided, the class object's default interpolation space will be used, which is `#!py "oklab"` by default.
    `out_space`     | `#!py None`      | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified via `space`.
    `method`        | `#!py None`      | The interpolation method to use. If `#!py None`, the class object's default interpolation method will be used, which is `#!py "linear"` by default.
    `premultiplied` | `#!py True`      | Specify whether colors should be premultiplied during the averaging process.
    `carryforward`  | `#!py None`      | Carry forward undefined channels when converting to the interpolation space. If `#!py None`, will use the class default, [`CARRYFORWARD`](../color.md#override-default-settings), which is `#!py False` by default.
    `powerless`     | `#!py None`      | Treat explicitly defined hues as powerless when the color is considered achromatic. If `#!py None`, will use the class default, [`POWERLESS`](../color.md#override-default-settings), which is `#!py False` by default.
    `hue`           | `#!py "shorter"` | Define how color spaces which have hue angles are interpolated. Default evaluates between the shortest angle.

Return

-   Returns a reference to the new [`Color`](#color) object representing the weighted mix of the input colors.

///

## `#!py3 Color.average` {#average}

```py
@classmethod
def average(
    cls,
    colors: Iterable[ColorInput],
    weights: Iterable[float] | None = None,
    *,
    space: str | None = None,
    out_space: str | None = None,
    premultiplied: bool = True,
    carryforward: bool | None = None,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Get the average (mean) of all channels given a particular set of input colors.

Parameters

- 
    Parameters       | Defaults    | Description
    ---------------- | ------------| -----------
    `colors`         |             | An iterable of color strings, [`Color`](#color) objects, and/or dictionaries representing a color.
    `weights`        | `#!py None` | An iterable of floats representing weights for the given `colors`.
    `space`          | `#!py None` | An optional string to specify what color space the colors should be averaged in. If none is provided, the class object's default average space will be used, which is `#!py "srgb-linear"` by default.
    `out_space`      | `#!py None` | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified via `space`.
    `premultiplied`  | `#!py True` | Specify whether colors should be premultiplied during the averaging process.
    `carryforward`   | `#!py None` | Carry forward undefined channels when converting to the averaging space. If `#!py None`, will use the class default, [`CARRYFORWARD`](../color.md#override-default-settings), which is `#!py False` by default.

Return

-   Returns a reference to the new [`Color`](#color) object representing the average of the input colors.

///

## `#!py Color.filter` {#filter}

```py
def filter(
    self,
    name: str,
    amount: float | None = None,
    *,
    space: str | None = None,
    in_place: bool = False,
    out_space: str | None = None,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Apply a color filter to alter a given color. The non-CVD filters are based on the W3C [Filter Effects][filter-effects]
    and behave in the same manner. Colors are evaluated in the sRGB Linear color space unless otherwise specified via
    the `space` parameter. No other color space will be accepted except sRGB and sRGB Linear, and CVD filters will only
    accept sRGB Linear.

    An `amount` can be provided to adjust how much the color is filtered. Any clamping that occurs with the `amount`
    parameter, and related ways in which `amount` is applied, follow the W3C [Filter Effects][filter-effects] spec.

    Some filters, such as CVDs, may take additional arguments via `kwargs`.

    Filters           | Name         | Default
    ----------------- | ------------ | -------
    Brightness        | `brightness` | `#!py 1`
    Saturation        | `saturate`   | `#!py 1`
    Contrast          | `contrast`   | `#!py 1`
    Opacity           | `opacity`    | `#!py 1`
    Invert            | `invert`     | `#!py 1`
    Hue\ rotation     | `hue-rotate` | `#!py 0`
    Sepia             | `sepia`      | `#!py 1`
    Grayscale         | `grayscale`  | `#!py 1`

    CVD\ Filters      | Name         | Default
    ----------------- | ------------ | -------
    Protanopia\ CVD   | `protan`     | `#!py 1`
    Deuteranopia\ CVD | `deutan`     | `#!py 1`
    Tritanopia\ CVD   | `tritan`     | `#!py 1`

    CVD\ Correction\ Filters   | Name             | Default
    -------------------------- | ---------------- | -------
    Protanopia\ Correction     | `protan-correct` | `#!py 1`
    Deuteranopia\ Correction   | `deutan-correct` | `#!py 1`
    Tritanopia\ Correction     | `tritan-correct` | `#!py 1`

Parameters

- 
    Parameters  | Defaults       | Description
    ----------- | ---------------| -----------
    `name`      |                | The name of the filter that should be applied.
    `amount`    | See\ above     | A numerical value adjusting to what degree the filter is applied. Input range can vary depending on the filter being used. Default can also depend on the filter being used.
    `space`     | `#!py3 None`   | Color space to apply the filter in. If `#!py None`, sRGB Linear will be used.
    `in_place`  | `#!py3 False`  | Boolean used to determine if the current color should be modified "in place" or a new [`Color`](#color) object should be returned.
    `out_space` | `#!py None`    | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified via `space`.
    `**kwargs`  |                | Additional filter specific parameters.

    CVDs also take an optional `method` parameter that allows for specifying the CVD algorithm to use.

    Simulation\ Approach             | Name
    -------------------------------- | ----
    Brettel 1997                     | `brettel`
    Viénot, Brettel, and Mollon 1999 | `vienot`
    Machado 2009                     | `machado`

    CVD correction filters additionally take an optional `strength` parameter that scales how much of the correction is
    applied. The default is `#!py 1`.

Return

-   Returns a reference to the new [`Color`](#color) object or a reference to the current [`Color`](#color) if
    `in_place` is `#!py3 True`.
///

## `#!py Color.harmony` {#harmony}

```py
def harmony(
    self,
    name: str,
    *,
    space: str | None = None,
    out_space: str | None = None,
    **kwargs: Any
) -> list[Self]:
    ...
```

/// define
Description

-   The `harmony` method uses the current color and returns a set of harmonious colors (including the current color).
    The color harmonies are based on the classical color harmonies of color theory. By default, harmonious colors are
    selected under the perceptually uniform OkLCh color space, but other color spaces can be used.

    Harmony             | Name
    ------------------- | ------------
    Monochromatic       | `mono`
    Complementary       | `complement`
    Split\ Complement   | `split`
    Analogous           | `analogous`
    Triadic             | `triad`
    Tetradic\ Square    | `square`
    Tetradic\ Rectangle | `rectangle`
    Wheel               | `wheel`

Parameters

- 
    Parameters  | Defaults       | Description
    ----------- | ---------------| -----------
    `name`      |                | Name of the color harmony to use.
    `space`     | `#!py None`    | Color space under which the harmonies will be calculated. If `#!py None`, the class object's default harmony space will be used, which is `#!py 'oklch'` by default. See [Color Harmonies](../harmonies.md) for details on which color spaces can be used.
    `out_space` | `#!py None`    | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified via `space`.
    `**kwargs`  |                | Any harmony specific parameters to pass to the called harmony.

Return

-   Returns a list of [`Color`](#color) objects.
///

## `#!py Color.tones` {#tones}

```py
def tones(
    self,
    tones: Sequence[float] | None = None,
    *,
    space: str | None = None,
    gamut: str = 'srgb',
    tone_space: str | None = None,
    tolerance: float | None = None
) -> list[Self]:
    ...
```

/// define
Description

-   The `tones` method generates a tonal palette from the current color. Hue and chroma are preserved in the specified
    perceptual space, only reducing chroma to fit the gamut, while lightness is adjusted to match each tone. See
    [Tonal Palettes](../tonal.md) for more details.

    A `#!py ValueError` is raised if `space` or `tone_space` is not a Lab-like or LCh-like space.

Parameters

- 
    Parameters   | Defaults         | Description
    ------------ | ---------------- | -----------
    `tones`      | `#!py None`      | Sequence of tones, 0 - 100, where 0 is black and 100 is SDR white. If `#!py None`, a default set of 18 tones is used.
    `space`      | `#!py None`      | Lab-like or LCh-like space whose hue and chroma are preserved. If `#!py None`, the class object's default tonal space will be used, which is `#!py 'oklch'` by default.
    `gamut`      | `#!py 'srgb'`    | RGB gamut that colors are fit to. HDR gamuts are limited to the SDR range.
    `tone_space` | `#!py None`      | Lab-like or LCh-like space whose lightness is used for the tone. If `#!py None`, `#!py 'lab-d65'` is used.
    `tolerance`  | `#!py None`      | Allowed deviation from the requested tone. The default is `#!py 1e-4`.

Return

-   Returns a list of [`Color`](#color) objects in the color space specified by `gamut`.
///

## `#!py Color.layer` {#layer}

```py
@classmethod
def layer(
    cls,
    colors: Sequence[ColorInput],
    *,
    blend: str | bool = 'normal',
    operator: str | bool = 'source-over',
    space: str | None = None,
    out_space: str | None = None
) -> Self:
    ...
```

> [!warning] Deprecated 7.0
> Using a `#!py bool` for `blend` and `operator` has been deprecated. A specific string should be used and acceptance
> of boolean values will cease to work in the future.

/// define
Description

-   Layer colors on top of each other and apply compositing which consists of a [blend
    mode](../compositing.md#blend-modes) and a [Porter Duff operator](../compositing.md#compositing-operators) for alpha
    compositing. Colors are provided in a list where the left most color is treated as the top most color and the right
    most color is treated as the bottom most color. Colors will be composited in the `srgb` color space unless otherwise
    specified.

    Compositing should generally be applied in RGB-ish color spaces (sRGB, Display P3, A98 RGB, etc.). The algorithm is
    designed only for RGB-ish colors. Specifying a non-RGB-ish color space will raise an error.

    Supported blend modes are:

    Blend Modes  | &nbsp;        | &nbsp;       | &nbsp;
    ------------ | ------------- | ------------ | ------------
    `normal`     | `multiply`    | `darken`     | `lighten`
    `color-burn` | `color-dodge` | `screen`     | `overlay`
    `hard-light` | `exclusion`   | `difference` | `soft-light`
    `hue`        | `saturation`  | `luminosity` | `color`

    Supported Porter Duff operators are:

    Operators          | &nbsp;         | &nbsp;             | &nbsp;
    ------------------ | -------------- | ------------------ | ------------
    `clear`            | `copy`         | `destination`      | `source-over`
    `destination-over` | `source-in`    | `destination-in`   | `source-out`
    `destination-out`  | `source-atop`  | `destination-atop` | `xor`
    `lighter`          | `plus-lighter` | `plus-darker`      | &nbsp;

Parameters

- 
    Parameters  | Defaults              | Description
    ----------- | --------------------- | -----------
    `colors`    |                       | A sequence of color strings, [`Color`](#color) objects, and/or dictionaries representing a color.
    `blend`     | `#!py 'normal'`       | A blend mode to use when compositing. Values should be a string specifying the name of the blend mode to use. [`normal`](../compositing.md#normal) is the default.
    `operator`  | `#!py 'source-over'`  | A Porter Duff operator to use for alpha compositing. Values should be a string specifying the name of the operator to use. [`source-over`](../compositing.md#source-over) is the default.
    `space`     | `#!py3 None`          | A color space to perform the overlay in. If `#!py None`, `srgb` will be used.
    `out_space` | `#!py None`           | Color space that the new color should be in. If `#!py None`, the return color will be in the same color space as specified by `space`.

Return

-   Returns a reference to the new [`Color`](#color) object.
///

## `#!py Color.clip` {#clip}

```py
def clip(
    self,
    space: str | None = None
) -> Self:
    ...
```

/// define
Description

-   Performs simple clipping on color channels that are out of gamut.

Parameters

- 
    Parameters | Defaults      | Description
    ---------- | ------------- | -----------
    `space`    | `#!py None`   | The color space that the color must be mapped to. If space is `#!py None`, then the current color space will be used.

Return

-   Returns a reference to the current [`Color`](#color) after fitting its coordinates to the specified gamut.
///

## `#!py Color.fit` {#fit}

```py
def fit(
    self,
    space: str | None = None,
    *,
    method: str | None = None,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Fits color to the current or specified color gamut.

    By default, `raytrace` gamut mapping is used. This is essentially an approach that holds lightness and hue constant
    in a perceptual color space, OkLCh by default, while reducing chroma until the color is in gamut. Ray tracing is
    used to quickly find the gamut surface.

    The supported gamut mapping methods are:

    Name                          | Input
    ----------------------------- | -----
    Clipping                      | `clip`
    Ray\ Tracing Chroma Reduction | `raytrace`
    MINDE Chroma Reduction        | `minde-chroma`
    OkLCh Chroma                  | `oklch-chroma`
    LCh Chroma                    | `lch-chroma`
    Scale                         | `scale`
    Scale Luminance               | `scale-luminance`
    HCT Chroma                    | `hct-chroma`
    OkLCh Cubic                   | `oklch-cubic`

    /// note | Optional Methods
    `hct-chroma` and `oklch-cubic` are not registered in `Color` by default.
    ///

Parameters

- 
    Parameters | Defaults           | Description
    ---------- | ------------------ | -----------
    `space`    | `#!py None`        | The color space that the color must be mapped to. If space is `#!py None`, then the current color space will be used.
    `method`   | `#!py None`        | String that specifies which gamut mapping method to use. If `#!py None`, the class object's default method will be used, which is `#!py "raytrace"` by default.
    `**kwargs` |                    | Any supported parameters that should be passed to the gamut mapping method or to special gamuts.

Return

-   Returns a reference to the current [`Color`](#color) after fitting its coordinates to the specified gamut.
///

## `#!py Color.tonemap` {#tonemap}

```py
def tonemap(
    self,
    source: float,
    target: float | None = None,
    *,
    white: float = 203.0,
    method: str | None = None,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Compresses the brightness of a color from the peak luminance of the source to the peak luminance of the target. Colors
    are not guaranteed to be in gamut afterwards, so if this is required, [`fit`](#fit) should be called after. See [Tone
    Mapping](../tonemap.md) for more details.

    The supported tone mapping methods are:

    Name              | Input
    ----------------- | -----
    BT.2390           | `bt2390`
    Extended Reinhard | `reinhard`

Parameters

- 
    Parameters | Defaults      | Description
    ---------- | ------------- | -----------
    `source`   |               | Peak luminance of the source in cd/m^2^.
    `target`   | `#!py None`   | Peak luminance of the target in cd/m^2^. If `#!py None`, `white` is used.
    `white`    | `#!py 203.0`  | Luminance of SDR white in cd/m^2^. Only needs to be changed if using color spaces that do not place SDR white at 203 cd/m^2^.
    `method`   | `#!py None`   | String that specifies which tone mapping method to use. If `#!py None`, the class object's default method will be used, which is `#!py "bt2390"` by default.
    `**kwargs` |               | Any supported parameters that should be passed to the tone mapping method. All default methods support `apply`, `blend`, and `space`.

Return

-   Returns a reference to the current [`Color`](#color) after tone mapping it.
///

## `#!py Color.in_gamut` {#in_gamut}

```py
def in_gamut(
    self, space: str | None = None,
    *,
    tolerance: float | None = None,
    **kwargs: Any
) -> bool:
    ...
```

/// define
Description

-   Checks if the current color is in the current or specified gamut.

Parameters

- 
    Parameters | Defaults         | Description
    ---------- | ---------------- | -----------
    `space`    | `#!py None`      | The color space that the color must be fit within. If space is `#!py None`, then the current color space will be used.
    `tolerance`| `#!py None`      | Tolerance allowed when checking bounds of color. If `#!py None`, the default is used.
    `**kwargs` |                  | Any supported parameters that should be passed to the gamut mapping method or to special gamuts.

Return

-   Returns a boolean indicating whether the color is in the specified gamut.
///

## `#!py Color.get` {#get}

```py
@overload
def get(self,
    name: str,
    *,
    nans: bool = True,
    precision: int | Sequence[int] | None = None,
    rounding: str | None = None
) -> float:
    ...

@overload
def get(
    self,
    name: list[str] | tuple[str, ...],
    *,
    nans: bool = True,
    precision: int | Sequence[int] | None = None,
    rounding: str | None = None
) -> Vector:
    ...

def get(
    self,
    name: str | list[str] | tuple[str, ...],
    *,
    nans: bool = True,
    precision: int | Sequence[int] | None = None,
    rounding: str | None = None
) -> float | Vector:
    ...
```

/// define
Description

-   Retrieves the coordinate value from the specified channel or values from a sequence of specified channels. Channels
    must be a channel name in the current color space or a channel name in the specified color space using the syntax:
    `space.channel`.

Parameters

- 
    Parameters | Defaults           | Description
    ---------- | ------------------ | -----------
    `name`     |                    | Channel name or sequence of channel names. Channel names can define the color space and channel name to retrieve value from a different color space.
    `nans`     | `#!py True`        | Determines whether an undefined value is allowed to be returned. If disabled, undefined values will be resolved before returning.
    `precision`| `#!py None`  | Return value rounded to the specified precision. `0` will result in integer rounding. If `#!py None`, the value is returned as is. If the precision is a sequence, each returned coordinate will be rounded according to the precision at the corresponding index in the sequence.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.

Return

-   Returns a numerical value that is stored internally for the specified channel, or a calculated value in the case
    that a channel in a different color space is requested. If more than one value is requested, a list of numerical
    values will be returned.
///

## `#!py Color.set` {#set}

```py
def set(
    self,
    name: str | dict[str, float | Callable[..., float]],
    value: float | Callable[..., float] | None = None,
    *,
    nans: bool = True
) -> Self:
    ...
```

/// define
Description

-   Sets the given value to the specified channel. If the `name` is provided in the form `space.channel`, the value will
    be applied to the channel of the specified color space while keeping current color space the same.

    The `value` can be a numerical value or a function that accepts a numerical channel value and returns a numerical
    channel value.


    `name` can also be a dictionary of channels, each with a `value`. In this case, the `value` parameter of the
    function can be ignored.

    This function returns the current color's reference so that multiple sets can be chained together.

Parameters

- 
    Parameters | Defaults           | Description
    ---------- | ------------------ | -----------
    `name`     |                    | A string containing a channel name or color space and channel separated by a `.` specifying what channel to set. If `value` is omitted, `name` can also be a dictionary containing multiple channels, each specifying their own value to set.
    `value`    |                    | A numerical value or a function.
    `nans`     | `#!py True`        | When doing relative sets via a callback input, determines whether the channel value passed to the callback can be an undefined value. If set to `#!py False`, the value is ensured to be a real number.

Return

-   Returns a reference to the current [`Color`](#color) object.
///

## `#!py Color.coords` {#coords}

```py
def coords(
    self,
    *,
    nans: bool = True,
    precision: int | Sequence[int] | None = None,
    rounding: str | None = None
) -> Vector:
    ...
```

/// define
Description

-   Get the color channels (no alpha). If `nans` is set to `#!py False`, all undefined values will be returned as
    defined.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `nans`     | `#!py True`  | If `nans` is set to `#!py False`, all undefined values will be returned as defined.
    `precision`| `#!py None`  | Return value rounded to the specified precision. `0` will result in integer rounding. If `#!py None`, the value is returned as is. If the precision is a sequence, each returned coordinate will be rounded according to the precision at the corresponding index in the sequence.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.

Return

-   Returns a list of `#!py float` values, one for each color channel.

///

## `#!py Color.alpha` {#alpha}

```py
def alpha(
    self,
    *,
    nans: bool = True,
    precision: int | None = None,
    rounding: str | None = None
) -> float:
    ...
```

/// define
Description

-   Get the alpha channel's value. If `nans` is set to `#!py False`, an undefined value will be returned as defined.

-   As with the other channels, a `precision` of `#!py 0` will round the alpha to a whole integer, which for alpha means
    `#!py 0` or `#!py 1`.

Parameters

- 
    Parameters | Defaults     | Description
    ---------- | ------------ | -----------
    `nans`     | `#!py True`  | If `nans` is set to `#!py False`, an undefined value will be returned as defined.
    `precision`| `#!py None`  | Return value rounded to the specified precision. `0` will result in integer rounding. If `#!py None`, the value is returned as is.
    `rounding` | `#!py None`  | The [rounding mode](../strings.md#rounding) used with `precision`: `digits`, `sigfig`, or `decimal`. If `#!py None`, the class object's default rounding mode will be used.

Return

-   Returns a `#!py float`.
///

## `#!py Color.is_achromatic` {#is_achromatic}

```py
def is_achromatic(
    self
) -> bool:
    ...
```

/// define
Description

-   Can be called on any color to determine if the color is achromatic. If a color is achromatic, or very close to
    achromatic, it will return `#!py True`.

Return

-   Returns a boolean indicating whether the color is achromatic.
///

## `#!py Color.is_nan` {#is_nan}

```py
def is_nan(
    self,
    name: str
) -> bool:
    ...
```

/// define
Description

-   Retrieves the coordinate value from the specified channel and checks whether the value is undefined (set to NaN).
    Channel must be a channel name in the current color space or a channel name in the specified color space using the
    syntax: `space.channel`.

Parameters

- 
    Parameters | Defaults           | Description
    ---------- | ------------------ | -----------
    `name`     |                    | A string indicating what channel property to check.

Return

-   Returns a boolean indicating whether the specified color space's channel is `NaN`.
///

## `#!py Color.white` {#white}

```py
def white(
    self,
    cspace: str = 'xyz'
) -> Vector:
    ...
```

/// define
Description

-   Retrieves the white point for the current color's color space.

Parameters

- 
    Parameters  | Defaults           | Description
    ----------- | ------------------ | -----------
    `cspace`    | `#!py 'xyz'`       | A string indicating the form in which the white point is returned: `xyz`, `xy-1931`, `uv-1960`, or `uv-1976`.

Return

-   Returns a set of XYZ coordinates that align with the white point for the given color space. If a chromaticity space
    is specified via `cspace`, 2D chromaticity coordinates (without luminance) will be returned instead.
///

## `#!py Color.blackbody` {#blackbody}

```py
@classmethod
def blackbody(
    cls,
    space: str,
    temp: float,
    duv: float = 0.0,
    *,
    method: str | None = None,
    scale: bool = True,
    scale_space: str | None = None,
    max_saturation: bool = True,
    clip_negative: bool = False,
    preserve_luminance: bool = False,
    **kwargs: Any
) -> Self:
    ...
```

/// define
Description

-   Creates a color from a temperature in Kelvin and an optional ∆~uv~. The color will be scaled within the linear RGB
    space specified by `scale_space` and can be disabled by setting `scale` to `#!py False`. By default, the
    Robertson 1968 algorithm is used and can be configured via `method`.

Parameters

- 
    Parameters           | Defaults             | Description
    -------------------- | -------------------- | -----------
    `space`              |                      | Color space that the new color should be in.
    `temp`               |                      | A positive temperature in Kelvin. Accepted range of temperature is based on the algorithm.
    `duv`                | `#!py 0.0`           | An optional ∆~uv~ specifying the distance from the black body curve.
    `method`             | `#!py None`          | A string specifying the algorithm to use. By default `robertson-1968` is used.
    `scale`              | `#!py True`          | Scale the color with a linear RGB color space as defined by `scale_space`.
    `scale_space`        | `#!py 'srgb-linear'` | If `scale` is enabled, `scale_space` defines the RGB color space in which the returned color should be scaled within. The color space should be a linear space for best results. If undefined, `srgb-linear` will be used.
    `max_saturation`     | `#!py True`          | Whether to return colors with maximum saturation, discarding luminance.
    `clip_negative`      | `#!py False`         | Enable simple clipping of negative values opposed to lifting the channels to eliminate the negative values before scaling.
    `preserve_luminance` | `#!py False`         | Prioritize preserving luminance instead of colorfulness.
    `**kwargs`           |                      | Any plugin specific parameters to pass to the `blackbody` method.

Return

-   Returns a reference to the new [`Color`](#color) object.
///

## `#!py Color.cct` {#cct}

```py
def cct(
    self,
    *,
    method: str | None = None,
    **kwargs: Any
) -> Vector:
    ...
```

/// define
Description

-   Returns the associated CCT and ∆~uv~ for a given color. If the color is beyond an acceptable range for the
    algorithm or the color is very far from the locus, the result may be surprising.

Parameters

- 
    Parameters  | Defaults             | Description
    ----------- | -------------------- | -----------
    `method`    | `#!py None`          | A string specifying the algorithm to use. By default `robertson-1968` is used.
    `**kwargs`  |                      | Any plugin specific parameters to pass to the `cct` method.

Return

-   Returns a list containing the correlated color temperature in Kelvin and the ∆~uv~.
///

## `#!py Color.wavelength` {#wavelength}

```py
def wavelength(
    self,
    *,
    white: VectorLike | None = None,
    complementary: bool = False,
    closest: bool = True
) -> tuple[float, Vector, Vector]:
    ...
```

/// define
Description

-   Returns the associated dominant wavelength for the color. Also returns two points representing the intersections
    with the spectral locus. Both points will be the same unless there is no dominant wavelength, in which case, the
    complementary angle will be returned with a negative sign and the two points will be the intersection with the "line
    of purples" and the intersection at the complementary wavelength.

    If `complementary` is set to `#!py True`, the complementary wavelength is returned instead of the
    dominant, unless it cannot be found, in which case, the dominant is returned with a negative sign.

Parameters

- 
    Parameters      | Defaults     | Description
    --------------- | ------------ | -----------
    `white`         | `#!py None`  | The white point to calculate the wavelengths relative to. If `#!py None` (the default) is passed, the current color space's white point will be used.
    `complementary` | `#!py False` | A boolean indicating whether the complementary wavelength should be returned instead of the dominant.
    `closest`       | `#!py True`  | A boolean indicating whether the returned wavelength will be rounded to the nearest whole wavelength. This does not affect the intersection points.

Return

-   Returns a tuple containing the wavelength and two intersection points.
///


## `#!py Color.from_wavelength` {#from_wavelength}


```py
@classmethod
def from_wavelength(
    cls,
    space: str,
    wavelength: float,
    *,
    white: VectorLike | None = None,
    scale: bool = True,
    scale_space: str | None = None,
    max_saturation: bool = True,
    clip_negative: bool = False,
    preserve_luminance: bool = False
) -> Self:
    ...
```

/// define
Description

-   Creates a color from a wavelength.

Parameters

- 
    Parameters           | Defaults             | Description
    -------------------- | -------------------- | -----------
    `space`              |                      | Color space that the new color should be in.
    `wavelength`         |                      | A number indicating the wavelength to translate to a color.
    `scale`              | `#!py True`          | Scale the color with a linear RGB color space as defined by `scale_space`.
    `white`              | `#!py None`          | A tuple defining an arbitrary white point to be used as the reference for the wavelength.
    `scale_space`        | `#!py 'srgb-linear'` | If `scale` is enabled, `scale_space` defines the RGB color space in which the returned color should be scaled within. The color space should be a linear space for best results. If undefined, `srgb-linear` will be used.
    `max_saturation`     | `#!py True`          | Whether to return colors with maximum saturation, discarding luminance. This is enabled by default.
    `clip_negative`      | `#!py False`         | Enable simple clipping of negative values opposed to lifting the channels to eliminate the negative values before scaling.
    `preserve_luminance` | `#!py False`         | Prioritize preserving luminance instead of colorfulness.

Return

-   Returns a reference to the new [`Color`](#color) object.
///

## `#!py Color.chromatic_adaptation` {#chromatic_adaptation}

```py
@classmethod
def chromatic_adaptation(
    cls,
    w1: VectorLike,
    w2: VectorLike,
    xyz: VectorLike,
    *,
    method: str | None = None
) -> Vector:
    ...
```

/// define
Description

-   A class method that converts an XYZ set of coordinates between two given white points. The first white point must
    match the white point of the current coordinates and the second white point must be the desired white point to use.
    `method` dictates the method of chromatic adaptation to use.

Parameters

- 
    Parameters | Defaults           | Description
    ---------- | ------------------ | -----------
    `w1`       |                    | Current white point of the XYZ coordinates.
    `w2`       |                    | Desired white point of the XYZ coordinates.
    `xyz`      |                    | The XYZ coordinates to adapt.
    `method`   | `#!py3 None`       | The method of chromatic adaptation to use. If not specified, the current class's default method will be used.

Return

-   Returns a set of XYZ coordinates that have been chromatically adapted to the desired white point.
///

## `#!py Color.xy` {#xy}

```py
def xy(
    self,
    *,
    white: VectorLike | None = None
) -> Vector:
    ...
```

/// define
Description

-   Retrieves the CIE 1931 (x, y) chromaticity coordinates for a given color.

Parameters

- 
    Parameters  | Defaults           | Description
    ----------- | ------------------ | -----------
    `white`     | `#!py None`        | Specify the white in which to chromatically adapt the points from, if none is specified, the current color's white point is assumed.

Return

-   Returns a list of CIE 1931 (x, y) chromaticity points for the given color. The XYZ translation to xy will use the
    current color's white point to ensure the values are relative to the proper white point.
///

## `#!py Color.uv` {#uv}

```py
def uv(
    self,
    mode: str = '1976',
    *,
    white: VectorLike | None = None
) -> Vector:
    ...
```

/// define
Description

-   Retrieves the UCS 1960 (u, v) chromaticity coordinates for a given color or the CIE 1976 UCS (u', v') chromaticity
    coordinates, the latter being the default.

Parameters

- 
    Parameters  | Defaults           | Description
    ----------- | ------------------ | -----------
    `mode`      | `#!py3 '1976'`     | A string indicating what mode to use. `1976` refers to the (u', v') points as described by CIE 1976 UCS and `1960` describes the (u, v) points as documented by CIE 1960 UCS.
    `white`     | `#!py None`        | Specify the white in which to chromatically adapt the points from, if none is specified, the current color's white point is assumed.

Return

-   Returns a list of (u, v) -- either 1976 (u', v') or 1960 (u, v) -- chromaticity points for the given color. The XYZ
   translation to uv will use the current color's white point to ensure the values are relative to the proper white
   point.
///

## `#!py Color.split_chromaticity` {#split_chromaticity}

```py
def split_chromaticity(
    self,
    cspace: str = 'uv-1976',
    *,
    white: VectorLike | None = None
) -> Vector:
    ...
```

/// define
Description

-   Retrieves the 1931 xy, 1960 uv, or 1976 u'v' chromaticity coordinates with the luminance (Y). Coordinates are
    returned in the format specified by `cspace` and will use the white point of the current color.

Parameters

- 
    Parameters  | Defaults           | Description
    ----------- | ------------------ | -----------
    `cspace`    | `#!py 'uv-1976'`   | A string indicating what chromaticity space to use. `uv-1976` being the default.
    `white`     | `#!py None`        | Specify the white in which to chromatically adapt the points from, if none is specified, the current color's white point is assumed.

Return

-   Returns a list of chromaticity coordinates. Results will either be in [x, y, Y] for 1931 xy, [u, v, Y] for 1960 uv,
    or [u', v', Y] for 1976 u'v'.
///

## `#!py Color.chromaticity` {#chromaticity}

```py
@classmethod
def chromaticity(
    cls,
    space: str,
    coords: VectorLike,
    cspace: str = 'uv-1976',
    *,
    white: VectorLike | None = None,
    scale: bool = False,
    scale_space: str | None = None,
    max_saturation: bool = False,
    clip_negative: bool = False,
    preserve_luminance: bool = False
) -> Self:
    ...
```

/// define
Description

-   Returns a color that satisfies the provided chromaticity coordinates. Coordinates can be in the form 1931 xyY, 1960
    uvY, or 1976 u'v'Y and can be configured via `cspace`. The target space to convert to should be specified via
    `space`. Chromaticity coordinates should match the white point of the targeted space, but if they do not, the white
    point of the chromaticity coordinates can be specified with `white`.

Parameters

- 
    Parameters           | Defaults             | Description
    -------------------  | -------------------- | -----------
    `space`              |                      | Color space to convert the chromaticities to.
    `coords`             |                      | The chromaticity coordinates. Values can be in either 2D form or 3D form (with luminance Y).
    `cspace`             | `#!py 'uv-1976'`     | A string indicating what chromaticity space to use. `uv-1976` being the default.
    `white`              | `#!py None`          | Specify the white in which to chromatically adapt the points from, if none is specified, the targeted color's white point is assumed.
    `scale`              | `#!py False`         | Scale the color with a linear RGB color space as defined by `scale_space`.
    `scale_space`        | `#!py 'srgb-linear'` | If `scale` is enabled, `scale_space` defines the RGB color space in which the returned color should be scaled within. The color space should be a linear space for best results. If undefined, `srgb-linear` will be used.
    `max_saturation`     | `#!py False`         | Whether to return colors with maximum saturation, discarding luminance.
    `clip_negative`      | `#!py False`         | Enable simple clipping of negative values opposed to lifting the channels to eliminate the negative values before scaling.
    `preserve_luminance` | `#!py False`         | Prioritize preserving luminance instead of colorfulness.

Return

-   Returns a reference to a new [`Color`](#color) object that satisfies the chromaticity coordinates.
///

## `#!py Color.convert_chromaticity` {#convert_chromaticity}

```py
@classmethod
def convert_chromaticity(
    cls,
    cspace1: str,
    cspace2: str,
    coords: VectorLike,
    *,
    white: VectorLike | None = None
) -> Vector:
    ...
```

/// define
Description

-   Converts chromaticity coordinates from one chromaticity space to another. Supported spaces are `xy-1931`, `uv-1960`,
    and `uv-1976`. Additionally, `xyz` can be specified to convert to or from XYZ coordinates.

Parameters

- 
    Parameters  | Defaults           | Description
    ----------- | ------------------ | -----------
    `cspace1`   |                    | Initial chromaticity space for the given coordinates.
    `cspace2`   |                    | Target chromaticity space for the given coordinates.
    `coords`    |                    | The 2D or 3D (with luminance Y) chromaticity coordinates to convert. XYZ coordinates must be 3D.
    `white`     | `#!py None`        | Specify the white point used to align colors like black on the achromatic axis when converting from XYZ.

Return

-   Returns the converted 3D chromaticity coordinates (with luminance Y). If no luminance was provided, it is assumed to
    be 1.
///
