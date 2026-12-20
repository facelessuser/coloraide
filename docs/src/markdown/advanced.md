---
icon: lucide/brain
---
# Advanced Topics

Colors are complicated, and sometimes it may not be understood why colors or color transformations yield the results
that they do. Here we'd like to cover more advanced or specific topics that don't fit well in existing topics or are too
verbose to be included elsewhere.

## CSS Compatibility

CSS is a convenient color syntax that people are familiar with, so it makes a great text representation of colors.
ColorAide supports the input and output of CSS syntax, but that doesn't mean it is attempting to be a CSS color library.
CSS goals and ColorAide goals are at times different, and some of the decisions they make are at odds with how we feel
colors should be treated in general. While we may not have all of CSS's behaviors enabled by default, we do provide a
way to simulate _most_ CSS logic.

### What is Not Supported?

It should be noted that ColorAide does not provide compatibility for CSS parse-time clamping. CSS clamps RGB channels
when using `rgb()` syntax, it clamps lightness of Lab and LCh color spaces (Oklab and OkLCh included), and it clamps
hues, chroma, and saturation in many cylindrical color spaces. ColorAide does not do any of this.

- ColorAide only clamps channels if the conversion algorithm requires it or when performing gamut mapping/clipping.
- Hues are left as specified except when converted to another color space, gamut mapping/clipping, or when normalizing
  a color.

Currently, the only thing ColorAide clamps is the `alpha` channel as there is no practical use for transparency or
opaqueness beyond the range of [0, 1]. ColorAide clamps alpha on every set.

### What is Supported?

There are three features that allow ColorAide to mimic CSS behavior. All three features can be used on demand via
special parameters when using the appropriate, related functions, but if desired, they can be forced to be enabled for a
`Color` class. It should be noted that while all of these are defined in the CSS spec, some may not actually be
implemented at this time. The three features are as follows:

1.  Using chroma reduction in OkLCh is the recommended CSS approach. There are multiple algorithms that are suggested in
    the CSS spec, and ColorAide uses the `raytrace` approach that we developed. ColorAide also offers `minde-chroma`
    which uses the MINDE chroma reduction approach. While the `raytrace` approach is the default, either approach can be
    used, and if one approach is preferred over the other, the default approach can be changed by subclassing `Color`.

    It should be noted that browsers may not have implemented these yet and may still only clip colors, but that is
    likely to change as browsers adopt the spec. If you want to mimic browsers that clip, you can use `clip` directly or
    subclass `Color` and change the default to `clip`.

    There is a further change being discussed that could change the CSS recommendation to gamut map with one of the
    aforementioned algorithms to `rec2020`, and then clip to `rec2020`, `display-p3`, or `srgb`. It can be noted this
    assumes gamuts that fit inside `rec2020` but ColorAide has a number that do not. It is unlikely that ColorAide
    will implement an approach so highly tailored to only three gamuts, and it would be suggested to just apply
    `#!py color.fit('rec2020').clip('srgb')` which would do exactly what they are proposing. We will likely re-evaluate
    our stance if/when such a change finally makes it to the CSS spec.

2.  CSS defines a concept of auto powerless handling which will force hues to be interpolated as powerless under certain
    circumstances. This usually happens when a color space's chroma/saturation components are zero. While this
    behavior does make general sense, and ensures that a user is always treating achromatic colors as achromatic, it
    cripples the user's control of how a color is interpolated, but may be preferred depending on how you use colors.

    ColorAide, by default, respects what the user has explicitly specified. If a user has a component set as undefined,
    it is treated as undefined. If it is explicitly set to a numerical value, it is treated as defined. This makes
    interpolation very transparent. Only through natural conversions or explicit user intervention do hues become
    achromatic. If a user has explicitly defined a hue, they need to use `normalize()` to force ColorAide to update
    powerless hues.

    With all of this said, there are times when a user may want to force powerless hues, even when not explicitly
    defined. In these cases, ColorAide can enforce this behavior during interpolation via the `powerless` parameter.

