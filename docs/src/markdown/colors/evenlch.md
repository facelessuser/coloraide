# Evenlch

> [!failure] The Evenlch color space is not registered in `Color` by default

/// html | div.info-container
> [!info | inline | end] Properties
> **Name:** `evenlch`
>
> **White Point:** D65 / 2˚
>
> **Coordinates:**
>
> Name | Range^\*^
> ---- | -----
> `l`  | [0, 1]
> `c`  | [0, 0.5]
> `h`  | [0, 360]
>
> ^\*^ Space is not bound to the range and is only used as a reference to define percentage inputs/outputs.

![Evenlch](../images/diagrams/evenlch-3d.png#only-dark)
![Evenlch](../images/diagrams/evenlch-3d-light.png#only-light)
//// figure-caption
The sRGB gamut represented within the Evenlch color space.
////

Evenlch is the LCh form of [Evenlab](./evenlab.md). Lightness and chroma are what you'd expect from a normal polar
conversion, but the hue is corrected.

Colors that people see as one hue do not quite lie on a straight line from gray in Evenlab, most notably with blue. In
Evenlch, the hue is the hue that people see, and the angle in Evenlab's a-b plane is derived from it, the lightness, and
the chroma. This means that a constant hue in Evenlch is a slightly curved line in Evenlab, and that the hue will not
match the angle of Evenlab's `a` and `b`.

[Learn more](https://meetevenlab.vercel.app/details.html).
///

## Channel Aliases

Channels | Aliases
-------- | -------
`l`      | `lightness`
`c`      | `chroma`
`h`      | `hue`

**Inputs**

The Evenlch space is not currently supported in the CSS spec, the parsed input and string output formats use the
`#!css-color color()` function format using the custom name `#!css-color --evenlch`:

```css-color
color(--evenlch l c h / a)  // Color function
```

The string representation of the color object and the default string output use the
`#!css-color color(--evenlch l c h / a)` form.

```py play
Color("evenlch", [0.53237, 0.41892, 32.287])
Color("evenlch", [0.74934, 0.35538, 67.215]).to_string()
```

## Registering

```py
from coloraide import Color as Base
from coloraide.spaces.evenlab import Evenlab
from coloraide.spaces.evenlch import Evenlch

class Color(Base): ...

Color.register([Evenlab(), Evenlch()])
```
