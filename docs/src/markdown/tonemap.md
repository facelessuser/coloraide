---
icon: lucide/sun-dim
---
# Tone Mapping

> [!new] New in 8.21

> [!example] Experimental
> Tone mapping is a new feature and the behavior is subject to change.

HDR colors can be many times brighter than what an SDR display, or even another HDR display, can show. Tone mapping
compresses the brightness of colors so that they fit within what the target can show, while trying to keep the
differences between bright colors visible.

This is not the same as [gamut mapping](./gamut.md). Gamut mapping only corrects colors that are out of gamut, and
usually does so by reducing chroma while preserving lightness. If a color is brighter than white, there is no chroma
left to reduce, and it simply becomes white. Tone mapping darkens bright colors first, even ones that are in gamut, to
make room for those that are brighter.

Below, an orange gets brighter with every step. When only gamut mapped, the color is quickly lost, but if it is tone
mapped first, it is not.

```py play
colors = [Color('rec2100-linear', [i, i * 0.5, i * 0.1]) for i in (0.25, 0.5, 1, 2, 3, 4, 4.9)]
Steps([c.clone().fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000).fit('srgb') for c in colors])
```

## Using Tone Mapping

Tone mapping is performed with the `tonemap` method. It takes the peak luminance of the source and the peak luminance of
the target, both in cd/m^2^ (nits). Like `fit`, it modifies the current color.

```py play
Color('rec2100-pq', [0.75, 0.65, 0.5]).tonemap(1000, 203)
```

