---
icon: lucide/funnel
---
# Filters

ColorAide implements a number of filters with each filter being provided as a plugin. Filters simply apply some logic
to transform a color in some specific way. Filters can be used to lighten colors, adjust saturation, or completely
change the color. Filters can even be used to simulate things like [color vision deficiencies](#color-vision-deficiency-simulation).

## W3C Filter Effects

The W3C [Filter Effects Module Level 1][filter-effects] specification outlines a number of filters for use in SVG and
CSS. ColorAide implements all the filters that directly apply to colors. By default, filters are applied in the Linear
sRGB color space, but can be applied in sRGB if requested. All other color spaces will throw an error.

/// tab | Normal
![Normal](./images/colorchart.png)
///

/// tab | Brightness
![Brightness](./images/colorchart-brightness.png)
///

/// tab | Saturate
![Saturate](./images/colorchart-saturate.png)
///

/// tab | Contrast
![Contrast](./images/colorchart-contrast.png)
///

/// tab | Opacity
![Opacity](./images/colorchart-opacity.png){.trans-bg}
///

/// tab | Invert
![Invert](./images/colorchart-invert.png)
///

/// tab | Hue Rotate
![Hue Rotate](./images/colorchart-hue-rotate.png)
///

/// tab | Sepia
![Sepia](./images/colorchart-sepia.png)
///

/// tab | Grayscale
![Grayscale](./images/colorchart-grayscale.png)
///

To apply a specific filter in ColorAide, just call the `filter()` method with the name of the filter you wish to use. If
an `amount` is not provided, the default according to the W3C spec will be used instead.

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('brightness', 0.5).clip() for c in colors])
Steps([c.filter('saturate', 0.5).clip() for c in colors])
Steps([c.filter('contrast', 0.8).clip() for c in colors])
Steps([c.filter('opacity', 0.5).clip() for c in colors])
Steps([c.filter('invert', 1).clip() for c in colors])
Steps([c.filter('hue-rotate', 90).clip() for c in colors])
Steps([c.filter('sepia', 1).clip() for c in colors])
Steps([c.filter('grayscale', 1).clip() for c in colors])
```

> [!tip]
> `filter()` can output the results in any color space you need by setting `out_space`.
>
> ```py play
> Color('#07c7ed').filter('grayscale', 1, out_space='hsl')
> ```

## Color Vision Deficiency Simulation

Color blindness or color vision deficiency (CVD) affects approximately 1 in 12 men (8%) and 1 in 200 women. CVD affects
millions of people in the world, and many people have no idea that they are color blind and not seeing the full spectrum
that others see.

CVD simulation allows those who do not suffer with one of the many different variations of color blindness to simulate
what someone with a CVD would see. Keep in mind that these are just approximations, and that a given type of CVD can be
quite different from person to person in severity.

The human eye has 3 types of cones that are used to perceive colors. Each of these cones can become deficient, either
through genetics, or other means. Each type of cone is responsible for perceiving different wavelengths of light. A CVD
occurs when one or more of these cones are missing or not functioning properly. There are severe cases where one of the
three cones will not perceive color at all, and there are others where the cones may just be less sensitive.

### Dichromacy

Dichromacy is a type of CVD that has the characteristics of essentially causing the person to only have two functioning
cones for perceiving colors. This essentially flattens the color spectrum into a 2D plane. Protanopia describes the CVD
where the cone responsible for long wavelengths does not function, deuteranopia describes the CVD affecting the cone
responsible for processing medium wavelengths, and tritanopia describes deficiencies with the cone responsible for short
wavelengths.

/// tab | Normal
![Normal](./images/colorchart.png)
///

/// tab | Protanopia
![Protanopia](./images/colorchart-protan.png)
///

/// tab | Deuteranopia
![Deuteranopia](./images/colorchart-deutan.png)
///

/// tab | Tritanopia
![Tritanopia](./images/colorchart-tritan.png)
///

One misconception is that people with CVD have a color blindness for just red and green or something similar as that can
often be how it is described, and while the statement is true that certain people with CVD may have trouble with red and
green, they often can have trouble with other colors as well.

The LMS color space was created to mimic the response of the human eye. Each channel represents one of the 3 cones with
each cone responsible for seeing light waves of different frequencies: long (L), medium (M), and short (S). Protanopia
represents deficiencies with the L cone, deuteranopia with the M cone, and tritanopia with the S cone. Any color whose
properties only vary in the properties specific to a person's deficient cone(s) will have the potential to cause
confusion for that person.

Consider the example below. First we do a little setup so we can translate colors to the LMS space.

```py {.md-max-height play session="cvd"}
from coloraide import Color as Base
from coloraide.cat import WHITES
from coloraide.spaces import Space
from coloraide import algebra as alg
from coloraide.types import Vector
from coloraide.channels import Channel


