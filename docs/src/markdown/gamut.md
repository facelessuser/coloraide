---
icon: lucide/scaling
---
# Gamut Mapping

Many color spaces are designed to represent a specific range of colors. This is often done to target specific display
types or mediums. The monitor this is being displayed on can likely display millions of colors, but there are still 
colors it is not capable of displaying. So color spaces are often designed to represent such mediums to make it easy for
authors and artists to know exactly where those color boundaries are. This range of colors that a color space is limited
to and designed for is called a color gamut.

There are some color spaces that are theoretically unbounded, and even some color spaces that are bounded but can
actually still give meaningful data if extended, but often, when it comes time to display a color, paint a product, or
print a book, the actual colors are limited to what that device or process can handle.

The sRGB and Display P3 color spaces are both RGB color spaces, but they actually can represent a different amount of
colors. Display P3 has a wider gamut and allows for greener greens and redder reds, etc. In the image below, we show
four different RGB color spaces, each with different gamut sizes. Display P3 contains all the colors in sRGB
and extends it even further. Rec. 2020, another RGB color space, is even wider. ProPhoto is so wide that it contains
colors that the human eye can't even see.

![Gamut Comparison](images/diagrams/gamut-compare.png#only-dark)
![Gamut Comparison](images/diagrams/gamut-compare-light.png#only-light)

In order to visually represent a color from a wider gamut color space, such as Display P3, in a more narrow color space,
such as sRGB, a suitable color within the more narrow color space must be selected and be shown in its place. This
selecting of a suitable replacement is called gamut mapping.

> [!tip] HDR Colors
> Gamut mapping alone will usually turn colors that are much brighter than SDR white into white. If colors need to be fit
> to a less bright target, consider [tone mapping](./tonemap.md) them first.

ColorAide defines a couple methods to help identify when a color is outside the gamut bounds of a color space and to
help find a suitable, alternative color that is within the gamut.

## Checking Gamut

When dealing with colors, it can be important to know whether a color is within its own gamut. Let's say we are working
with colors in Display P3, but we want to output to an sRGB display. Let's say the color of interest is
`#!color color(display-p3 1 0 0)`. If we plot the color on a slice of OkLCh, as shown below, we can see that it is on the edge of Display P3, the outline,
but it is outside the sRGB gamut, the filled area. We'd like to detect these cases and
make an adjustment to ensure we don't get unexpected behavior.


![Out of Gamut](images/diagrams/out-of-gamut.png#only-dark)
![Out of Gamut](images/diagrams/out-of-gamut-light.png#only-light)


The `in_gamut` function allows for comparing the current color's specified values against the target color space's
gamut.

Let's assume we have a color `#!color rgb(30% 105% 0%)`. The color is out of gamut due to the green channel exceeding
the channel's limit of `#!py3 100%`. When we execute `in_gamut`, we can see that the color is not in its own gamut.

```py play
Color("rgb(30% 105% 0%)").in_gamut()
```

On the other hand, some color spaces do not have a limit. CIELab and Oklab are such color spaces and can be represented
in any gamut that you'd like.

![Out of Gamut](images/diagrams/oklab-gamuts-3d.png#only-dark)
![Out of Gamut](images/diagrams/oklab-gamuts-3d-light.png#only-light)

Sometimes limits will be placed on the color space's channels (as done above) for practicality, but theoretically, there
are no exact bounds.

When we check a CIELab color, we will find that it is always considered in gamut as it has no gamut itself.

```py play
Color("lab(200% -20 40 / 1)").in_gamut()
```

While checking CIELab's own gamut isn't very useful, we can test it against a different color space's gamut. By simply
passing in the name of a different color space, the current color will be converted to the provided space and then
will run `in_gamut` on the new color. You could do this manually, but using `in_gamut` in this manner can be very
convenient. In the example below, we can see that the CIELab color of `#!color lab(200% -20 40 / 1)` is outside the
narrow gamut of sRGB.

```py play
Color("lab(200% -20 40 / 1)").in_gamut('srgb')
```

### Tolerance

Generally, ColorAide does not round off values in order to guarantee the best possible values for round tripping, but
due to [limitations of floating-point arithmetic][floating-point] and precision of conversion algorithms, there can be
edge cases where colors don't round trip perfectly. By default, `in_gamut` allows for a tolerance of `#!py3 0.000075` to
account for such cases where a color is "close enough". If desired, this "tolerance" can be adjusted.

Let's consider the oRGB color model. When converting from sRGB to oRGB, both of which share the same gamut, we can see
that the conversion back is very, very close to being correct, but still technically out of gamut with one channel value
falling below zero, but only slightly. This is due to the perils of floating point arithmetic.


```py play
Color('red').convert('orgb')[:]
Color('red').convert('orgb').convert('srgb')[:]
```

When testing with a tolerance, the color is considered in gamut, but when testing with no tolerance (a tolerance of
zero), the color is considered out of gamut. Depending on what you are doing, this may not be an issue up until you are
ready to finalize the color as very close to in gamut is usually good enough, so sometimes it may be desirable to have
some tolerance, and other times not.

```py play
Color('red').convert('orgb').convert('srgb')[:]
Color('red').convert('orgb').convert('srgb').in_gamut()
Color('red').convert('orgb').convert('srgb').in_gamut(tolerance=0)
```

Let's consider some color models that handle out of gamut colors in a less subtle way. HSL, HSV, and HWB are color
models designed to represent an RGB color space in a cylindrical format, traditionally sRGB. Each of these spaces
isolate different attributes of a color: saturation, whiteness, lightness, etc. Because these models are just
representing the color space in a different way, they share the same gamut as the reference RGB color space. So it
stands to reason that simply using the sRGB gamut check for them should be sufficient, and if we are using strict
tolerance, this would be true.

```py play
Color('rgb(255 255 255)').in_gamut('srgb', tolerance=0)
Color('hsl(0 0% 100%)').in_gamut('srgb', tolerance=0)
Color('color(--hsv 0 0% 100%)').in_gamut('srgb', tolerance=0)
Color('rgb(255.05 255 255)').in_gamut('srgb', tolerance=0)
Color('hsl(0 0% 100.05%)').in_gamut('srgb', tolerance=0)
Color('color(--hsv 0 0% 100.05%)').in_gamut('srgb', tolerance=0)
```

But when we are using a tolerance, and we check one of these models **only** using the sRGB gamut, there are some cases
where these cylindrical colors can exhibit coordinates wildly outside of the model's range but still very close to the
sRGB gamut. This isn't an error or a bug, but simply how the color model behaves with out of gamut colors. These values
can still convert right back to the original color, but this might not always be the case with all color models.

In this example, we have an sRGB color that is extremely close to being in gamut, but when we convert it to HSL,
we can see wildly large saturation. But since it round trips back to sRGB just fine, it can exhibit extreme saturation,
but can still be considered in the sRGB gamut.

```py play
hsl = Color('color(srgb 0.999999 1.000002 0.999999)').convert('hsl')
hsl
hsl.in_gamut('srgb')
```

This happens because these cylindrical color models do not represent out of gamut colors in a very sane way. When
lightness exceeds the SDR range of 0 - 1 (or `0 - 100%` as people generally associate HSL), they can return extremely
high saturation. So even a slightly out of gamut sRGB color _could_ translate to a value way outside the cylindrical
color model's boundaries.

For this reason, gamut checks in the HSL, HSV, and HWB models apply tolerance checks on the color's coordinates in the
sRGB color space **and** the respective cylindrical model ensuring we have coordinates that are close to the color's
actual gamut and reasonably close to the cylindrical model's constraints as well. But if we specifically request `srgb`,
we will see that only `srgb` is referenced.

```py play
hsl = Color('color(srgb 0.999999 1.000002 0.999999)').convert('hsl')
hsl
hsl.in_gamut()
hsl.in_gamut('hsl')
hsl.in_gamut('srgb')
```

In short, ColorAide will figure out what best to test unless you explicitly tell it to use something else. If the
Cartesian check is the only desired check, and the strange cylindrical values that are returned are not a problem,
`srgb` can always be specified. `#!py3 tolerance=0` can also be used to constrain the check to values exactly in the
gamut.

HSL has a very tight conversion to and from sRGB, so when an sRGB color is precisely in gamut, it will remain in gamut
throughout the conversion to and from HSL, both forwards and backwards. On the other hand, there may be color models
that have a looser conversion algorithm. There may even be cases where it may be beneficial to increase the threshold.

## Gamut Mapping Colors

Gamut mapping is the process of taking a color that is out of gamut and adjusting it in such a way that it fits within
the gamut. Essentially, gamut mapping takes a color that is out of gamut and maps it to some place on the target gamut
that makes sense.

![Gamut Mapping](images/diagrams/gamut-map-3d.png#only-dark)
![Gamut Mapping](images/diagrams/gamut-map-3d-light.png#only-light)

There are various ways to map or compress values of an out of bound color to an in bound color, each with their own pros
and cons. ColorAide offers a couple of methods related to gamut mapping: `#!py3 clip()` and `#!py3 fit()`.
`#!py3 clip()` is a dedicated function that performs the speedy, yet naive, approach of simply truncating a color
channel's value to fit within the specified gamut, and `#!py3 fit()` is a method that allows using more advanced gamut
mapping approaches that, while often not as performant and simple as naive clipping, generally yield much better
results in certain contexts.

While clipping won't always yield the most perceptually correct results, it can be a useful way to get a color back into
gamut. There may be better approaches, but clipping is still very important and can be used to trim channel noise after
certain mathematical operations or even used in other gamut mapping algorithms if used carefully. For this reason, clip
has its own dedicated method for quick access: `#!py3 clip()`.

```py play
Color('rgb(270 30 120)').clip()
```

The `#!py3 fit()` method is the generic gamut mapping method that exposes access to all the different gamut mapping
methods available. By default, `#!py3 fit()` uses a more advanced method of gamut mapping that tries to preserve hue and
lightness, hue being the attribute the human eye is most sensitive to. If desired, a user can also specify any currently
registered gamut mapping algorithm via the `method` parameter.

```py play
Color('rgb(270 30 120)').fit()
Color('rgb(270 30 120)').fit(method='clip')
```

Gamut mapping can also be used to indirectly fit colors in another gamut. For instance, fitting a Display P3 color into
an sRGB gamut.

```py play
c1 = Color('color(display-p3 1 1 0)')
c1.in_gamut('srgb')
c1.fit('srgb')
c1.in_gamut()
```

This can also be done with `#!py3 clip()`.

```py play
Color('color(display-p3 1 1 0)').clip('srgb')
```

> [!warning] Indirectly Gamut Mapping a Color Space
> When indirectly gamut mapping in another color space, results may vary depending on what color space you are in and
> what color space you are using to fit the color. The operation may not get the color precisely in gamut. This is
> because we must convert the color to the gamut mapping space, apply the gamut mapping, and then convert it back to
> the original color. The process will be subject to any errors that occur in the [round trip](./advanced.md#round-trip-accuracy)
> to and from the targeted space. This is mainly mentioned as fitting in one color space and round tripping back may
> not give exact results and, in some cases, exceed "in gamut" thresholds.

There are actually many different ways to gamut map a color. Some are computationally expensive, some are quite simple,
and many do really well in some cases and not so well in others. There is probably no perfect gamut mapping method, but
some are better than others.

To compare a few of them, the chart below maps every hue of `#!color oklch(90% 0.4 0)` into sRGB, and shows how much
the OkLCh channels of each color shift. `clip` and `scale` keep more chroma, but darken many colors, while `raytrace`
and `minde-chroma` give up chroma to better preserve lightness.

![Gamut mapping every hue](images/diagrams/gamut-map-channels.png#only-dark)
![Gamut mapping every hue](images/diagrams/gamut-map-channels-light.png#only-light)

### Clip

> [!success] The `clip` gamut mapping is registered in `Color` by default and cannot be unregistered

Clipping is a simple and naive approach to gamut mapping. If the color space is bounded by a gamut, clip will compare
each channel's value against the bounds for that channel and set the value to the limit it exceeds. It is an approach
that favors preserving high saturation.

Clip can be performed via `fit` by using the method name `clip` or by using the `clip()` method.

```py play
c = Color('srgb', [2, 1, 1.5])
c.fit(method='clip')
c = Color('srgb', [2, 1, 1.5])
c.clip()
```

Due to the way clipping works, the lightness of the color is not well preserved. Saturation is favored over lightness
in most cases.

```py play
Steps(
    [
        c.clip('srgb')
        for c in Color.steps(['oklch(95% 0.4 0)', 'oklch(95% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
Steps(
    [
        c.clip('srgb')
        for c in Color.steps(['oklch(50% 0.4 0)', 'oklch(50% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
Steps(
    [
        c.clip('srgb')
        for c in Color.steps(['oklch(0% 0.4 0)', 'oklch(0% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
```

Clipping is unique among all the gamut mapping methods in that it has its own dedicated method `clip()` and its method
name `clip` is reserved. While not always the best approach for all gamut mapping needs, clip is very important and its
speed and simplicity are of great value.


### Scale

> [!success] The `scale` gamut mapping is registered in `Color` by default

> [!new] New in 8.4

The scale method is an approach where the out of gamut color channels are scaled within a linear RGB space such that the
channels keep a similar proportion to each other. This approach specifically ensures that the
[dominant wavelength](./wavelengths.md#estimate-dominant-wavelength-of-color) of the color is preserved which contributes
to the hue. It can be implemented in a way that prioritizes the colorfulness of the color or the luminance.

#### Colorfulness Preserving Scale

The default behavior of the `scale` method in ColorAide behaves somewhat like clipping as it prioritizes preserving
high saturation, but unlike clipping it also preserves the dominant wavelength of the color relative to its white point
(assuming it is applied within a linear RGB space). In the below image, we can see a green color on the spectral locus
which has a wavelength of 550 nm being gamut mapped towards the white point in the xyY color space, preserving the
wavelength.

![Scale GMA 550 nm](./images/diagrams/scale-550nm.png#only-dark)
![Scale GMA 550 nm](./images/diagrams/scale-550nm-light.png#only-light)

```py play
c = Color('xyy', [0.3016037993957513, 0.6923077623715744, 0.9949500999999999])
c.wavelength()[0]
c.fit('srgb', method='scale').wavelength()[0]
c
```

> [!tip]
> ColorAide will automatically use a linear RGB space if one is associated with the target gamut, but if one cannot be
> determined, a non-linear space will be used which cannot preserve the dominant wavelength.

Normally, all color channels are lifted to remove negative values, then the channels are scaled to be within gamut, but
if desired, these negative values can be clipped at the end instead. In some cases, this can produce colors that are
somewhat more vibrant at the cost of some shift in dominant wavelength. This is kind of a bridge between clipping and
scaling.

```py play
Steps(
    [
        c.fit('srgb', method='scale', clip_negative=True)
        for c in Color.steps(
            [Color.from_wavelength('srgb', r, scale=False) for r in range(380, 751, 1)],
            steps=500
        )
    ]
)
Steps(
    [
        c.fit('srgb', method='scale')
        for c in Color.steps(
            [Color.from_wavelength('srgb', r, scale=False) for r in range(380, 751, 1)],
            steps=500
        )
    ]
)
```

As previously mentioned, the scale method is performed in an RGB space (preferably a linear one). If a polar
representation of an RGB space is specified that does not have an associated RGB gamut, it will be transformed to a
cube and have scaling applied. Other RGB-like spaces will also pass through this approach. It should be noted though
that reliability of the results, in either of these cases, may vary depending on the color space and the range in which
the method is applied. Generally, if possible, using the closest RGB gamut is advised as this approach is not guaranteed
to work well in non-RGB spaces.

```py play
Steps(
	[
		c.fit('hpluv', method='scale')
		for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')
	]
)
```

#### Luminance Preserving Scale

[Scaling](#scale) prioritizes colorfulness just like clipping. It generally scales the color such that it represents
the max saturated version of that color above the cusp of the linear RGB space, and then restores the luminance in the
xyY color space if the original luminance was below the cusp as, due to the geometry of the xyY space,
any color below the cusp has no change in the saturation.

The benefit of this approach is if you want to preserve the colorfulness at high luminance, the colors will retain
a similar intensity with the same dominant wavelength.

If there is a strong requirement to preserve the luminance instead, the `preserve_luminance` option can be set to
`#!py True`. This will preserve luminance over saturation/colorfulness while preserving the same
[dominant wavelength](./wavelengths.md#estimate-dominant-wavelength-of-color).

> [!note]
> Luminance is not perceptually uniform.

/// tab | Colorfulness Preserving
![Scaled Preserve Saturation](./images/diagrams/scale-gma-saturation.png#only-dark)
![Scaled Preserve Saturation](./images/diagrams/scale-gma-saturation-light.png#only-light)
///

/// tab | Luminance Preserving
![Scaled Preserve Luminance](./images/diagrams/scale-gma-luminance.png#only-dark)
![Scaled Preserve Luminance](./images/diagrams/scale-gma-luminance-light.png#only-light)
///

```py play
original = Color('rec2020', [1, 0.8, 0.8])
scaled = original.clone().fit('srgb', method='scale')
scaled_lum = original.clone().fit('srgb', method='scale', preserve_luminance=True)
original.luminance(), scaled.luminance(), scaled_lum.luminance()
original.wavelength()[0], scaled.wavelength()[0], scaled_lum.wavelength()[0]
original, scaled, scaled_lum
```

Mapping every hue shows the tradeoff. Preserving luminance keeps lightness much closer to the original, but costs more
chroma and, for many hues, shifts the OkLCh hue further.

![Preserving colorfulness vs luminance](images/diagrams/scale-luminance-channels.png#only-dark)
![Preserving colorfulness vs luminance](images/diagrams/scale-luminance-channels-light.png#only-light)

To make it easy to select this option, we've also provided the `scale-luminance` method which is the `scale` method
with `preserve_luminance` enabled by default.

```py play
Steps(
	[
		c.fit('srgb', method='scale')
		for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')
	]
)
Steps(
	[
		c.fit('srgb', method='scale-luminance')
		for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')
	]
)
```

### Ray Tracing Chroma Reduction

> [!new] 8.0 the `raytrace` is now the default approach
> Ray trace is the default gamut mapping algorithm unless otherwise changed, and can be performed by simply calling
> `fit()` or by calling `fit(method='raytrace')` or using it in functions that offer a `fit` parameter:
> `to_string(fit='raytrace')`.

> [!success] The `raytrace` gamut mapping is registered in `Color` by default.

ColorAide has developed a chroma reduction technique that employs ray tracing. Its aim is to provide a reasonably fast
reduction of chroma for gamut mapping using constant hue and lightness. This approach specifically targets RGB gamuts,
or spaces that can be represented with RGB gamuts. Additionally, if ColorAide can detect a linear version of the
targeted RGB gamut, that version will be used automatically for best results. Currently, ColorAide can gamut map all
officially supported color spaces as they either have an RGB gamut or can be coerced into one.

The ray trace approach works by taking a given color and converting it to a perceptual Lab-ish or LCh-ish color space
(the default being OkLCh) and then calculates the achromatic version of the color which will be our anchor point. If
the achromatic color exceeds the maximum or minimum lightness of the gamut, the respective maximum or minimum achromatic
color is returned. Assuming our anchor point is within bounds, a ray is cast from the inside of the cube, from the
anchor point to the current color. The intersection along this path with the RGB gamut surface is then found.

> [!note] Ray Trace Algorithm
> The ray trace algorithm is based on the [slab method](https://en.wikipedia.org/wiki/Slab_method). The intersection
> that is selected is the first one encountered when following the ray from the origin point in the direction of the
> specified end point.

The intersection of the line and the gamut surface represents an approximation of the most saturated color for that
lightness and hue, but because the RGB space is not perceptual, the initial approximation is likely to be off because
decreasing chroma and holding lightness and hue constant in a perceptual space will create a curved path through the
RGB space. In order to converge on a point as close as possible to the actual, most saturated color with the given hue
and lightness, we must refine our result with a few additional iterations.

In order to converge on the actual chroma reduced color we seek, we can take the first intersection we find and correct
the color in the perceptual color space by projecting the point back onto the chroma reduction path, correcting the
color's hue and lightness. The corrected color becomes our new current color and should be a much closer color on the
reduced chroma line. We can repeat this process a few more times, each time finding a better, closer color on the path.
After about three _additional_ iterations (a combined total of four for the entire process), we will be close enough
where we can stop. Finally, we can then clip off floating point math errors. With this, we will now have a more accurate
approximation of the color we seek.

![Ray Trace Gamut Mapping Example](images/diagrams/raytrace-gma.png#only-dark)
![Ray Trace Gamut Mapping Example](images/diagrams/raytrace-gma-light.png#only-light)

One final improvement is that during the correction step, where we adjust the surface point back onto the chroma
reduction path, if we find a point below the gamut surface, we can adjust our anchor to be this new point, closer to the
gamut surface, which in some spaces will help to converge closer to our ideal color than it would without the
adjustment.

![Ray Trace Gamut Mapping Example](images/diagrams/raytrace-gma-improve.png#only-dark)
![Ray Trace Gamut Mapping Example](images/diagrams/raytrace-gma-improve-light.png#only-light)

The ray trace approach also allows specifying the number of rays to cast if you want to converge even closer. Decreasing
rays will be faster, but regions with dramatic chroma reduction curves may be less accurate than areas with more gentle
curves. 4 rays is the default, and the recommended minimum.

```py play
Steps([c.fit('srgb', method='raytrace') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', method='raytrace', rays=8) for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', method='raytrace', rays=2) for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```

The results are comparable to MINDE using a low JND, but it resolves much faster and within more predictable, consistent
time.

```py play
Color('oklch(90% 0.8 270)').fit('srgb', method='raytrace', pspace='lch-d65')
Color('oklch(90% 0.8 270)').fit('srgb', method='minde-chroma', pspace='lch-d65', jnd=0)
```

Generally, the ray trace approach is faster than MINDE Chroma, but it also requires an RGB gamut as a target. A non-RGB
gamut may not work if it does not have an RGB gamut it can redirect to. Additionally, ray trace is a geometric approach
that relies on a reasonable relationship between the RGB cube and how the chroma reduction curve bends through that RGB
space. Some perceptual space and RGB space dynamics may not play nice together and in some cases could have less
desirable results. In general though, results should be pretty good.

As noted earlier, this method specifically targets RGB gamuts. This is because the ray tracing is performed on a simple
RGB cube which is easy to calculate. ColorAide maps almost all colors to an RGB gamut, if they have one. And those
gamuts are often associated with a linear RGB counterpart (which is preferred when gamut mapping), but there are a few
color spaces/models that do not map to an obvious RGB gamut. If possible, these will be coerced into a cube; results
will vary depending on the space.

> [!note]
> If a space does not have an associated RGB gamut, or the gamut cannot be reasonably coerced into a compatible
> RGB-like cube, gamut mapping will fall back to simple bisection.

A space like HPLuv, which does not have an RGB gamut defined in ColorAide, can actually be converted into a cube with
decent gamut mapping behavior.

```py play
Steps([c.fit('hpluv', method='raytrace') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```

Spaces like Okhsl and Okhsv, which are only approximations of the sRGB gamut, do not have a perfect sRGB gamut. Coercing
these to cubes only works well for Okhsv, and only up to the capabilities of the color spaces to transform colors that
are very wide. It should be noted though that the MINDE approach doesn't do much better. In these cases, manually
specifying sRGB is usually the best approach.

/// tab | Ray Trace
```py play
Steps([c.fit('okhsl', method='raytrace') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('okhsv', method='raytrace') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', method='raytrace') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```
///

/// tab | MINDE
```py play
Steps([c.fit('okhsl', method='minde-chroma') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('okhsv', method='minde-chroma') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', method='minde-chroma') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```
///

#### Tracing Rays

> [!new] New in 8.20

To inspect how a color was mapped, a list can be provided via the `trace` option. An entry is added to the list for each
color that is mapped. If a color is already in gamut, nothing is added as there is nothing to map.

```py play
trace = []
Color('display-p3', [0, 1, 0]).fit('srgb', method='raytrace', trace=trace)
for start, end, hit in trace[0]['rays']:
    print(hit)
```

Entry       | Description
----------- | -----------
`space`     | The RGB space in which rays are cast, which is linear if possible.
`pspace`    | The perceptual space in which chroma is reduced.
`coerced`   | Whether `space` is not an RGB space and is treated as one. If so, coordinates are those of its RGB form.
`lightness` | The lightness, in `pspace`, that the chroma reduction is directed towards.
`rays`      | A list of all rays: where each starts, what it is directed towards, and what it hits. If a ray hits nothing, the last is empty.
`solved`    | The coordinates that were solved for if rays could not converge, otherwise `None`.

### MINDE Chroma Reduction

> [!success] The `minde-chroma` gamut mapping is registered in `Color` by default.

Chroma reduction is an approach that reduces the chroma in a polar color space until the color is within the gamut of a
targeted color space. Pure chroma reduction has the advantage of preserving as much lightness and hue as possible, and
when performed within a perceptual space, it can preserve perceptual hue and lightness, but it comes at the cost of
colorfulness/chroma. Pure chroma reduction may not always be desirable when gamut mapping images as some colorfulness
will be lost.

MINDE is an approach that tries to find the in gamut color with the shortest distance to the out of gamut color. This
can be better at finding an in gamut color with closer colorfulness than a pure chroma reduction approach, but often
comes at the cost of larger hue shifts and variances in lightness.

Combining both chroma reduction and something similar to MINDE can allow you to reduce the chroma of a color, but along
the way, if there is a color near the chroma reduction path below the "just noticeable difference" (JND) in color
distance, it can be returned early.

The way this works is as follows. A given out of gamut color will have its chroma reduced via bisection to bring the
color into gamut. In addition, local clipping will be applied at each step and the distance between that clipped color
and the chroma reduced color will be compared. If the distance between the clipped and chroma reduced color is close
enough to the JND, the clipped color will be returned.

Visually, MINDE chroma reduction will allow a color that has decent constant lightness and will allow some hue shift
as long as it is under what is noticeable by the eye. This doesn't mean no hue shift, and in certain regions, such as
very dark colors or very light colors, hue shift can be greater because it is more difficult to notice in such lightness
ranges.

Preserving lightness in this way is useful when creating tones or mixing and interpolating colors. A constant lightness
can also be useful when trying to control contrast.

MINDE chroma reduction is computationally slower than clipping or the alternative [ray tracing](#ray-tracing-chroma-reduction)
approach. Chroma reduction by bisecting can have varying performance as it is unknown how many iterations will be
required to reduce the color into the gamut. Additionally, by combining the reduction with MINDE, the algorithm takes
additional performance hits as it must now perform costly color distancing checks.

What the MINDE chroma reduction method lacks in speed, it makes up for in robustness. It isn't finicky about the type of
gamut it works on, and the algorithm is generally fairly simple. If you want to gamut map in a perceptual space
that ray trace has a hard time with, it is likely MINDE can handle it, though most of the time ray trace can handle
things just as well.

Lastly, MINDE chroma reduction allows for the controlling of the JND. This is useful if you want to adjust how close to
the gamut boundary you are before clipping. A larger JND may provide even more colorful colors while a lower JND will
provide more accurate colors (relative to the perceptual space). If desired, setting the JND to 0 can improve
performance by bypassing the MINDE logic altogether, but keep in mind that some perceptual spaces can have a geometry
that can cause overly under-saturated colors just due to how the colors are distributed in the color space.

Consider the color `#!color color(display-p3 1 1 0)`. If we were to gamut map it in CIELCh with a very low JND, we can
see that the odd shape of CIELCh in the yellow region can cause us to get a very desaturated color. By using the default
JND of 2 for CIELCh, the MINDE logic will catch a more saturated yellow before it reduces chroma all the way to the
gamut surface. Such geometric quirks aren't present in all color spaces, so in a space like OkLCh, it will have a less
noticeable difference.

/// tab | JND 0
![JND 0](images/diagrams/jnd-0.png#only-dark)
![JND 0](images/diagrams/jnd-0-light.png#only-light)
///

/// tab | JND 2
![JND 2](images/diagrams/jnd-2.png#only-dark)
![JND 2](images/diagrams/jnd-2-light.png#only-light)
///

While MINDE chroma reduction is pretty robust, there can still be some gamuts it has a hard time with. Okhsl and Okhsv
are two cylindrical color spaces based on the perceptual Oklab color space that are meant to target the sRGB gamut, but
are only a loose approximation which can actually slightly clip the sRGB gamut while simultaneously containing a few
colors that exceed the sRGB gamut. You may find that Okhsl will not provide the intended results. When gamut mapping
such spaces, you may want to use the closest RGB gamut.

```py play
Steps([c.fit('okhsl', method='oklch-chroma') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', method='oklch-chroma') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```

#### LCh Chroma

> [!success] The `lch-chroma` gamut mapping is registered in `Color` by default

LCh Chroma applies MINDE Chroma Reduction within the CIELCh color space.

> [!note]
> As most colors in ColorAide use a D65 white point by default, LCh D65 is used as the gamut mapping color space.

CIELCh is not necessarily the best perceptual color space available, but it is a generally well understood color space
that has been available a long time. It does suffer from a purple shift when dealing with blue colors, but can generally
handle colors in very wide gamuts reasonably due to its fairly consistent shape well past the spectral locus.

CSS originally proposed MINDE Chroma Reduction with CIELCh, but later changed to OkLCh. It is possible that the
entire choice in algorithms could change as well in the future. CIELCh is still offered due
to its consistency even with colors far outside the gamut, but if you are working within reasonable gamuts, the
[OkLCh variant](#oklch-chroma) may be a better choice.

```py play
c = Color('srgb', [2, -1, 0])
c.fit(method='lch-chroma')
```

Additionally, the JND target can be controlled for tighter or looser gamut mapping via the `jnd` option. The default is
`2`.

```py play
c = Color('srgb', [2, -1, 0])
c.fit(method='lch-chroma', jnd=0.2)
```

#### OkLCh Chroma

> [!success] The `oklch-chroma` gamut mapping is registered in `Color` by default

The [CSS Color Level 4 specification](https://drafts.csswg.org/css-color/#binsearch) currently recommends using the
perceptually uniform OkLCh color space with the MINDE Chroma Reduction approach.

OkLCh does a much better job holding hues constant. When combined with gamut mapping, it generally does a better job
than CIELCh, but it does have limitations. When colors get near the edge of the visible spectrum, the shape of the
color space distorts, and gamut mapping will not be as good. But if you are working within reasonable gamuts, it may
be an excellent option.

```py play
c = Color('srgb', [2, -1, 0])
c.fit(method='oklch-chroma')
```

Additionally, the JND target can be controlled for tighter or looser gamut mapping via the `jnd` option. The default is
`0.02`.

```py play
c = Color('srgb', [2, -1, 0])
c.fit(method='oklch-chroma', jnd=0.002)
```

#### HCT Chroma

> [!failure] The `hct-chroma` gamut mapping is **not** registered in `Color` by default


> [!warning]
> This approach was specifically added to help produce tonal palettes, but with the recent addition of the [ray trace
> approach to chroma reduction in any perceptual space](#gamut-mapping-in-any-perceptual-space), it is recommended that
> users apply that approach as it performs a tight chroma reduction much quicker, and it doesn't require a special ∆E
> method.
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
>
> If more accuracy in HCT's atypical achromatic region is desired, the MINDE approach is available.

Much like the other LCh chroma reduction algorithms, HCT Chroma performs gamut mapping exactly like
[LCh Chroma](#lch-chroma) with the exception that it uses the HCT color space as the working LCh color space.

Google's Material Design uses a new color space called [HCT](./colors/hct.md). It uses the hue and chroma from
[CAM16](./colors/cam16.md) space and the tone/lightness from the [CIELab](./colors/lab_d65.md) space. HCT takes
advantage of the good hue preservation of CAM16 and has the better lightness predictability of CIELab. Using these
characteristics, the color space is adept at generating tonal palettes with predictable lightness. This makes it easier
to construct UIs with decent contrast. But to do this well, you must work in HCT and gamut map in HCT. For this reason,
the HCT Chroma gamut mapping method was added.

HCT Chroma is computationally the most expensive gamut mapping method that is offered. Since the color space used is
based on the already computationally expensive CAM16 color space, and is made more expensive by blending that color
space with CIELab, it is not the most performant approach, but when used in conjunction with the HCT color space, it
can allow creating good tonal palettes:

```py play
c = Color('hct', [325, 24, 50])
tones = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]
Steps([c.clone().set('tone', tone).convert('srgb').to_string(hex=True, fit={'method': 'hct-chroma', 'jnd': 0.0}) for tone in tones])
```

As shown above, the JND target can be controlled for tighter or looser gamut mapping via the `jnd` option. The default
is `2`, but to get tonal palette results comparable to Google Material, we are using `0.0`.

The HCT Chroma plugin is not registered by default, but can be added by subclassing `Color`. You must register the
[∆E~hct~](./distance.md#delta-e-hct) distancing algorithm and the HCT color space as well.

```py
from coloraide import Color as Base
from coloraide.gamut.fit_hct_chroma import HCTChroma
from coloraide.distance.delta_e_hct import DEHCT
from coloraide.spaces.hct import HCT

class Color(Base): ...

Color.register([HCT(), DEHCT(), HCTChroma()])
```

### OkLCh Cubic Chroma Reduction

> [!new] New in 8.9

> [!example] Experimental

> [!failure] The `oklch-cubic` gamut mapping is **not** registered in `Color` by default

OkLCh Cubic is an approach created by @LeaVerou, of the CSS Working Group, that uses a cubic solver. It is similar to
some other approaches used to reduce chroma in OkLCh, such as one approach the creator of OkLCh posted
[about](https://bottosson.github.io/posts/gamutclipping/#intersection-with-srgb-gamut) that also uses a cubic solver.

While the author of OkLCh used a Halley's method solver, which is an iterative approach, Lea opted for a non-iterative
approach relying on Cardano's method. Additionally, the solving was split such that the hue related data could be
cached for faster repeat solving on a specific hue.

Caching can obviously store a lot of data in memory, so by default, we provide a modified non-caching Cardano's solver
which is optimized for speed without caching. Caching can be enabled via the `cache` option and will increase speed at
the cost of storing a cached look-up-table in memory.

What is nice about this approach is that it is by far the fastest chroma reduction approach that ColorAide offers
when using OkLCh as the working perceptual space. This is true with and without `cache` enabled.

> [!note]
> While OkLCh Cubic is the fastest OkLCh chroma reduction method, it can only be used with OkLCh. If a more generic
> approach that can be paired with other perceptual spaces is needed, see [Ray Trace](#ray-tracing-chroma-reduction).

Its speed comes from the fact that it is not an iterative approach. The [MINDE](#minde-chroma-reduction) approach has
an unknown number of iterations and the [Ray Trace](#ray-tracing-chroma-reduction) approach uses a constant 4
iterations, but OkLCh Cubic is completed in a single pass. Additionally, it is not a general approach, but it relies
heavily on specifics related to the Oklab color spaces.

Additionally, not only is it faster, but it does preserve lightness and hue generally better in most linear RGB spaces
when compared to Ray Trace. Since the MINDE approach can improve its lightness and hue deviation by lowering the JND
(at the cost of speed), it can at least be stated it does better with preservation compared to MINDE with a default JND
of `0.02` with OkLCh. The improvements are likely not perceptible to the human eye, but worth calling attention to.

> [!note] Limitations
> It should be noted that OkLCh Cubic can only be used with spaces that have a gamut that can be associated with a
> linear RGB gamut. If a space is not associated with a linear RGB space, it will fall back to simple bisection.

```py play
Steps([c.fit('srgb', method='oklch-cubic') for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```

ColorAide does implement a bounded cache for the hue data that can give an increase in performance when gamut mapping
a series of colors with the same hue. The cache can be enabled and used by setting `cache` to `#!py True`.

> [!note]
> The cache is currently limited to 1024. As this approach is considered experimental, the exact size could change in
> the future.

```py play
Steps([c.fit('srgb', method='oklch-cubic', cache=True) for c in Color.steps(['oklch(90% 0.0 270)', 'oklch(90% 0.4 270)'], steps=100, space='oklch')])
```

The cache can be cleared at any time by setting `clear_cache` to `#!py True`. This can be done whether you are using
the cache or not.

```py play
Steps([c.fit('srgb', method='oklch-cubic', clear_cache=True) for c in Color.steps(['oklch(90% 0.0 270)', 'oklch(90% 0.4 270)'], steps=100, space='oklch')])
```

### Gamut Mapping in Any Perceptual Space

ColorAide provides a couple gamut mapping approaches and a few using different perceptual spaces to perform the
operation, but the `minde-chroma` and the `raytrace` gamut mapping allow for using any perceptual space to perform the
gamut mapping operation. Any perceptual space in the LCh-ish or Lab-ish form can be specified via the `pspace`
parameter.

```py play
Color('oklch(50% 0.4 270)').fit('srgb', method='raytrace', pspace='cam16-jmh')
Color('oklch(50% 0.4 270)').fit('srgb', method='raytrace', pspace='luv')
```

For the MINDE chroma approach, you would need to specify and configure an appropriate ∆E distancing approach and
determine an appropriate JND limit for said distancing approach. Ideally, a ∆E algorithm specific to the perceptual
space is preferred to help prevent costly conversions to other color spaces. Performance of the algorithm in different
perceptual spaces is dependent on the ∆E algorithm used, the JND selected, and how uniformly perceptual the color space
is.

As an example, the `minde-chroma` method uses OkLCh and uses the ∆E~ok~ distancing algorithm with a JND of 0.02. The LCh
variant uses CIELCh D65 and uses ∆E~2000~ with a JND of 2. We can manually perform both of these by setting the
perceptual space with `pspace`, the ∆E configuration via `de_options`, and the JND with `jnd`.

``` py play
gma_lch = {'method': 'minde-chroma', 'pspace': 'lch-d65', 'de_options': {'method': '2000'}, 'jnd': 2}
gma_oklch = {'method': 'minde-chroma', 'pspace': 'oklch', 'de_options': {'method': 'ok'}, 'jnd': 0.02}

Steps([c.fit('srgb', **gma_lch) for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
Steps([c.fit('srgb', **gma_oklch) for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')])
```

It should be noted that gamut mapping will be limited by the capabilities of the perceptual space being used. Some color
spaces can swing to varying degrees outside the visible spectrum and some perceptual models can tolerate this more than
others. While the characteristics of the color space can affect gamut mapping results, this does not mean the gamut
mapping approach does not work, only that some color models may work best under more constraints.

Consider the example below. We take a very saturated yellow in Display P3 (`#!color color(display-p3 1 1 0)`) and then
we interpolate its lightness to 0, masking off chroma so that we are only interpolating lightness. We do this
interpolation in CIELCh, whose chroma can swing very far outside the visible spectrum when interpolating hues at more
extreme lightness. Finally, we gamut map in various LCh models. What we can observe is some models will struggle to map
some of these colors as the hue preservation can break down at extreme limits. In the cases below, this specifically
happens due to negative XYZ values that are produced due to high chroma in lower lightness. Some models can tolerate
this more than others.

```py play
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('lch(0% none none)')
Steps([c.fit('srgb', method='raytrace', pspace='oklch') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch')])
Steps([c.fit('srgb', method='raytrace', pspace='lch99o') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch')])
Steps([c.fit('srgb', method='raytrace', pspace='hct') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch')])
Steps([c.fit('srgb', method='raytrace', pspace='jzczhz') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch')])
Steps([c.fit('srgb', method='raytrace', pspace='lchuv') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch')])
```

Almost any perceptual model, if pushed far enough, can start to break down. Converting to and from these spaces _before_
reducing chroma can introduce such disparities. Every color space has limitations, some spaces just have more agreeable
ones.

If you are working within reasonable gamuts, most will work fine. And if you want to do something like above, holding
chroma really high for all lightness values, you will often find that it works best when you do it directly in the color
space that is doing the gamut mapping as you will have to "fit" the color before converting to another color
space.


```py play
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('oklch(0% none none)')
Steps([c.fit('srgb', method='raytrace', pspace='oklch') for c in Color.steps([yellow, lightness_mask], steps=20, space='oklch')])
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('color(--lch99o 0% none none)')
Steps([c.fit('srgb', method='raytrace', pspace='lch99o') for c in Color.steps([yellow, lightness_mask], steps=20, space='lch99o')])
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('color(--hct none none 0%)')
Steps([c.fit('srgb', method='raytrace', pspace='hct') for c in Color.steps([yellow, lightness_mask], steps=20, space='hct')])
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('jzczhz(0% none none)')
Steps([c.fit('srgb', method='raytrace', pspace='jzczhz') for c in Color.steps([yellow, lightness_mask], steps=20, space='jzczhz')])
yellow = Color('color(display-p3 1 1 0)')
lightness_mask = Color('color(--lchuv 0% none none)')
Steps([c.fit('srgb', method='raytrace', pspace='lchuv') for c in Color.steps([yellow, lightness_mask], steps=20, space='lchuv')])
```

Lastly, if we have a particular color space that we'd like to have as the default, we can derive a variant for our particular
color space using our preferred method of gamut mapping. Generally it is recommended to use the base plugins
`minde-chroma` or `raytrace` as the base.

/// tab | Ray Trace

```py play
from coloraide.gamut.fit_raytrace import RayTrace
from coloraide.spaces.hct import HCT
from coloraide import Color as Base

class HCTRayTrace(RayTrace):
    """Apply gamut mapping using ray tracing."""

    NAME = 'hct-raytrace'
    PSPACE = "hct"

class Color(Base): ...

Color.register([HCT(), HCTRayTrace()])

c = Color('hct', [325, 24, 50])
tones = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]
Steps([c.clone().set('tone', tone).convert('srgb').to_string(hex=True, fit='hct-raytrace') for tone in tones])
```

If we want to make ray tracing in HCT the default algorithm for all gamut mapping, we can simply set `FIT` to our
method.

```py
class Color(Base):
    FIT = 'hct-raytrace'

Color.register(HCTRayTrace(), overwrite=True)
```

///

/// tab | MINDE Chroma
```py play
from coloraide import Color as Base
from coloraide.spaces.hct import HCT
from coloraide.distance.delta_e_hct import DEHCT
from coloraide.gamut.fit_minde_chroma import MINDEChroma

class HCTChroma(MINDEChroma):
    """HCT chroma gamut mapping class."""

    NAME = "hct-chroma"
    JND = 2.0
    DE_OPTIONS = {"method": "hct"}
    PSPACE = "hct"

class Color(Base): ...

Color.register([HCT(), DEHCT(), HCTChroma()])

c = Color('hct', [325, 24, 50])
tones = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]
Steps([c.clone().set('tone', tone).convert('srgb').to_string(hex=True, fit='hct-chroma') for tone in tones])
```

If we want to make MINDE chroma reduction in HCT the default algorithm for all gamut mapping, we can simply set `FIT` to
our method.

```py
class Color(Base):
    FIT = 'hct-chroma'

Color.register(HCTChroma(), overwrite=True)
```
///

### Adaptive Lightness

> [!example] Experimental

Both MINDE chroma reduction and ray trace chroma reduction support adaptive lightness. This is an option to allow for
a non-constant lightness chroma reduction. Adaptive lightness allows us to essentially choose a dynamic anchor point
different than our constant lightness anchor. Choosing a different anchor point can allow us to preserve more
chroma/colorfulness by sacrificing some lightness.

Essentially, a lightness focal point is selected by which the chroma reduction will be biased towards by some factor
**ɑ**. This is done by taking this focal lightness and using it as a reference by which a new, non-constant lightness
anchor point is calculated relative to this focal point. The anchor point is biased more or less towards this focal
lightness depending on how large or small the **ɑ** value is respectively.

The focal point is hue dependent. For a given hue, it is the lightness at which the target gamut has the most chroma,
this lightness and chroma point being called the cusp. By biasing chroma reduction towards the lightness of the cusp, it
better accounts for the geometry of the perceptual color space and helps retain more chroma.

Below shows examples of chroma reduction in the sRGB gamut with an **ɑ** value of 0, 0.5, and 5 respectively.

/// tab | Constant Lightness (ɑ = 0)
![Adaptive Lightness ɑ = 0](images/diagrams/adaptive-0.png#only-dark)
![Adaptive Lightness ɑ = 0](images/diagrams/adaptive-0-light.png#only-light)
///

/// tab | Adaptive Lightness (ɑ = 0.5)
![Adaptive Lightness ɑ = 0.5](images/diagrams/adaptive-05.png#only-dark)
![Adaptive Lightness ɑ = 0.5](images/diagrams/adaptive-05-light.png#only-light)
///

/// tab | Adaptive Lightness (ɑ = 5)
![Adaptive Lightness ɑ = 5](images/diagrams/adaptive-5.png#only-dark)
![Adaptive Lightness ɑ = 5](images/diagrams/adaptive-5-light.png#only-light)
///

As every hue has a different cusp, the focal point changes with hue. Below, the cusp is much lighter than in the previous
examples, and the chroma reduction adjusts accordingly.

![Adaptive Lightness ɑ = 0.5 with a different hue](images/diagrams/adaptive-hue-dependent-05.png#only-dark)
![Adaptive Lightness ɑ = 0.5 with a different hue](images/diagrams/adaptive-hue-dependent-05-light.png#only-light)

/// note
The algorithm we use to determine anchor points relative to the cusp is described in the following
[article][hue-dependent] by the author of Oklab. It is not specific to Oklab and is a general function that can be
applied to any similar color space.

[hue-dependent]: https://bottosson.github.io/posts/gamutclipping/#adaptive-%2C-hue-dependent
///

To enable adaptive lightness, simply set the `adaptive` option in any MINDE chroma or ray trace gamut mapping method. A
factor of 0 is equivalent to constant lightness and will disable adaptive lightness. Any other positive value will
create a bias towards the lightness of the cusp. The biasing of the chroma reduction towards the cusp will increase as
the provided factor increases. A practical range might be more in the ballpark of 0 - 0.5, maybe even lower, but higher
values can be used if desired.

/// tab | Ray Trace
```py play
Steps(
    [
        c.fit('srgb', method='raytrace', pspace='oklch', adaptive=0.0)
        for c in Color.steps(['oklch(80% 0.4 0)', 'oklch(80% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
Steps(
    [
        c.fit('srgb', method='raytrace', pspace='oklch', adaptive=0.5)
        for c in Color.steps(['oklch(80% 0.4 0)', 'oklch(80% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
```
///

/// tab | MINDE Chroma
```py play
Steps(
    [
        c.fit('srgb', method='minde-chroma', pspace='oklch', adaptive=0.0, jnd=0)
        for c in Color.steps(['oklch(80% 0.4 0)', 'oklch(80% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
Steps(
    [
        c.fit('srgb', method='minde-chroma', pspace='oklch', adaptive=0.5, jnd=0)
        for c in Color.steps(['oklch(80% 0.4 0)', 'oklch(80% 0.4 360)'], space='oklch', steps=100, hue='longer')
    ]
)
```
///

> [!note]
> Finding the cusp requires additional work the first time a perceptual space is used with a given gamut. After that, the
> cost is small for most combinations, but some are noticeably slower as the cusp is more difficult to find, ICtCp with a
> Rec. 2100 PQ gamut being one such case.
>
> If there is no usable cusp, `adaptive` is ignored and constant lightness is used. This occurs when the target is not an
> RGB gamut, and cannot be treated as one, or with some hues when a perceptual space does not handle the target gamut
> well. Additionally, irregular perceptual spaces, such as Helmlab Metric, may not provide a meaningful cusp.

> [!note]
> Generally, adaptive lightness can be used within any perceptual space against any target gamut using the ray trace
> or MINDE chroma reduction approach. With that said, it should be noted that some spaces will not perform as well at
> high **ɑ** values due to their geometry regardless of whether the ray trace or MINDE chroma reduction approach is
> used.
>
> Some spaces, Luv/LCH~uv~ being the most notable, have regions where the chroma reduction path curves so sharply that
> the ray trace approach cannot converge when using adaptive lightness. When this is detected, the intersection of the
> path and the gamut surface will be solved for directly. This is slower, but only affects the colors that require it.
>
> Below demonstrates the dark blue region of Luv/LCH~uv~, which is one such region.
>
> /// tab | Ray Trace
> ```py play
> Steps(
>     [
>         c.fit('srgb', method='raytrace', pspace='lchuv', adaptive=0.0)
>         for c in Color.steps(['color(--lchuv 10% 100 270)', 'color(--lchuv 90% 100 270)'], space='luv', steps=100)
>     ]
> )
> Steps(
>     [
>         c.fit('srgb', method='raytrace', pspace='lchuv', adaptive=0.5)
>         for c in Color.steps(['color(--lchuv 10% 100 270)', 'color(--lchuv 90% 100 270)'], space='luv', steps=100)
>     ]
> )
> ```
> ///
>
> /// tab | MINDE Chroma
> ```py play
> Steps(
>     [
>         c.fit('srgb', method='minde-chroma', pspace='lchuv', adaptive=0.0, jnd=0)
>         for c in Color.steps(['color(--lchuv 10% 100 270)', 'color(--lchuv 90% 100 270)'], space='luv', steps=100)
>     ]
> )
> Steps(
>     [
>         c.fit('srgb', method='minde-chroma', pspace='lchuv', adaptive=0.5, jnd=0)
>         for c in Color.steps(['color(--lchuv 10% 100 270)', 'color(--lchuv 90% 100 270)'], space='luv', steps=100)
>     ]
> )
> ```
> ///

## Special Gamuts

### Pointer's Gamut

> [!success] The `pointer-gamut` gamut is registered in `Color` by default

The Pointer's gamut is (an approximation of) the gamut of real surface colors as can be seen by the human eye, based on
the research by Michael R. Pointer (1980). What this means is that every color that can be reflected by the surface of
an object of any material should be inside the Pointer’s gamut. This does not include, however, those that do not
occur naturally, such as neon lights, etc.

![Pointer's Gamut](images/diagrams/pointers-gamut.png#only-dark)
![Pointer's Gamut](images/diagrams/pointers-gamut-light.png#only-light)

While in the above image, it may appear that most of sRGB is in the gamut, it is important to note that the image is
showing the maximum range of the gamut. The actual boundary will be different at different luminance levels.

![Pointer's Gamut lightness Levels](images/diagrams/pointer-gamut-lightness.png#only-dark)
![Pointer's Gamut lightness Levels](images/diagrams/pointer-gamut-lightness-light.png#only-light)

When viewed in 3D, we can see that a lot more of sRGB is sticking out.

![Pointer's Gamut in 3D](images/diagrams/srgb-pointer-3d.png#only-dark)
![Pointer's Gamut in 3D](images/diagrams/srgb-pointer-3d-light.png#only-light)

The original gamut's data is described in LCh using illuminant C. Using this color space, we can estimate the chroma
limit for any color based on its lightness and hue. We can then reduce the chroma, preserving the lightness and hue.
The image below shows the out of Pointer's gamut color `#!color blue` (indicated by the diamond) which is clamped to
the Pointer's gamut by reducing the chroma (indicated by the circle). While the chroma is reduced in LCh using
illuminant C, the results are shown in CIELCh D65.

![Pointer's Gamut Fitted](images/diagrams/pointer-gamut-fit.png#only-dark)
![Pointer's Gamut Fitted](images/diagrams/pointer-gamut-fit-light.png#only-light)

The gamuts previously discussed are bound by a color space's limits, but the Pointer's gamut applies to colors more
generally and was created from observed data via research. Because it doesn't quite fit with the color space gamut API,
ColorAide exposes it as a special gamut.

ColorAide provides an approximation of this gamut via a 3D LUT in the C illuminant and provides the special gamut name
`pointer-gamut` that can be used in `in_gamut()` or `fit()` to check if a color is within the Pointer gamut limits or
compress the color to fit within the Pointer gamut limits.

```py play
color = Color('red')
color
color.in_gamut('pointer-gamut')
color.fit('pointer-gamut')
color.in_gamut('pointer-gamut')
```

> [!note]
> When gamut mapping in the `pointer-gamut` gamut, the `method` parameter is ignored as its own handling will be
> applied.

### MacAdam Limits

> [!success] The `macadam-limits` gamut is registered in `Color` by default

> [!new] New in 8.1

The optimal color solid or Rösch-MacAdam color solid is a type of color solid that contains all the possible colors that
surfaces can have. This is a theoretical limit based on classical reflection, so fluorescence and such may fall outside
this solid.

The solid encompasses the full range of visible spectrum at the base, but, as luminance increases, it becomes smaller
and smaller.

![MacAdam limits at Luminance Levels](images/diagrams/macadam-limits-lightness.png#only-dark)
![MacAdam limits at Luminance Levels](images/diagrams/macadam-limits-lightness-light.png#only-light)

Looking at the shape in 3D, we can get a full visualization of its geometry. 

![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam.png#only-dark)
![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam-light.png#only-light)

Some color spaces can exceed these MacAdam limits as can be seen with Rec. 2020 colors at higher luminance. The below
image shows the Rösch-MacAdam color solid and Rec. 2020 gamut rendered within xyY.

![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam-rec2020.png#only-dark)
![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam-rec2020-light.png#only-light)

If we were to clip all the Rec. 2020 colors outside the color solid, we would have something similar to the image below.

![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam-rec2020-clipped.png#only-dark)
![Rösch-MacAdam Color Solid](images/diagrams/rosch-macadam-rec2020-clipped-light.png#only-light)

ColorAide provides an approximation of this gamut via a 3D LUT in the D65 illuminant, and provides the special gamut
name `macadam-limits` that can be used in `in_gamut()` or `fit()` to check if a color is within the MacAdam limits or
compress the color to fit within the MacAdam limits.

```py play
color = Color('rec2020', [0, 1, 0])
color
color.in_gamut('macadam-limits')
color.fit('macadam-limits')
color.in_gamut('macadam-limits')
```

> [!note]
> When gamut mapping in the `macadam-limits` gamut, the `method` parameter is ignored as its own handling will be
> applied.

### Visible Spectrum

> [!success] The `visible-spectrum` gamut is registered in `Color` by default

> [!new] New in 8.6

This provides checks and corrections of colors outside the spectral locus. The limits are defined by the 2D chromaticity
coordinates. This includes both reflective and emissive colors, but the luminance is not based off any hard data and is
just clamped between the ranges 0 - 1, regardless of the saturation of the color.


![Rec. 2020 Within the Visible Spectrum](images/diagrams/visible-spectrum-3d.png#only-dark)
![Rec. 2020 Within the Visible Spectrum](images/diagrams/visible-spectrum-3d-light.png#only-light)

We can check if a color is within the visible spectrum by using the special gamut name `visible-spectrum`.

```py play
Color('prophoto-rgb', [0, 1, 0]).in_gamut('visible-spectrum')
```

We can also use `fit()` to adjust colors to fit within the visible spectrum. The visible spectrum is a complex shape,
and the adjustments approximate the best point within the gamut, so colors should be _close_.

/// tab | ProPhoto
![ProPhoto RGB Outside the Visible Spectrum](images/diagrams/visible-spectrum-prophoto-oog.png#only-dark)
![ProPhoto RGB Outside the Visible Spectrum](images/diagrams/visible-spectrum-prophoto-oog-light.png#only-light)
///

/// tab | ProPhoto Adjusted
![ProPhoto RGB Inside the Visible Spectrum](images/diagrams/visible-spectrum-prophoto-ig.png#only-dark)
![ProPhoto RGB Inside the Visible Spectrum](images/diagrams/visible-spectrum-prophoto-ig-light.png#only-light)
///

```py play
Color('prophoto-rgb', [0, 1, 0]).fit('visible-spectrum').in_gamut('visible-spectrum')
```

It should be noted that many color spaces use rounded primaries. For instance, Rec. 2020 has primaries right on the
spectral locus, but they are rounded to 3 decimal places. When we use no threshold, these colors appear outside the
gamut. For this reason, using `visible-spectrum` with `in_gamut()` uses a default tolerance of `1e-3` specifically for
the xy coordinates, a larger tolerance than the normal default. In fact, we also use this same tolerance when trimming
the xy coordinates of colors when using `fit()`.

To change the xy tolerance, simply change `xy_tolerance` to your desired amount. Alternatively, you can set it
to `#!py None` and it will assume the general tolerance as set by `tolerance`. Since `fit()` doesn't have a default
tolerance, it effectively disables the xy tolerance.

```py play
Color('rec2020', [1, 0, 0]).in_gamut('visible-spectrum')
Color('rec2020', [1, 0, 0]).fit('visible-spectrum')
Color('rec2020', [1, 0, 0]).in_gamut('visible-spectrum', xy_tolerance=None)
Color('rec2020', [1, 0, 0]).fit('visible-spectrum', xy_tolerance=None)
```

Lastly, when dealing with an HDR color, you may not want the check to fail when luminance is high, and you may not want
the correction to touch the luminance. If this is the case, just set `ignore_luminance` to `#!py True`.

```py play
Color('rec2100-hlg', [1, 1, 1]).in_gamut('visible-spectrum')
Color('rec2100-hlg', [1, 1, 1]).fit('visible-spectrum')
Color('rec2100-hlg', [1, 1, 1]).in_gamut('visible-spectrum', ignore_luminance=True)
Color('rec2100-hlg', [1, 1, 1]).fit('visible-spectrum', ignore_luminance=True)
```