ColorAide places SDR white at 203 cd/m^2^ in all of its HDR color spaces, so this is also the default for the target.
If using a color space that does not, see [SDR White](#sdr-white).

Target | Peak                                   | Usage
------ | -------------------------------------- | -----
SDR    | 203                                    | `#!py color.tonemap(4000)`
HDR    | The peak of the display, such as 1000. | `#!py color.tonemap(4000, 1000)`

The source's peak is up to the user. It may be known, such as the peak luminance that a video was mastered for, it can
be measured, or it can just be chosen. ColorAide only works with individual colors, so if an entire image is tone
mapped, its peak must be measured by the user, and the same peak should be used for every pixel. Keep in mind that a few
very bright pixels can cause the whole image to become darker, so using the actual maximum may not give the best
results.

-   Colors that exceed the source's peak are treated as if they were at the peak.
-   If the source's peak does not exceed the target's, colors are not altered.

Tone mapping does not guarantee that colors are in gamut as a color can still be too saturated. If this is required,
colors should be gamut mapped, but always after tone mapping.

```py play
Color('rec2100-linear', [0.1, 4, 0.2]).tonemap(1000).in_gamut('srgb')
Color('rec2100-linear', [0.1, 4, 0.2]).tonemap(1000).fit('srgb').in_gamut('srgb')
```

> [!warning] SDR White Gets Darker
> In order to make room for highlights, SDR white, and any color that is close to it, will be darkened. Avoid tone
> mapping content that is already SDR.
>
> ```py play
> Color('white').tonemap(1000)
> ```

## SDR White

A linear value of `1` is SDR white in ColorAide, so to know the actual luminance of a color, the luminance of SDR white
must be known. All of the HDR color spaces in ColorAide follow CSS and use 203 cd/m^2^, but color spaces provided via
plugins may not. If so, the luminance they use should be specified via `white`, which is then also the default for the
target.

Below, we create a variant of PQ that places SDR white at 100 cd/m^2^.

```py play
from coloraide import util
from coloraide.spaces.rec2100_pq import Rec2100PQ

class PQ100(Rec2100PQ):
    NAME = 'pq-100'
    SERIALIZE = ('--pq-100',)

    def to_base(self, coords):
        return [c / 100 for c in util.eotf_st2084(coords)]

    def from_base(self, coords):
        return util.inverse_eotf_st2084([max(c * 100, 0) for c in coords])

class Custom(Color): ...

Custom.register(PQ100())

Custom('pq-100', [0.75, 0.65, 0.5]).tonemap(1000, white=100)
```

`white` must be specified by the user as it cannot be determined from the color. Once a color is converted to something
like XYZ or sRGB, only its relation to SDR white is known, and not which HDR color space it came from. For the same
reason, if a color is converted between HDR color spaces that do not agree on SDR white, SDR white is preserved, not the
actual luminance.

## Tone Mapping Methods

The method can be specified via the `method` parameter.

Method     | Name       | Description
---------- | ---------- | -----------
BT.2390    | `bt2390`   | The default. Dark colors are left alone, and only colors above a certain point are rolled off. Described in [Report ITU-R BT.2408, Annex 5](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2408-9-2026-PDF-E.pdf), but originally published in BT.2390. Black levels are assumed to be zero.
Reinhard   | `reinhard` | The [extended Reinhard](https://www-old.cs.utah.edu/docs/techreports/2002/pdf/UUCS-02-001.pdf) operator. All colors are darkened to some degree, but it is less sensitive to the source's peak.

```py play
colors = [Color('rec2100-linear', [i] * 3) for i in (0.05, 0.18, 0.5, 1, 2, 3, 4, 4.9)]
Steps([c.clone().fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, method='bt2390').fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, method='reinhard').fit('srgb') for c in colors])
```

The difference is easier to see when the curves are plotted. Here, a source with a peak of 4000 cd/m^2^ is mapped to
SDR. BT.2390 leaves darker colors unchanged, while Reinhard starts to darken them much sooner. Note that both axes are
logarithmic.

![Tone mapping curves](images/diagrams/tone-curves.png#only-dark)
![Tone mapping curves](images/diagrams/tone-curves-light.png#only-light)

### Applying the Curve

Both methods define a curve that maps one luminance to another, but there are different ways to apply that curve to a
color. This has a big influence on the result, and can be controlled via `apply`.

`apply`     | Description
----------- | -----------
`max`       | The default. The curve is applied to the brightest channel, and the other channels are scaled by the same amount. Chromaticity is preserved, and no channel will exceed the target's peak, but bright, saturated colors will be darker.
`luminance` | The curve is applied to the luminance, and all channels are scaled by the same amount. Chromaticity is also preserved, but channels can exceed the target's peak, and gamut mapping may then remove much of the color.
`channels`  | The curve is applied to every channel individually. No channel will exceed the target's peak. Bright colors fade towards white, similar to film, but hues can shift.

```py play
colors = [Color('rec2100-linear', [i, i * 0.5, i * 0.1]) for i in (0.25, 0.5, 1, 2, 3, 4, 4.9)]
Steps([c.clone().tonemap(1000, apply='max').fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, apply='luminance').fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, apply='channels').fit('srgb') for c in colors])
```

The chart below takes an orange, makes it brighter and brighter, and tone maps it with each approach, showing what
happens to its OkLCh channels. `max` preserves the hue and much of the chroma, but is the darkest. `luminance` loses its
chroma after gamut mapping and ends up white. `channels` fades towards white as well, but shifts the hue towards yellow.

![Tone mapping a brighter and brighter orange](images/diagrams/tone-apply.png#only-dark)
![Tone mapping a brighter and brighter orange](images/diagrams/tone-apply-light.png#only-light)

As `max` preserves the color of even the brightest lights, results may not always look natural. `blend` can be used to
mix in some of what `channels` would give, where `0`, the default, is only `max`, and `1` is the same as `channels`. The
brightest channel is the same with both approaches, so only how much colors fade is affected. When tone mapping photos,
a value around `0.25` is a good place to start. `blend` has no effect on `luminance` and `channels`.

```py play
colors = [Color('rec2100-linear', [i, i * 0.5, i * 0.1]) for i in (0.25, 0.5, 1, 2, 3, 4, 4.9)]
Steps([c.clone().tonemap(1000).fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, blend=0.25).fit('srgb') for c in colors])
Steps([c.clone().tonemap(1000, blend=0.5).fit('srgb') for c in colors])
```

Colors are scaled in the `rec2100-linear` color space. A different one can be used via `space`, but it must be a linear
RGB color space. Results of `max` and `channels` depend on which space is used.

## Changing the Default Method

The default method can be changed with a [class override](./color.md#override-default-settings) by setting the `TONEMAP`
property to the name of a registered method.

```py play
class Custom(Color):
    TONEMAP = 'reinhard'

Custom('rec2100-linear', [4, 2, 0.4]).tonemap(1000)
```

If a different curve is desired, a [plugin](./plugins/tonemap.md) can be created.
