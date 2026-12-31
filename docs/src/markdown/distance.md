---
icon: lucide/ruler
---
# Color Distance and Delta E

The difference or distance between two colors allows for a quantified analysis of how far apart two colors are from one
another. This metric is of particular interest in the field of color science, but it has practical applications in
color libraries working with colors.

Usually, color distance is applied to near perceptual uniform color spaces in order to obtain a metric regarding a
color's visual, perceptual distance from another color. This can be useful in gamut mapping or even determining that
colors are close enough or far enough away from each other.

## Color Distance

ColorAide provides a simple euclidean color distance function. By default, it evaluates the distance in the CIELab color
space, but it can be configured to evaluate in any color space, such as Oklab, etc. It may be less useful in some color
spaces compared to others. Cylindrical spaces with polar coordinates will be converted to rectangular coordinates if
specified. Some spaces might not be very perceptually uniform.

```py play
Color("red").distance("blue", space="srgb")
Color("red").distance("blue", space="lab")
```

## Delta E

The `delta_e` function gives access to various ∆E implementations, which are just different algorithms to calculate
distance. Some are simply Euclidean distance within a certain color space, some are far more complex.

If no `method` is specified, the default implementation is ∆E^\*^~ab~ (CIE76) which uses a simple Euclidean distancing
algorithm on the CIELab color space. It is fast, but not as accurate as later iterations of the algorithm as CIELab is
not actually as perceptually uniform as it was thought when CIELab was originally developed.

```py play
Color("red").delta_e("blue")
```

When `method` is set, the specified ∆E algorithm will be used instead. For instance, below we use ∆E^\*^~00~ which is a
more complex algorithm that accounts for CIELab's weakness in perceptual uniformity. It does come at the cost of
being a little slower.

```py play
Color("red").delta_e("blue", method="2000")
```

> [!warning] Distancing and Symmetry
> It should be noted that not all distancing algorithms are symmetrical. Some are order dependent.

Methods can disagree quite a bit. Below, each line marks all the colors that are the same distance from the color in its
center, on a slice of CIELab at a lightness of 60. With CIE76, these are circles of the same size everywhere. With
CIEDE2000, they are stretched, and their size depends on the color, as the eye does not notice every change equally.