class LMS(Space):
    """The LMS class."""

    BASE = "srgb-linear"
    NAME = "lms"
    SERIALIZE = ("--lms",)
    CHANNELS = (
        Channel("l", 0.0, 1.0),
        Channel("m", 0.0, 1.0),
        Channel("s", 0.0, 1.0)
    )
    CHANNEL_ALIASES = {
        "long": "l",
        "medium": "m",
        "short": "s"
    }
    WHITE = WHITES['2deg']['D65']

    LRGB_TO_LMS = [
        [0.178824041258, 0.4351609057000001, 0.04119349692],
        [0.034556423182, 0.27155382458, 0.038671308360000003],
        [0.000299565576, 0.0018430896, 0.01467086136]
    ]

    LMS_TO_LRGB = [
        [8.094435598032371, -13.050431460496926, 11.672058453917323],
        [-1.0248505586646686, 5.401931309674973, -11.361471490598712],
        [-0.03652974715933318, -0.412162807001268, 69.35132423820858]
    ]

    def to_base(self, coords: Vector) -> Vector:
        """To XYZ."""

        return alg.dot(self.LMS_TO_LRGB, coords, dims=alg.D2_D1)

    def from_base(self, coords: Vector) -> Vector:
        """From XYZ."""

        return alg.dot(self.LRGB_TO_LMS, coords, dims=alg.D2_D1)


class Color(Base):
    ...


Color.register(LMS())


def get_limit(c, channel, upper=False):

    if upper:
        low = c[channel]
        high = 1
    else:
        high = c[channel]
        low = 0

    temp = c.clone()

    while abs(high - low) >= 0.002:
        value = (high + low) * 0.5
        temp[channel] = value
        if temp.in_gamut('srgb', tolerance=0.01):
            if upper:
                low = value
            else:
                high = value
        else:
            if upper:
                high = value
            else:
                low = value

    return temp.clip('srgb')


def confusion_line(c, cone):
    """Generate colors on a line of confusion."""

    lms = c.convert('lms')
    high = get_limit(lms, cone, upper=True)
    low = get_limit(lms, cone)
    return Color.steps([low, high], steps=6, space='lms', out_space='srgb')
