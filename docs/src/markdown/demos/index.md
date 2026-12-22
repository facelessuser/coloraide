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

[Try it out](../examples/colorpicker.html)

## Interactive 3D Color Space Models

![3D Color Models](../images/3d_models.png)

Explore interactive 3D color models in the browser using ColorAide. Models morph from one color space or gamut to
another and can be cut open to see the colors inside, compared with a second gamut, or drawn as glass, wire, or a cloud
of points. Colors can also be plotted to see the path that an interpolation takes through a gamut.

Most color spaces are supported, but color spaces with more than 3 color components (not including alpha) are not
supported. Models can be generated in a number of color gamuts, though a few are restricted to a specific gamut for
practical reasons.

[Try it out](../examples/3d_models.html)
