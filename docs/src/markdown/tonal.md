---
icon: lucide/swatch-book
---
# Tonal Palettes

> [!new] New in 8.19

> [!example] Experimental
> Tonal palettes are a new feature and the behavior is subject to change.

A tonal palette is a set of colors that share the same hue, but vary in lightness from black to white. They are often
used in design systems where a single color needs a range of light and dark variants for things like backgrounds,
borders, and text.

ColorAide can generate a tonal palette from any color with the `tones` method.

```py play
Steps(Color('blue').tones())
```

## How It Works

The approach is inspired by the [HCT](./colors/hct.md) color space. HCT takes the hue and chroma from one color model,
CAM16, and pairs them with the lightness of another, CIELab, which it calls tone. This makes it easy to create palettes
with good lightness separation as all you have to do is change the tone and reduce the chroma to fit the gamut.

`tones` applies this same idea to any Lab-like or LCh-like color space without needing to create a new hybrid space.

1. Hue and chroma are taken from the color in the specified perceptual space.
2. The perceptual space's lightness is adjusted until the color, after it has been fit to the gamut, has the requested
   tone. By default, tone is CIELab D65 lightness.
3. Colors are fit to the gamut using [ray trace chroma reduction](./gamut.md#ray-tracing-chroma-reduction) in the same
   perceptual space, so hue is held constant as that space defines it.

Solving for the tone is important as many perceptual spaces have a lightness that does not align with CIELab's. Below,
we compare simply setting the lightness in OkLCh with solving for the tone. Notice how much darker the dark colors are
when only the lightness is set.

```py play
tones = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]
c = Color('green').convert('oklch')
Steps([c.clone().set('l', t / 100).fit('srgb', method='raytrace', pspace='oklch') for t in tones])
Steps(c.tones(tones))
```

Plotting the default palette of green on a slice of OkLCh shows the result. The hue stays the same while lightness changes,
and chroma is as high as the color's own, or as high as the gamut allows, getting smaller towards black and white.

![Tonal palette of green](images/diagrams/tonal-slice.png#only-dark)
![Tonal palette of green](images/diagrams/tonal-slice-light.png#only-light)

## Tones

Tones range from 0 to 100, where 0 is black and 100 is SDR white. If no tones are specified, a default set of 18 is
used: 0, 5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 95, 98, 99, and 100. Any list of tones can be provided, and
colors are returned in the order requested.

```py play
Steps(Color('rebeccapurple').tones([20, 40, 60, 80]))
```

Since the input, by default, aligns with the CIELab's lightness, you can check the tone by converting to CIELab and
checking the lightness.


```py play
colors = Color('rebeccapurple').tones([20, 40, 60, 80])
[c.convert('lab-d65')['l'] for c in colors]
```

If a color is within the target gamut, requesting the color's own tone will return the original color.

```py play
c = Color('rebeccapurple')
c.tones([c.convert('lab-d65')['l']])[0].to_string(hex=True)
c.to_string(hex=True)
```

Many design systems label their colors with shade numbers, such as 50 - 950, where a larger number is darker. There is
no standard for what lightness a shade number represents, but if such names are desired, shades can easily be mapped to
whatever tones are preferred.

```py play
shades = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
colors = Color('#1356e7').tones([100 - s / 10 for s in shades])
Steps(colors)
{s: c.to_string(hex=True) for s, c in zip(shades, colors)}
```

## Choosing a Color Space

By default, hue and chroma are preserved in OkLCh, but any registered Lab-like or LCh-like space can be used via the
`space` parameter. Using HCT will produce palettes similar to those found in Material Color Utilities.

As tone is measured the same way no matter which space is used, all of the palettes below have the same lightness at
each step. What differs is the character of the hue and chroma, which is specific to each space. For instance, some
spaces exhibit a purple shift in the blue region, and this will be reflected in the palette.

```py play
Steps(Color('blue').tones(space='oklch'))
Steps(Color('blue').tones(space='hct'))
Steps(Color('blue').tones(space='lch-d65'))
Steps(Color('blue').tones(space='jzczhz'))
```

> [!note]
> Tone is always relative to D65 by default, even if the perceptual space uses a different white point. This keeps tones
> comparable between spaces. The CSS `lch()` space uses a D50 white point, so its lightness will not exactly match the
> tone for chromatic colors. If having the two match is desired, use `lch-d65`.

### Changing the Default Space

The default space can be changed with a [class override](./color.md#override-default-settings) by setting the `TONAL`
property to the name of a registered Lab-like or LCh-like space.

```py play
class Custom(Color):
    TONAL = 'lch-d65'

Steps(Custom('red').tones())
```

## Choosing a Gamut

Palettes are fit to the sRGB gamut by default, but a different RGB gamut can be specified via `gamut`. Colors are
returned in the space of the specified gamut.

```py play
Steps(Color('color(display-p3 1 0 1)').tones(gamut='srgb'))
Steps(Color('color(display-p3 1 0 1)').tones(gamut='display-p3'))
```

> [!note]
> Tones only cover the SDR range. HDR gamuts, such as `rec2100-pq` and `rec2100-hlg`, can be specified, but colors will
> not exceed SDR white. The result is an SDR palette that is encoded in the HDR space.

> [!tip]
> `gamut` should be an RGB space. Spaces that only approximate an RGB gamut, such as Okhsl and Okhsv, may not yield
> accurate tones. Use `srgb` instead.

## Choosing a Tone Space

CIELab D65 lightness is the default as it corresponds directly to luminance, which makes contrast predictable. The
difference in tone between two colors ensures a minimum contrast, no matter their hues. For example, with the WCAG 2.1
contrast ratio, a difference in tone of 40 ensures a contrast of at least 3.1, and a difference of 50 ensures a contrast
of at least 4.4.

```py play
a = Color('yellow').tones([90])[0]
b = Color('blue').tones([40])[0]
Steps([a, b])
a.contrast(b)
```

If the lightness of another space is preferred, it can be specified via `tone_space`. Any registered Lab-like or
LCh-like space can be used. Tones are scaled such that 0 is still black and 100 is still SDR white, regardless of the
range the space's lightness uses.

```py play
Steps(Color('blue').tones())
Steps(Color('blue').tones(tone_space='oklrch'))
Steps(Color('blue').tones(space='jzczhz', tone_space='jzczhz'))
```

> [!warning]
> Predictable contrast should only be expected when using CIELab D65 lightness, or the lightness of a space that shares
> it such as HCT. Additionally, tones are only comparable between palettes that use the same tone space.
