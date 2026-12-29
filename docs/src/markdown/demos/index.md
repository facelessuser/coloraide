# ColorAide Demos

## Online Color Picker

![Color Picker](../images/colorpicker.png)

Use ColorAide to pick a color in any of the color spaces available. The channels of a color space are laid out like a
gem. Every channel gets a spoke, and every pair of neighboring spokes spans a facet that controls both channels at once.
The gem reshapes itself to match the number of channels in the color space: three channels form a hexagon and four form a
square. Drop a channel's name on another to swap their spokes and change which channels are paired.

ACES color spaces have been arbitrarily limited as they have ginormous headroom.

All results, from any color space, are gamut mapped to the detected display gamut (sRGB, Display P3, or Rec. 2020), but
you can force lower gamuts that fit inside your detected gamut as well. Larger gamuts than the detected gamut will be
unavailable. Lines are drawn on the facets where colors leave the display gamut.

[Try it out](../examples/colorpicker.html){target="_blank" rel="noopener"}

## 3D Color Space Models

![3D Color Models](../images/3d_models.png)

Explore interactive 3D color models in the browser using ColorAide. Models morph from one color space or gamut to
another and can be cut open to see the colors inside, compared with a second gamut, or drawn as glass, wire, or a cloud
of points. Colors can also be plotted to see the path that an interpolation takes through a gamut.

Most color spaces are supported, but color spaces with more than 3 color components (not including alpha) are not
supported. Models can be generated in a number of color gamuts, though a few are restricted to a specific gamut for
practical reasons.

[Try it out](../examples/3d_models.html){target="_blank" rel="noopener"}

## Color Interpolation and Mixing

![Color Interpolation and Mixing](../images/interpolation.png)

Compare the different ways that ColorAide can interpolate and mix colors. Every channel is drawn as a curve so that you
can see how each interpolation method approaches the same colors, and both the colors and their stops can be dragged
around to see how the results respond.

The same colors can also be mixed all at once with weights. The colors are placed at the corners of a shape: the rim is
the interpolation, and the inside is the weighted mix. Where the rim blends into the inside, both approaches agree, and
where there is a seam, they do not.

Options such as hue fix-ups, easing, discrete steps, and the handling of alpha and undefined channels can all be
adjusted, and the Python code that reproduces the results is provided.

[Try it out](../examples/interpolation.html){target="_blank" rel="noopener"}

## Compositing and Blending

![Compositing and Blending](../images/compositing.png)

Stack colored shapes on top of each other to see how ColorAide composites them. Layers can be dragged, resized,
reordered, and made transparent, and every blend mode and Porter-Duff operator is previewed live on the current scene.

Move the pin to any spot to see how its color is calculated: how the blend mode alters each channel, and how much of the
layer and of what is beneath it the operator keeps. Blend modes and operators can be applied to every layer at once or
to one layer at a time.

Layers can be composited in any of the RGB color spaces that ColorAide allows for compositing, and the Python code that
reproduces the color at the pin is provided.

[Try it out](../examples/compositing.html){target="_blank" rel="noopener"}

## Contrast

![Contrast](../images/contrast.png)

See how well text stands out on a background, and which levels of contrast it reaches with either the WCAG 2.1 contrast
ratio or the L\* lightness difference. If a target isn't reached, the closest colors that do reach it are suggested.

Drag the pin around a slice of a color space to explore every text color for a background, or every background for a text
color. Lines mark where each level of contrast is reached, and colors that miss the target are faded. The slice can be
limited to any gamut that fits inside your detected gamut.

Colors can also be viewed as they may appear with color vision deficiencies, and a whole palette can be checked at once.
The Python code that reproduces the contrast is provided.

[Try it out](../examples/contrast.html){target="_blank" rel="noopener"}

## Color Temperature

![Color Temperature](../images/temperature.jpg)

Light a room with a lamp and a window, and set a camera's white balance to see why only one of them can look white. Each
light has a temperature, a tint (∆~uv~), and a brightness, and can be set to common light sources, from a candle to an
overcast sky. Click anything in the room that should be white, and the camera will balance for the light on it.

The lights and the camera are also shown on a chromaticity diagram, along with the black body curve and its isotherms,
and can be dragged around. Any of the chromatic adaptation and correlated color temperature methods that ColorAide
provides can be used, and the Python code that reproduces the results is provided.

The room was rendered ahead of time, but all of its colors are calculated with ColorAide.

[Try it out](../examples/temperature.html){target="_blank" rel="noopener"}

## Wavelengths

![Wavelengths](../images/wavelengths.png)

Draw the spectrum of a light, and see what color it makes. Start with a common light, from daylight to a laser, then
reshape it, block parts of it, or invert it. The color's dominant wavelength and purity are given, and are also shown on
a chromaticity diagram, where the color can be dragged around to create a new light.

Very different spectra can be the same color. Find a twin for a light, and compare how paints look under both of them.
Graphs show how each spectrum is reduced to only three values: X, Y, and Z.

The Python code that reproduces the color is provided.

[Try it out](../examples/wavelengths.html){target="_blank" rel="noopener"}

## Gamut Mapping

![Gamut Mapping](../images/gamut-mapping-demo.jpg)

Fit a whole picture into a smaller gamut, and compare the original with any gamut mapping method, or two methods with
each other. The gamut can be made smaller than what your display can show, so that the colors can be seen both before and
after they are mapped. Common RGB gamuts can be used as well, and so can your own photos, which never leave the browser.