3.  CSS also defines the idea of carrying forward undefined values during interpolation. Essentially, if a user
    specifies an undefined component, but interpolation is performed in a different color space, after conversion, if
    the two color spaces have compatible components, the undefined values will be carried forward to the like
    components. This means that an undefined hue in HSL would be carried forward to LCh. A red component in sRGB would
    be carried over to Display P3.

    The concept is interesting, but it can sometimes be a bit surprising in some cases. Currently, ColorAide does not
    enable this by default, but it can be done via the `carryforward` parameter when interpolating.

If a CSS compatible color object that has all these features enabled by default is required, one can be derived from the
base `Color` class. All three features can be forced as enabled by default as shown below.

```py
from coloraide import Color as Base

class Color(Base):
    POWERLESS = True
    CARRYFORWARD = True
```

To change the gamut mapping algorithm to either clipping, as some browsers still do, or to use the other suggested
gamut mapping algorithm, see below.

```py
from coloraide import Color as Base

class Color(Base):
    FIT = "clip"  # or "minde-chroma"
    POWERLESS = True
    CARRYFORWARD = True
```

## Round Trip Accuracy

In general, ColorAide is careful to provide good round trip conversions where practical. What this means is that we
try to maintain a high level of accuracy so that when a color is converted to a different color space and back that it
will be very close, if not exactly, the same.

In general, we are able to keep decent round tripping by not clipping values during conversion and maintaining as high a
level of precision as we can, but there are some cases where the high level of round trip accuracy cannot be maintained,
or even at all. There are even reasons where we willfully choose to sacrifice some accuracy for convenience in order to
uphold intuitive expectations for the user.

If you are a color scientist or you work in certain industries, there are definite reasons to uphold accuracy at all
costs, but sometimes, you just want the colors to do what you expect them to do. ColorAide tries to live in the
space between. We try to provide accurate color round tripping except when it comes at the cost of practicality.

### Limitations of The Color Space

One situation that can affect round tripping is when one color model cannot properly handle a color due to its gamut
being beyond the conversion algorithm's capabilities.

Consider a wide gamut, HDR color space like Jzazbz. Jzazbz is an unbounded color space with plenty of headroom for HDR.
Now, let's compare it to HSLuv, an SDR color space derived from the Luv color space and confined to the sRGB gamut. It
is essentially a more perceptually uniform version of HSL, but the algorithm specifically requires lightness to be
clamped to the SDR range. If we convert an HDR color from Jzazbz to HSLuv, round trip will be broken as the color space
simply does not support the HDR range.

```py play
jz = Color('jzazbz(0.25 0 0)')
jz
hsluv = jz.convert('hsluv')
hsluv
hsluv.convert('jzazbz')
```
If a color space algorithm does not support a specific color, the conversion may be clamped or come back with an
unexpected value.

### Floating Point Math

Floating point math can also be responsible for some differences in round tripping. [Floating point issues][floating-point]
are not specific to this library or even the language of Python, but to all computers in general. For example, computers
cannot store infinite repeating decimals to properly represent all floating point numbers.

What this means is that no matter how much floating point precision you maintain, some error is introduced when doing
floating point operations. Certain rounding conventions are used in order to average out the errors to stay as close as
possible to the intended, real value, but it does not prevent floating point errors. This is simply the nature of
computers and floating point math.

```py play
color = Color('white')
color[:]
color.convert('prophoto-rgb').convert('srgb')[:]
```

### Special Handling: Cylindrical Spaces

Sometimes, round trip accuracy can be compromised further for practical reasons. A common case where we make compromises
is with cylindrical color models.

ColorAide aims to make colors easy to use, but the one case that can frustrate users is interpolating with an achromatic
color using a cylindrical color space.

Achromatic colors do not have a hue, but all conversions end up yielding something for hue, even if it has no practical
meaning. This can cause odd color shifts when interpolating with an achromatic color. In order to get logical results
when doing interpolation, we detect when a color is achromatic (or very close to achromatic) and set the hues to
undefined. This helps us to identify achromatic cases and helps us to prevent weird color shifts when interpolating
between achromatic colors. Only if a user manually defines a hue do we respect it.

```py play
Color.interpolate(['lch(75 100 180)', 'lch(75 0 0)'], space='lch')
Color.interpolate(['lch(75 100 180)', 'lch(75 0 none)'], space='lch')
```