/// tab | CIE76
![Equal differences with Delta E CIE76](images/diagrams/delta-e-76.png#only-dark)
![Equal differences with Delta E CIE76](images/diagrams/delta-e-76-light.png#only-light)
///

/// tab | CIEDE2000
![Equal differences with Delta E CIEDE2000](images/diagrams/delta-e-2000.png#only-dark)
![Equal differences with Delta E CIEDE2000](images/diagrams/delta-e-2000-light.png#only-light)
///

### Delta E CIE76

> [!success] The ∆E~ab~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
[∆E^\*^~ab~][de76]\ (CIE76)              | :octicons-check-16:   | `76`            | `space='lab-d65'`

This is one of the first approaches to color distancing and is actually just Euclidean distancing in the
[CIELab](./colors/lab_d65.md) color space.

> [!note]
> By default, Lab D65 is used for color distancing. In the print industry, it is common for Lab D50 to be used. If Lab
> D50 is desired, simply specify it as the `space` color space. `space` must be a CIE Lab color space.
>
> ```py play
> Color("red").delta_e("blue", method="76")
> Color("red").delta_e("blue", method="76", space='lab')
> ```

### Delta E CMC (1984)

> [!success] The ∆E~cmc~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
[∆E^\*^~cmc~][decmc]\ (CMC\ l:c\ (1984)) | :octicons-x-16:       | `cmc`           | `l=2, c=1, space='lab-d65'`

Delta E CMC is based on the [CIELCh](./colors/lch_d65.md) color space. The CMC calculation mathematically defines an
ellipsoid around the standard color with semi-axis corresponding to hue, chroma and lightness.

Parameter | Acceptability | Perceptibility
--------- | ------------- | --------------
`l`       | 2             | 1
`c`       | 1             | 1

> [!note]
> By default, Lab D65 is used for color distancing. In the print industry, it is common for Lab D50 to be used. If Lab
> D50 is desired, simply specify it as the `space` color space. `space` must be a CIE Lab color space.
>
> ```py play
> Color("red").delta_e("blue", method="cmc")
> Color("red").delta_e("blue", method="cmc", space='lab')
> ```

### Delta E CIE94

> [!success] The ∆E^\*^~94~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
[∆E^\*^~94~][de94]\ (CIE94)              | :octicons-x-16:       | `94`            | `kl=1, k1=0.045, k2=0.015, space='lab-d65'`

The [1976](#delta-e-cie76) definition was extended to address perceptual non-uniformities, while retaining the
[CIELab](./colors/lab_d65.md) color space, by the introduction of application-specific weights derived from an
automotive paint test's tolerance data.

Parameter | Graphic\ Arts | Textiles
--------- | ------------- | --------
`kl`      | 1             | 2
`k1`      | 0.045         | 0.048
`k2`      | 0.015         | 0.014

> [!note]
> By default, Lab D65 is used for color distancing. In the print industry, it is common for Lab D50 to be used. If Lab
> D50 is desired, simply specify it as the `space` color space. `space` must be a CIE Lab color space.
>
> ```py play
> Color("red").delta_e("blue", method="94")
> Color("red").delta_e("blue", method="94", space='lab')
> ```

### Delta E CIEDE2000

> [!success] The ∆E^\*^~00~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
[∆E^\*^~00~][de2000]\ (CIEDE2000)        | :octicons-check-16:   | `2000`          | `kl=1, kc=1, kh=1, space='lab-d65'`

Since the 1994 definition did not adequately resolve the perceptual uniformity issue, the CIE refined their definition,
adding five corrections:

- A hue rotation term (RT), to deal with the problematic blue region (hue angles in the neighborhood of 275°)
- Compensation for neutral colors (the primed values in the LCh differences)
- Compensation for lightness (SL)
- Compensation for chroma (SC)
- Compensation for hue (SH)

> [!note]
> By default, Lab D65 is used for color distancing. In the print industry, it is common for Lab D50 to be used. If Lab
> D50 is desired, simply specify it as the `space` color space. `space` must be a CIE Lab color space.
>
> ```py play
> Color("red").delta_e("blue", method="2000")
> Color("red").delta_e("blue", method="2000", space='lab')
> ```

### Delta E HyAB

> [!success] The ∆E~HyAB~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
[∆E~HyAB~][dehyab]\ (HyAB)               | :octicons-check-16:   | `hyab`          | `space="lab-d65"`

A combination of a Euclidean metric in hue and chroma with a city‐block metric to incorporate lightness differences. It
can be used on any Lab like color space, the default being CIELab D65.

### Delta E OK

> [!success] The ∆E~ok~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | ----------
∆E~ok~                                   | :octicons-check-16:   | `ok`            | `scalar=1`

A color distancing algorithm that performs Euclidean distancing in the [Oklab](./colors/oklab.md) color space. This is
used in the [OkLCh Chroma gamut mapping algorithm](./gamut.md#oklch-chroma). The `scalar` parameter allows you to scale
the result up if desired.

### Delta E ITP

> [!success] The ∆E~itp~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
[∆E~itp~][deitp]\ (ICtCp)                | :octicons-check-16:   | `itp`           | `scalar=720`

Various algorithms are designed for and perform decently in the SDR range, but ∆E~itp~ aims to provide good
distancing in the HDR range using the [ICtCp](./colors/ictcp.md) color space (must be registered in order to use ∆E~itp~).
It was determined that a `scalar` of 240 was more comparable to the average [∆E^\*^~00~](#delta-e-ciede2000) result from
the JND data set and 720 equates them to a JND.

### Delta E Z

> [!success] The ∆E~z~ distancing algorithm is registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
[∆E~z~][dez]\ (Jzazbz)                   | :octicons-check-16:   | `jz`            |

Performs Euclidean distancing in the [Jzazbz](./colors/jzazbz.md) color space, useful for the HDR range.

### Delta E 99o

> [!failure] The ∆E~99o~ distancing algorithm is **not** registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
[∆E~99o~][de99o]\ (DIN99o)               | :octicons-check-16:   | `99o`           |

∆E~99o~ performs Euclidean distancing in the [DIN99o](./colors/din99o.md) color space.

Both the DIN99o color space and the ∆E algorithm must be registered to use.

### Delta E Helmlab

> [!failure] The ∆E~helmlab~ distancing algorithm is **not** registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
[∆E~helmlab~][dehelmlab]\ (Helmlab)      | :octicons-check-16:   | `helmlab`       |

∆E~helmlab~ uses a special algorithm to compute distance in the [Helmlab](./colors/helmlab_metric.md) color space.

Both the Helmlab color space and the ∆E algorithm must be registered to use.

```py
from coloraide import Color as Base
from coloraide.distance.delta_e_helmlab import DEHelmlab
from coloraide.spaces.helmlab_metric import HelmlabMetric

class Color(Base): ...

Color.register([HelmlabMetric(), DEHelmlab()])
```

### Delta E Evenlab

> [!failure] The ∆E~evenlab~ distancing algorithm is **not** registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
[∆E~evenlab~][deevenlab]\ (Evenlab)      | :octicons-check-16:   | `evenlab`       |

∆E~evenlab~ uses a special algorithm to compute distance in the [Evenlab](./colors/evenlab.md) color space. Close colors
are compared with weighted lightness, chroma, and hue differences, while distant colors are compared with something closer
to Euclidean distance. The latter gradually takes over as the distance increases.

A distance of 1 is a barely visible step, but larger differences are compressed, so white compared to black is only about
25. Because of this, large values should not be compared with those of other methods.

Both the Evenlab color space and the ∆E algorithm must be registered to use.

```py
from coloraide import Color as Base
from coloraide.distance.delta_e_evenlab import DEEvenlab
from coloraide.spaces.evenlab import Evenlab

class Color(Base): ...

Color.register([Evenlab(), DEEvenlab()])
```

> [!tip] Evenlab Uniform
> If plain Euclidean distance is needed, [Evenlab Uniform](./colors/evenlab_uniform.md) is a variant of Evenlab made for
> that purpose and can be used with [`distance`](./api/index.md#distance). It does not use ∆E~evenlab~, and its results are
> scaled differently.

### Delta E CAM02

> [!failure] The ∆E~cam02~ distancing algorithm is **not** registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
∆E~cam02~                                | :octicons-check-16:   | `cam02`         | `space='cam02-ucs'`

The [CAM02 UCS](./colors/cam02_ucs.md) uniform color space is derived from [CAM02 JMh](./colors/cam02.md) and, like
CAM16 UCS, is meant to have color differences based more closely on Euclidean distance. This algorithm performs the same
distancing as [∆E~cam16~](#delta-e-cam16), but within the CAM02 UCS color space. If desired, `space` can be changed to
use the SCD or LCD model for "small" and "large" distancing respectively.

Parameter | Default     | Description
--------- | ----------- | -----------
`space`   | `cam02-ucs` | The CAM02 color space derived from the `CAM02UCS` space. `cam02-ucs`, `cam02-scd`, and `cam02-lcd` are provided in ColorAide (unregistered by default). Variants using different lighting environments can be created and registered and provided as the UCS space to operate in.

The CAM02 JMh color space, one or more of the CAM02 (UCS/SCD/LCD) color spaces, and the ∆E algorithm must be registered
to use this ∆E method.

```py
from coloraide import Color as Base
from coloraide.distance.delta_e_cam02 import DECAM02
from coloraide.spaces.cam02_ucs import CAM02UCS, CAM02SCD, CAM02LCD
from coloraide.spaces.cam02 import CAM02JMh

class Color(Base): ...

Color.register([CAM02JMh(), CAM02UCS(), CAM02SCD(), CAM02LCD(), DECAM02()])
```

### Delta E CAM16

> [!failure] The ∆E~cam16~ distancing algorithm is **not** registered in `Color` by default

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
∆E~cam16~                                | :octicons-check-16:   | `cam16`         | `space='cam16-ucs'`

The [CAM16 UCS](./colors/cam16_ucs.md) uniform color space applies an additional nonlinear transformation to lightness
and colorfulness so that a color difference metric ΔE can be based more closely on Euclidean distance. This algorithm
performs distancing using the CAM16 UCS color space. If desired, `space` can be changed to use the SCD or LCD model for
"small" and "large" distancing respectively.

Parameter | Default     | Description
--------- | ----------- | -----------
`space`   | `cam16-ucs` | The CAM16 color space derived from the `CAM16UCS` space. `cam16-ucs`, `cam16-scd`, and `cam16-lcd` are provided in ColorAide (unregistered by default). Variants using different lighting environments can be created and registered and provided as the UCS space to operate in.

The CAM16 JMh color space, one or more of the CAM16 (UCS/SCD/LCD) color spaces, and the ∆E algorithm must be registered
to use this ∆E method.

```py
from coloraide import Color as Base
from coloraide.distance.delta_e_cam16 import DECAM16
from coloraide.spaces.cam16_ucs import CAM16UCS, CAM16SCD, CAM16LCD
from coloraide.spaces.cam16 import CAM16JMh

class Color(Base): ...

Color.register([CAM16JMh(), CAM16UCS(), CAM16SCD(), CAM16LCD(), DECAM16()])
```

### Delta E HCT

> [!failure] The ∆E~hct~ distancing algorithm is **not** registered in `Color` by default

> [!warning]
> This approach was specifically added to help produce tonal palettes, but with the recent addition of the [ray trace
> approach to chroma reduction in any perceptual space](./gamut.md#gamut-mapping-in-any-perceptual-space),
> users can defer to the ray tracing approach which does not require a special ∆E method and it performs much faster.
>
> On occasion, the MINDE approach can be slightly more accurate very close to white due to the way ray trace handles
> HCT's atypical achromatic response, but differences should be imperceptible to the eye at such lightness levels making
> the improved performance of the ray trace approach much more desirable.
>
> ```py play
> c = Color('hct', [325, 24, 50])
> tones = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]
> Steps([c.clone().set('tone', tone).convert('srgb').to_string(hex=True, fit={'method': 'raytrace', 'pspace': 'hct'}) for tone in tones])
> ```

Delta\ E                                 | Symmetrical           | Name            | Parameters
---------------------------------------- | --------------------- | --------------- | --------------------
∆E~HCT~                                  | :octicons-check-16:   | `hct`           |

This takes the HCT color space C and H components (CAM16's M and h) and converts them to CAM16 UCS M and h, and applies
Euclidean distancing on them along with the T component (CIELab's L\*). This is necessary for the
[HCT Chroma gamut mapping approach](./gamut.md#hct-chroma).

```py
from coloraide import Color as Base
from coloraide.distance.delta_e_hct import DEHCT
from coloraide.spaces.hct import HCT

class Color(Base): ...

Color.register([HCT(), DEHCT()])
```

## Finding Closest Color

ColorAide implements a simple way to find the closest color, given a list of colors, to another color. The method is
called `closest` and takes a list of colors that are to be compared to the calling color object. The first color with
the smallest distance between the calling color object and itself will be considered the nearest/closest color.

Consider the following example. Here we provide a list of colors to compare against `#!color red`. After comparing all
the colors, the closest ends up being `#!color maroon`.

```py play
Color('red').closest(['pink', 'yellow', 'green', 'blue', 'purple', 'maroon'])
```

The default distancing method is used if one is not supplied, but others can be used:

```py play
Color('red').closest(['pink', 'yellow', 'green', 'blue', 'purple', 'maroon'], method='2000')
```

## Configuring Delta E Defaults

A number of distancing algorithms have configurable features that can be set on demand. If you'd like to have these
options set by default, you can create a custom class and register the plugins with the defaults of your choice.

In this example, we will configure ∆E^\*^~00~ to use CIE Lab D50 instead of D65 by default.

```py play
from coloraide import Color as Base
from coloraide.distance.delta_e_2000 import DE2000

class Color(Base):
    ...

Color.register(DE2000(space='lab'), overwrite=True)

Color('red').delta_e('blue', method='2000')
Color('red').delta_e('blue', method='2000', space='lab-d65')
```