Move the pin to follow a single color. See how much its lightness, chroma, and hue change with every method, and where it
ends up within slices of OkLCh. Ray tracing can be done in any of the Lab-like and LCh-like spaces that ColorAide
provides, and any two of them can be compared with each other. Adaptive lightness can be adjusted for the methods that
support it.

The Python code that reproduces the mapped color is provided.

[Try it out](../examples/gamut_mapping.html){target="_blank" rel="noopener"}

## Filters

![Filters](../images/filters-demo.png)

Stack filters on a picture, and compare it with the original. Each filter can be adjusted, moved, or removed, and they can
be applied in linear sRGB, or in sRGB as CSS does. When there is a CSS equivalent, it is shown as well. You can also use
your own photos, which never leave the browser.

A cube of all sRGB colors shows how filters squash, stretch, or turn every color at once. Move the pin to follow a single
color through each filter, and find all the colors in the picture that look the same as it once they are filtered.

Plates with hidden numbers show what color vision deficiencies do. Each number disappears when the type of cone that it
depends on is missing. The severity and the simulation method can be changed. These are simulations, and not a test of your
vision. Corrective filters can be applied before a simulation to see how they bring the numbers back, and how strongly they
correct can be changed as well.

The Python code that reproduces the filtered color is provided.

[Try it out](../examples/filters.html){target="_blank" rel="noopener"}

## Color Harmonies

![Color Harmonies](../images/harmonies-demo.png)

Which colors go together depends on the color wheel. Pick a color, and see the same harmony on eight different wheels,
from the painter's RYB to OkLCh. The opposite of red can be green, cyan, or teal, and none of them are wrong.

Drag any color around the wheel, and all others will follow. Parts of a wheel that your display can't show are dimmed, and
colors that end up there are replaced with the closest color that can be shown. All of the harmonies that ColorAide
provides can be used.

The colors are also used in a picture, and it can be shown with only the lightness of its colors to see whether they
still stand out from each other.

The Python code that reproduces the harmony is provided.

[Try it out](../examples/harmonies.html){target="_blank" rel="noopener"}

## Color Distance

![Color Distance](../images/distance-demo.png)

How different two colors are depends on how it is measured. Drag two colors around a map, and see every other color
that is just as far away. This can be done with all of the ∆E methods that ColorAide provides, and the rings of all
the methods can be compared on the map of many different Lab-like and LCh-like spaces.

A method may say that a set of colors are all equally different, but they don't always look like it. The colors are
shown next to each other, so you can judge for yourself. You can also see which color name each method finds to be the
closest.

Find out which method sees like you do. Choose which of two colors is closer to a third, and see how often each method
agrees with you.

The Python code that reproduces the distance is provided.

[Try it out](../examples/distance.html){target="_blank" rel="noopener"}

## Tonal Palettes

![Tonal Palettes](../images/tonal-demo.png)

Choose how light everything in an app is once, then turn the hue. The colors change, but the contrast of the text does
not. A light and a dark app are colored with the same tonal palettes, and only use different tones of them. Any of the
tones can be dragged to see how it affects the contrast.

Compare tones with only setting the lightness of a color, and see the difference at every hue at once. A slice through
all colors of a hue shows how much chroma each tone can have. Any of the Lab-like and LCh-like spaces that work with
tones can be used, and tones can be measured with the lightness of different spaces.

The Python code that reproduces the palette is provided.

[Try it out](../examples/tonal.html){target="_blank" rel="noopener"}

## Paint Mixing

![Paint Mixing](../images/paint-mixing-demo.png)

Blue and yellow paint make green, but blue and yellow light do not. Paint on one sheet, and a second one gets the same
strokes, but with the colors mixed as light, in sRGB, or in Oklab. Paint stays wet, so colors mix wherever they touch,
and they can also be smeared or wiped off.

Move the pin to see how much of each paint is in a mix, and what it reflects. Pick any color to get a recipe for it, and
compare the mixes of every pair of paints. The paints can be changed to any color. What they reflect is estimated from
their color, so real paints may mix differently.

The Python code that reproduces the mix at the pin is provided.

[Try it out](../examples/paint_mixing.html){target="_blank" rel="noopener"}

## Color Maps

![Color Maps](../images/color-maps-demo.png)

A color map turns numbers into colors, but a bad one hides what is in the data, or shows what isn't there. Create a color
map, and compare it with another one on the same data. You can also use your own photos, which never leave the browser.

Colors can be interpolated in any of the color spaces that ColorAide provides. The steps between them can then be made
equally different with any of the ∆E methods, and the middle can be kept in place for data where it means something, like
zero. Graphs show how light the map is, and how quickly it changes.

Find out whether everyone can tell the values apart. The map is shown as it may appear with color vision deficiencies and
without any color, and the values that look the most alike are marked.

The Python code that reproduces the color map is provided.

[Try it out](../examples/color_maps.html){target="_blank" rel="noopener"}

## SDR and HDR

![SDR and HDR](../images/sdr-hdr-demo.png)

A sunset has a lot more light than a normal screen can show. See what it takes to make it fit with [tone
mapping](../tonemap.md), and compare the result with the original scene at any exposure. You can also use your own HDR
files (Radiance `.hdr`), which never leave the browser.

Any of the tone mapping methods that ColorAide provides can be used, and so can all of the ways to apply them. Click on
the picture to choose a color, and see what happens to it as it gets brighter and brighter: it may keep its color, turn
white, or change its hue along the way.

HDR also needs its own signals. See how PQ, HLG, and sRGB store the same color, how much light they can represent, and
whether the steps between their values are small enough to not be seen.

The Python code that reproduces the chosen color is provided.

[Try it out](../examples/sdr_hdr.html){target="_blank" rel="noopener"}
