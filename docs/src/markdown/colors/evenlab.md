# Evenlab

> [!failure] The Evenlab color space is not registered in `Color` by default

/// html | div.info-container
> [!info | inline | end] Properties
> **Name:** `evenlab`
>
> **White Point:** D65 / 2˚
>
> **Coordinates:**
>
> Name | Range^\*^
> ---- | -----
> `l`  | [0, 1]
> `a`  | [-0.5, 0.5]
> `b`  | [-0.5, 0.5]
>
> ^\*^ Space is not bound to the range and is only used as a reference to define percentage inputs/outputs.

![Evenlab](../images/diagrams/evenlab-3d.png#only-dark)
![Evenlab](../images/diagrams/evenlab-3d-light.png#only-light)
//// figure-caption
The sRGB gamut represented within the Evenlab color space.
////

Evenlab is a perceptual color space derived from CIELab. It keeps CIELab's lightness and its behavior near black, but it
compares a slightly different mix of XYZ and combines the results with new weights, both of which were fitted to
published color experiments. Lastly, it compresses strong chroma as people tell vivid colors apart less well than dull
ones.

Lightness is exactly CIELab D65's lightness scaled to a range of 0 - 1. As it only depends on luminance, colors with the
same lightness also have the same WCAG contrast with any given color.

Evenlab's documented matrices are rounded to 10 digits. ColorAide calculates them from the original definition so that
achromatic colors resolve with 64 bit precision.

Evenlab is the general purpose space and is what [Evenlch](./evenlch.md) and [Evenlab Uniform](./evenlab_uniform.md) are
based on. For color distance, use [∆E~evenlab~](../distance.md#delta-e-evenlab) or Evenlab Uniform.

[Learn more](https://meetevenlab.vercel.app/details.html).
///

## Channel Aliases

Channels | Aliases
-------- | -------
`l`      | `lightness`
`a`      |
`b`      |

**Inputs**

The Evenlab space is not currently supported in the CSS spec, the parsed input and string output formats use the
`#!css-color color()` function format using the custom name `#!css-color --evenlab`:

```css-color
color(--evenlab l a b / a)  // Color function
```

The string representation of the color object and the default string output use the
`#!css-color color(--evenlab l a b / a)` form.

```py play
Color("evenlab", [0.53237, 0.33574, 0.25053])
Color("evenlab", [0.74934, 0.10466, 0.33962]).to_string()
```

## Registering

```py
from coloraide import Color as Base
from coloraide.spaces.evenlab import Evenlab

class Color(Base): ...

Color.register(Evenlab())
```