```

Then we generate 3 different color series, each specifically targeting a specific deficiency. This is done by generating
a series of colors that have all properties equal except that they have variance in a different cone response. The first
row varies only with the L cone response, the second only with the M cone response, and the third only with the S cone
response. We then apply the filters for protanopia, deuteranopia, and tritanopia. We can see that while many of the
colors are altered, the row that targets the deficient cone specific to the CVD all appears to be of the same color
making it difficult to distinguish between any of them.

/// tab | Normal
```py play session="cvd"
confusing_colors = confusion_line(Color('orange'), 'l')
Steps([c.clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('hotpink'), 'm')
Steps([c.clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('seagreen'), 's')
Steps([c.clip() for c in confusing_colors])
```
///

/// tab | Protanopia
```py play session="cvd"
confusing_colors = confusion_line(Color('orange'), 'l')
Steps([c.filter('protan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('hotpink'), 'm')
Steps([c.filter('protan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('seagreen'), 's')
Steps([c.filter('protan').clip() for c in confusing_colors])
```
///

/// tab | Deuteranopia
```py play session="cvd"
confusing_colors = confusion_line(Color('orange'), 'l')
Steps([c.filter('deutan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('hotpink'), 'm')
Steps([c.filter('deutan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('seagreen'), 's')
Steps([c.filter('deutan').clip() for c in confusing_colors])
```
///

/// tab | Tritanopia
```py play session="cvd"
confusing_colors = confusion_line(Color('orange'), 'l')
Steps([c.filter('tritan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('hotpink'), 'm')
Steps([c.filter('tritan').clip() for c in confusing_colors])

confusing_colors = confusion_line(Color('seagreen'), 's')
Steps([c.filter('tritan').clip() for c in confusing_colors])
```
///

By default, ColorAide uses the [Brettel 1997 method][brettel] to simulate tritanopia as it is the only option that has
decent accuracy for tritanopia. The [Viénot, Brettel, and Mollon 1999 approach][vienot] is used to simulate protanopia
and deuteranopia as it is not only faster than Brettel, but it handles extreme cases a little better.
[Machado 2009][machado] has its strengths as well which we will cover in
[Anomalous Trichromacy](#anomalous-trichromacy).

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('protan').clip() for c in colors])
Steps([c.filter('deutan').clip() for c in colors])
Steps([c.filter('tritan').clip() for c in colors])
```

If desired, any of the three available methods can be used.

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('tritan', method='brettel').clip() for c in colors])
Steps([c.filter('tritan', method='vienot').clip() for c in colors])
Steps([c.filter('tritan', method='machado').clip() for c in colors])
```

### Anomalous Trichromacy

While Dichromacy is probably the more severe case with only two functional cones, a more common CVD type is anomalous
trichromacy. In this case, a person will have three functioning cones, but not all of the cones function with full
sensitivity. Sometimes, the sensitivity can be so low, that their ability to perceive color may be close to someone with
dichromacy.

While dichromacy may be considered a severity 1, a given case of anomalous trichromacy could be anywhere between 0 and
1, where 0 would be no CVD.

Like dichromacy, the related deficiencies are named in a similar manner: protanomaly (reduced red sensitivity),
deuteranomaly (reduced green sensitivity), and tritanomaly (reduced blue sensitivity).

/// tab | Normal
![Normal](./images/colorchart.png)
///

/// tab | Protanomaly Severity 0.5
![Protanomaly 0.5](./images/colorchart-protan-machado-0.5.png)
///

/// tab | Protanomaly Severity 0.7
![Protanomaly 0.7](./images/colorchart-protan-machado-0.7.png)
///

/// tab | Protanomaly Severity 0.9
![Protanomaly 0.9](./images/colorchart-protan-machado-0.9.png)
///

To represent anomalous trichromacy, ColorAide leans on the [Machado 2009 approach][machado] which has a more nuanced
approach to handling severity levels below 1. The research associated with this method did not really focus on
tritanopia though, and Brettel is still a better choice for tritanopia. Instead of relying on the Machado approach for
tritanomaly, we instead just use linear interpolation between the severity 1 results and the severity 0 (no CVD)
results.

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('protan', 0.3).clip() for c in colors])
Steps([c.filter('protan', 0.5).clip() for c in colors])
Steps([c.filter('protan', 0.9).clip() for c in colors])
```

The Brettel and Viénot approach can be used for severities below 1 as well, but, like Brettel with tritanopia, they
will employ simple linear interpolation between a severity 1 case and the actual color. It is probably debatable as to
whether this approach is sufficient or not.

## Color Vision Deficiency Correction

> [!new] New in 8.18

While simulation shows what colors may look like to someone with a CVD, correction, often called daltonization, alters
colors with the aim of making those that would normally be confused easier to tell apart. Many devices and applications
offer some form of this.

ColorAide provides a correction filter for each deficiency: `protan-correct`, `deutan-correct`, and `tritan-correct`.
Each one works in Linear sRGB and performs the following steps:

1.  Simulate the deficiency with the related [simulation filter](#color-vision-deficiency-simulation).
2.  Subtract the simulated color from the original color. This error is what is lost to the deficiency.
3.  Add the error back to the original color, but spread across the channels such that it is easier to see.

For protanopia and deuteranopia, the red error is moved to the green and blue channels. The matrix comes from the work
of Fidaner, Lin, and Ozguven, as described by [Anagnostopoulos et al. 2007][daltonize], and is commonly used by other
implementations.

$$
\begin{bmatrix} R' \\ G' \\ B' \end{bmatrix} =
\begin{bmatrix} R \\ G \\ B \end{bmatrix} +
\begin{bmatrix} 0 & 0 & 0 \\ 0.7 & 1 & 0 \\ 0.7 & 0 & 1 \end{bmatrix}
\begin{bmatrix} R_{error} \\ G_{error} \\ B_{error} \end{bmatrix}
$$

The matrix was designed for protanopia, but ColorAide uses it for deuteranopia as well. A missing M cone is not the
same as a missing green channel, and in Linear sRGB, most of the error for deuteranopia is also in the red channel. Some
[suggest][daltonize-ixora] moving the green error to the red and blue channels instead. This keeps colors closer to
their original hue, but when we compared the two using simulated deuteranopia, it did not separate confused colors as
well and pushed more colors out of gamut.

Some implementations also use this matrix for tritanopia, but tritanopia mostly affects blue, so moving the red error
does little to help. Instead, the same weights are applied to the blue error, which is moved to the red and green
channels, as is also [described by ixora.io][daltonize-ixora].

$$
\begin{bmatrix} R' \\ G' \\ B' \end{bmatrix} =
\begin{bmatrix} R \\ G \\ B \end{bmatrix} +
\begin{bmatrix} 1 & 0 & 0.7 \\ 0 & 1 & 0.7 \\ 0 & 0 & 0 \end{bmatrix}
\begin{bmatrix} R_{error} \\ G_{error} \\ B_{error} \end{bmatrix}
$$

The weights of 0.7 were picked by hand and are not derived from how we perceive color, so there is no single correct
value. This is why the `strength` of the correction can be adjusted.

Below, each pair of colors is confused by someone with the given deficiency. We show the original colors, the original
colors as seen with the deficiency, the corrected colors, and finally the corrected colors as seen with the deficiency.

/// tab | Protanopia
```py play
colors = [Color(c) for c in ['rgb(235 181 209)', 'rgb(104 198 211)', 'rgb(242 177 128)', 'rgb(100 195 131)']]
corrected = [c.filter('protan-correct').clip() for c in colors]
Steps(colors)
Steps([c.filter('protan').clip() for c in colors])
Steps(corrected)
Steps([c.filter('protan').clip() for c in corrected])
```
///

/// tab | Deuteranopia
```py play
colors = [Color(c) for c in ['rgb(202 162 121)', 'rgb(248 129 124)', 'rgb(173 218 181)', 'rgb(248 184 184)']]
corrected = [c.filter('deutan-correct').clip() for c in colors]
Steps(colors)
Steps([c.filter('deutan').clip() for c in colors])
Steps(corrected)
Steps([c.filter('deutan').clip() for c in corrected])
```
///

/// tab | Tritanopia
```py play
colors = [Color(c) for c in ['rgb(240 118 44)', 'rgb(255 74 216)', 'rgb(118 141 123)', 'rgb(130 133 163)']]
corrected = [c.filter('tritan-correct').clip() for c in colors]
Steps(colors)
Steps([c.filter('tritan').clip() for c in colors])
Steps(corrected)
Steps([c.filter('tritan').clip() for c in corrected])
```
///

As with simulation, the amount is the severity of the deficiency, and `method` can be used to control which simulation
approach is used. A lower severity loses less of the color, and will be corrected less. Additionally, `strength` scales
how much of the correction is applied. It is `#!py 1` by default, and `#!py 0` applies no correction.

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('protan-correct', strength=0.5).clip() for c in colors])
Steps([c.filter('protan-correct').clip() for c in colors])
Steps([c.filter('protan-correct', 0.5).clip() for c in colors])
```

> [!warning] Correction Has Limits
> Correction does not restore normal color vision. Someone with dichromacy still only sees two dimensions of color, so
> separating some colors will cause others to look more alike. As an example, brown and gray become very similar with
> `protan-correct`. Corrected colors will also look noticeably different to those without a CVD.
>
> Additionally, corrected colors will often be outside the sRGB gamut and will need to be clipped or gamut mapped.

## Usage Details

To use filters, a filter name must be given, followed by an optional amount. If an amount is omitted, a suitable default
will be used. The exact range a given filter accepts varies depending on the filter. If a value exceeds the filter
range, the value will be clamped.

Filters            | Name             | Default
------------------ | ---------------- | ---------
Brightness         | `brightness`     | `#!py3 1`
Saturation         | `saturate`       | `#!py3 1`
Contrast           | `contrast`       | `#!py3 1`
Opacity            | `opacity`        | `#!py3 1`
Invert             | `invert`         | `#!py3 1`
Hue\ rotation      | `hue-rotate`     | `#!py3 0`
Sepia              | `sepia`          | `#!py3 1`
Grayscale          | `grayscale`      | `#!py3 1`
Protan             | `protan`         | `#!py3 1`
Deutan             | `deutan`         | `#!py3 1`
Tritan             | `tritan`         | `#!py3 1`
Protan\ correction | `protan-correct` | `#!py3 1`
Deutan\ correction | `deutan-correct` | `#!py3 1`
Tritan\ correction | `tritan-correct` | `#!py3 1`

All of the filters that are supported allow filtering in the Linear sRGB color space and will do so by default.
Additionally, the W3C filter effects also support filtering in the sRGB color space. The CVD filters are specifically
designed to be applied in the Linear sRGB space, and cannot be used in any other color space.

```py play
inputs = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
colors = Color.steps(inputs, steps=10, space='srgb')
Steps(colors)
Steps([c.filter('sepia', 1, space='srgb-linear').clip() for c in colors])
Steps([c.filter('sepia', 1, space='srgb').clip() for c in colors])
```

> [!tip] Processing Lots of Colors
> One logical application for filters is to apply them directly to images. If you are performing these operations on
> millions of pixels, you may notice that ColorAide, with all of its convenience, may not always be the fastest. There
> is a cost due to the overhead of convenience and a cost due to the pure Python approach as well. With that said,
> there are tricks that can dramatically make things much faster in most cases!
>
> `functools.lru_cache` is your friend in such cases. We actually process all the images on this page with ColorAide
> to demonstrate the filters. The key to making it a quick and painless process was to cache repetitive operations.
> When processing images, it is highly likely that you will be performing the same operations on thousands of
> identical pixels. Caching the work you've already done can speed this process up exponentially.
>
> There are certainly some images that could be constructed in such a way to elicit a worst case scenario where the
> cache would not be able to compensate as well, but for most images, caching dramatically reduces processing time.
>
> We can crawl the pixels in a file, and using a simple function like below, we will only process a pixel once (at
> least until our cache fills and we start having to overwrite existing colors).
>
> ```py
> @lru_cache(maxsize=1024 * 1024)
> def apply_filter(name, amount, space, method, p, fit):
>     """Apply filter."""
>
>     has_alpha = len(p) > 3
>     color = Color('srgb', [x / 255 for x in p[:3]], p[3] / 255 if has_alpha else 1)
>     if method is not None:
>         # This is a CVD filter that allows specifying the method
>         color.filter(name, amount, space=space, in_place=True, method=method)
>     else:
>         # General filter.
>         color.filter(name, amount, space=space, in_place=True)
>     # Fit the color back into the color gamut and return the results
>     return tuple([int(x * 255) for x in color.fit(method=fit)[:3 if has_alpha else -1]])
> ```
>
> When processing a 4608x2456 image (15,925,248 pixels) during our testing, it turned a ~7 minute process into a ~25
> second process^\*^. Using gamut mapping opposed to simple clipping only increases the time to about ~56 seconds. The
> much smaller images shown on this page process much, much faster.
>
> The full script can be viewed [here](https://github.com/facelessuser/coloraide/blob/master/tools/filter_img.py).
>
> \* _Tests were performed using the [Pillow][pillow] library. Results may vary depending on the size of the image,
> pixel configuration, number of unique pixels, etc. Cache size can be tweaked to optimize the results._

--8<-- "images.md"