Because of [floating point issues](#floating-point-math), conversions to cylindrical color spaces do not always satisfy
the requirements to be recognized as achromatic colors.

As an example, HSL colors are achromatic when the sRGB color they are derived from has all color channels equal to each
other. Let's say we convert the color `#!color darkgray` to the XYZ D65 color space and then back again. We can see that
what was once a color with all color channels equal to each other is now a color that has color channels very nearly
equal to each other.

```py play
c1 = Color('darkgray')
c1[:-1]
c2 = c1.convert('xyz-d65').convert('srgb')
c2[:-1]
```

These two colors are intended to be the same, but one satisfies the requirement to have the HSL hue set to `NaN`, and
the other does not. This is a case where accuracy vs practicality comes into play. We all know the color is essentially
still `#!color darkgray`, and that is what the user intends. To allow this to work seamlessly, we apply a little
leniency to the achromatic rules and state that if the color is very, very close to being achromatic, we will consider
it achromatic, and we sacrifice a little accuracy to gain practicality. Or maybe it is better to say that we compensate
for the natural inaccuracies that exist.

```py play
Color('darkgray').convert('hsl')[:-1]
Color('darkgray').convert('xyz-d65').convert('hsl')[:-1]
```

This problem can exist in various scenarios in pretty much all cylindrical color spaces. Some have tighter algorithms
and may give really good results with sRGB, but then when converting from some other color space we'll see maybe not as
tight a translation to and from.

## Which White Point is the Correct White Point?

Color spaces are often relative to specific white points. One may use D50, another D65, or even D60. This is normal, but
if you were to search around to find out how a specific white point is defined, in some cases, you may find conflicting
definitions.

Let's take D65 as an example. ColorAide currently uses the definition of D65 that CSS has adopted. This D65
interpretation uses xy chromaticity points rounded to 4 decimals.

```py play
from coloraide.cat import WHITES
from coloraide import util

WHITES['2deg']['D65']
util.xy_to_xyz(WHITES['2deg']['D65'])
```

Some may use the same points rounded to 5 decimals.

```py play
from coloraide import util

util.xy_to_xyz((0.31272, 0.32903))
```

Some may use a variant that is calculated differently and may round the result to some number of decimals.

```py play
[0.95047, 1.00000, 1.08883]
```

The point is that when color algorithms are developed, an assumption of what the definition of specific white points has
to be made, and the people who write these algorithms can often make very different assumptions. Some papers on new
color spaces may even make general claims of using a D65 white point without ever specifying precisely what was used.

If you were to do a search for how to convert XYZ D65 values to sRGB, you might find slightly different transform
matrices, each assuming a different D65 white point. Further, the final matrix may be rounded to 16 bits or 32 bits.
Without knowing the specific white points used in a given algorithm, it is easy to piece together color logic that uses
a different definition of a given white point at different stages of manipulation. This can often introduce noise.

ColorAide, like all libraries, must make assumptions regarding all the white points it uses. We noted previously that,
when talking about D65, ColorAide uses a white point generated from xy chromaticity points that are rounded to 4
decimals. This isn't a statement about what is more accurate, but simply noting that it is a fairly common convention,
and we've adopted it.

In order to reduce noise introduced in conversion to various color spaces, ColorAide chromatically adapts one white
point to another whenever it changes, even if we are switching from one definition of a D65 white point to another
definition of the same D65 white point. This also implies that a color space may claim it has a D65 white point, but
that white point may be different from another color space that claims a D65 white point. It is also possible that
ColorAide may opt to adapt the algorithm to accommodate our definition of D65 to allow a consistent white point between
spaces and avoid extra chromatic adaptations. Whatever is decided, a color space assuming an input directly from XYZ
will state what the white point assumption is, and if the incoming XYZ differs from that assumption, chromatic
adaptation will occur. This helps to ensure cleaner conversions between spaces.

There are times when we may have only the name of a white point, but no specifics to determine what the precise values
of the white point used were. An algorithm may also have low precision values (16 bit vs the 64 bit values that are
often used in ColorAide) making it difficult to infer what the original white used was. In these cases, we often must
make an assumption and accept any noise that is introduced.
