# Evenlab Uniform

> [!failure] The Evenlab Uniform color space is not registered in `Color` by default

/// html | div.info-container
> [!info | inline | end] Properties
> **Name:** `evenlab-uniform`
>
> **White Point:** D65 / 2˚
>
> **Coordinates:**
>
> Name | Range^\*^
> ---- | -----
> `l`  | [0, ~116.61]
> `a`  | [-65, 65]
> `b`  | [-65, 65]
>
> ^\*^ Space is not bound to the range and is only used as a reference to define percentage inputs/outputs.

![Evenlab Uniform](../images/diagrams/evenlab-uniform-3d.png#only-dark)
![Evenlab Uniform](../images/diagrams/evenlab-uniform-3d-light.png#only-light)
//// figure-caption
The sRGB gamut represented within the Evenlab Uniform color space.
////

Evenlab Uniform is a transform of [Evenlab](./evenlab.md) that is specifically meant for color distancing. It adjusts
lightness and chroma such that Euclidean distance approximates how different two colors look, with a distance of 1 being
about a barely visible step.

```py play
Color('red').distance('blue', space='evenlab-uniform')
```

It is useful when an algorithm requires plain distance or needs to average colors, such as finding the nearest color in
a large palette or clustering. To compare just two colors, [∆E~evenlab~](../distance.md#delta-e-evenlab) is a little
more accurate according to Evenlab's author. The two are scaled differently, so their results should not be compared.

It is not meant to be used for interpolation and palettes, use Evenlab or [Evenlch](./evenlch.md) instead.

[Learn more](https://meetevenlab.vercel.app/details.html).
///

## Channel Aliases

Channels | Aliases
-------- | -------
`l`      | `lightness`
`a`      |
`b`      |

**Inputs**

The Evenlab Uniform space is not currently supported in the CSS spec, the parsed input and string output formats use the
`#!css-color color()` function format using the custom name `#!css-color --evenlab-uniform`:

```css-color
color(--evenlab-uniform l a b / a)  // Color function
```

The string representation of the color object and the default string output use the
`#!css-color color(--evenlab-uniform l a b / a)` form.

```py play
Color("evenlab-uniform", [62.674, 54.519, 36.207])
Color("evenlab-uniform", [90.589, 16.751, 48.377]).to_string()
```

## Registering

```py
from coloraide import Color as Base
from coloraide.spaces.evenlab import Evenlab
from coloraide.spaces.evenlab_uniform import EvenlabUniform

class Color(Base): ...

Color.register([Evenlab(), EvenlabUniform()])
```
