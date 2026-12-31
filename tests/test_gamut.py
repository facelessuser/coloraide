"""Test gamut mapping fitting."""
import unittest
import math
from coloraide.everything import ColorAll as Color
from coloraide import algebra as alg
from coloraide import gamut
from coloraide.gamut.fit_raytrace import raytrace_box, solve_path
from coloraide.gamut.tools import find_cusp, get_cusp_finder, hue_diff, adaptive_hue_dependent
from coloraide.spaces import okhsl
from coloraide.gamut.fit_oklch_cubic import get_hue_data, get_max_chroma, get_max_chroma_cached
from . import util


class TestGamut(util.ColorAsserts, unittest.TestCase):
    """Test gamut mapping/fitting."""

    def test_coerce_to_rgb_dynamic_range(self):
        """Test that coercing a cylindrical space to RGB retains the dynamic range of the original space."""

        from coloraide.spaces.hsl import HSL

        class HDRHSL(HSL):
            NAME = 'hdr-hsl-test'
            DYNAMIC_RANGE = 'hdr'

        self.assertEqual(gamut.coerce_to_rgb(HSL()).DYNAMIC_RANGE, 'sdr')
        self.assertEqual(gamut.coerce_to_rgb(HDRHSL()).DYNAMIC_RANGE, 'hdr')

    def test_hue_clipping(self):
        """Test hue clipping."""

        self.assertEqual(Color('hsl(-120 50% 75% / 1)').clip().to_string(), 'hsl(240 50 75)')

    def test_in_gamut(self):
        """Test in gamut check."""

        self.assertTrue(Color('red').in_gamut())

    def test_out_of_gamut(self):
        """Test in gamut check."""

        self.assertFalse(Color('color(srgb 2 0 0)').in_gamut())

    def test_in_gamut_other_space(self):
        """Test if a color is in gamut in a different space."""

        self.assertTrue(Color('red').convert('lch').in_gamut('srgb'))

    def test_fit(self):
        """Test fit."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.clone().fit()
        self.assertIsNot(color, color2)
        self.assertTrue(color2.in_gamut())

    def test_fit_self(self):
        """Test fit explicitly in own gamut."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.clone().fit('srgb')
        self.assertIsNot(color, color2)
        self.assertTrue(color2.in_gamut())

    def test_fit_clip(self):
        """Test fit."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.clone().fit(method="clip")
        self.assertIsNot(color, color2)
        self.assertTrue(color2.in_gamut())
        color3 = color.clone().fit()
        self.assertColorNotEqual(color2, color3)

    def test_clip(self):
        """Test fit."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.clone().clip()
        self.assertIsNot(color, color2)
        self.assertTrue(color2.in_gamut())
        color3 = color.clone().fit()
        self.assertColorNotEqual(color2, color3)

    def test_clip_in_place(self):
        """Test clip in place."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.clip()
        self.assertIs(color, color2)
        self.assertTrue(color2.in_gamut())
        color3 = color.clone().fit()
        self.assertColorEqual(color2, color3)

    def test_clip_other_space(self):
        """Test clip other space."""

        color = Color('hsl(330 110% 50%)')
        self.assertFalse(color.in_gamut('srgb'))
        self.assertTrue(color.clip('srgb').in_gamut('srgb'))

    def test_clip_undefined(self):
        """Test that clip leaves undefined channels alone."""

        color = Color('rgb(none 255.1 -0.1)')
        self.assertFalse(color.in_gamut('srgb'))
        color2 = color.clone().clip('srgb')
        self.assertColorEqual(color2, Color('rgb(0 255 0)'))
        self.assertTrue(color2.in_gamut('srgb'))

    def test_clip_other_gamut(self):
        """Test clip when a space defines another space as the gamut."""

        color = Color('orgb', [0.2, 1, 0.8])
        self.assertColorEqual(color.clip(), Color('color(--orgb 0.28313 0.1328 0.6872)'))

    def test_clip_other_gamut_in_gamut(self):
        """Test clip when a space defines another space as the gamut but it is in gamut."""

        color = Color('orange').convert('orgb')
        color2 = color.clone()
        self.assertColorEqual(color.clip(), color2)

    def test_sdr_extremes_low(self):
        """Test SDR extreme low case."""

        color = Color('hsl(none 0% -10%)')
        self.assertColorEqual(color.fit(), Color('hsl(0 0% 0%)'))

    def test_sdr_extremes_high(self):
        """Test SDR extreme high case."""

        color = Color('hsl(none 0% 110%)')
        self.assertColorEqual(color.fit(), Color('hsl(0 0 100)'))

    def test_hdr_extreme_high(self):
        """Test HDR extreme high case."""

        color = Color('color(--rec2100-pq 1.01 0.2 0)')
        self.assertColorEqual(color.fit(), Color('color(rec2100-pq 1 0.67404 0.61331)'))

    def test_hdr_extreme_low(self):
        """Test HDR extreme low case."""

        color = Color('color(--rec2100-pq -0.3 -0.2 0)')
        self.assertColorEqual(color.fit(), Color('color(--rec2100-pq 0.0 0.0 0.0)'))

    def test_bad_fit(self):
        """Test fit."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        with self.assertRaises(ValueError):
            color.fit(method="bad")

    def test_fit_in_place(self):
        """Test fit in place."""

        color = Color('color(srgb 2 0.5 0.5)')
        self.assertFalse(color.in_gamut())
        color2 = color.fit()
        self.assertIs(color, color2)
        self.assertTrue(color2.in_gamut())

    def test_fit_other_space(self):
        """Test fit in other space."""

        color = Color('hsl(330 110% 50%)')
        self.assertFalse(color.in_gamut('srgb'))
        self.assertTrue(color.fit('srgb').in_gamut('srgb'))

    def test_out_of_gamut_other_space(self):
        """Test if a color is in gamut in a different space."""

        self.assertFalse(Color('color(srgb 2 0 0)').convert('lch').in_gamut('srgb'))

    def test_fit_options(self):
        """Test fit options."""

        self.assertColorEqual(
            Color('color(display-p3 0 1 0)').convert('srgb').fit(method='oklch-chroma', jnd=0.002),
            Color('rgb(0 247.37 75.73)')
        )

        self.assertColorEqual(
            Color('color(display-p3 0 1 0)').convert('srgb').fit(method='oklch-chroma', jnd=0.0),
            Color('rgb(0 246.92 78.614)')
        )

    def test_fit_method_to_string(self):
        """Test fit method to string."""

        self.assertEqual(
            Color('color(display-p3 0 1 0)').convert('srgb').to_string(fit='oklch-chroma'),
            'rgb(0 251.37 40.734)'
        )

    def test_fit_options_to_string(self):
        """Test fit options to string."""

        self.assertEqual(
            Color('color(display-p3 0 1 0)').convert('srgb').to_string(fit={'method': 'oklch-chroma', 'jnd': 0.002}),
            'rgb(0 247.37 75.73)'
        )

    def test_minde_lab(self):
        """Test MINDE in Lab."""

        options = {"method": 'minde-chroma', "pspace": 'oklab'}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99673 0.99892 0.33034)')
        )

    def test_minde_adaptive_lightness_lab(self):
        """Test MINDE adaptive lightness."""

        options = {"method": 'minde-chroma', "pspace": 'oklab', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99673 0.99892 0.33034)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.9968 0.99899 0.33037)')
        )

    def test_minde_adaptive_lightness_lch(self):
        """Test MINDE adaptive lightness in ray trace."""

        options = {"method": 'minde-chroma', "pspace": 'oklch', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99673 0.99892 0.33034)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.9968 0.99899 0.33037)')
        )

    def test_scale(self):
        """
        Test conversion from a wavelength to a color with scaling.

        We should have enough accuracy to scale in a linear RGB space and still get the same wavelength.
        """

        for w in range(360, 700, 1):
            self.assertEqual(Color.from_wavelength('srgb', w, scale=False).fit(method='scale').wavelength()[0], w)

    def test_scale_luminance(self):
        """
        Test conversion from a wavelength to a color with scaling and luminance preservation.

        We should have enough accuracy to scale in a linear RGB space and still get the same wavelength, except when
        luminance preservation forces the color to be achromatic, then wavelength will be undefined.
        """

        original = Color('rec2020', [1, 0.8, 0.8])
        scaled_lum = original.clone().fit('srgb', method='scale-luminance', preserve_luminance=True)
        self.assertTrue(math.isclose(original.luminance(), scaled_lum.luminance()))
        self.assertTrue(original.wavelength()[0] == scaled_lum.wavelength()[0])

    def test_scale_source_space(self):
        """Test that the results do not depend on the space, and its white point, that the color is specified in."""

        color = Color('display-p3', [0.1, 0.2, 1])
        for method, expected in (
            ('scale', 'rgb(14.049 49.334 255)'),
            ('scale-luminance', 'rgb(31.983 56.959 255)')
        ):
            # Test with D65 and D50 spaces
            for space in ('display-p3', 'oklab', 'lch-d65', 'lab', 'lch', 'xyz-d50', 'prophoto-rgb'):
                with self.subTest(method=method, space=space):
                    scaled = color.convert(space).fit('srgb', method=method)
                    self.assertColorEqual(scaled.convert('srgb'), Color(expected))

    def test_scale_luminance_d50(self):
        """Test that luminance is preserved when using colors with a D50 white point."""

        for string in ('lab(40% 20 -110)', 'lch(40% 110 280)', 'color(prophoto-rgb 0.2 0.2 0.9)', 'lch(70% 120 60)'):
            with self.subTest(color=string):
                color = Color(string)
                scaled = color.clone().fit('srgb', method='scale-luminance')
                self.assertTrue(scaled.in_gamut('srgb'))
                self.assertTrue(math.isclose(color.luminance(), scaled.luminance(), rel_tol=1e-6))

    def test_scale_subtractive(self):
        """Test a subtractive space."""

        self.assertColorEqual(
            Color('cmy', [1.1, 0.2, -0.01]).fit(method='scale'),
            Color('color(--cmy 1 0.20566 0 / 1)')
        )

    def test_scale_polar(self):
        """Test scale with polar."""

        colors = [
            c.fit('hpluv', method='scale')
            for c in Color.steps(['oklch(90% 0.4 0)', 'oklch(90% 0.4 360)'], steps=100, space='oklch', hue='longer')
        ]

        self.assertColorEqual(colors[0], Color('oklch(0.57985 0.08457 0.10133)'))
        self.assertColorEqual(colors[1], Color('oklch(0.57956 0.08284 3.1507)'))
        self.assertColorEqual(colors[2], Color('oklch(0.57928 0.08128 5.9574)'))
        self.assertColorEqual(colors[3], Color('oklch(0.57901 0.07989 8.528)'))
        self.assertColorEqual(colors[4], Color('oklch(0.57876 0.07867 10.878)'))


class TestRayTrace(util.ColorAsserts, unittest.TestCase):
    """Test gamut mapping/fitting with ray tracing."""

    def test_generic_raytrace_default(self):
        """Test generic ray trace with an LCh space."""

        self.assertColorEqual(
            Color('display-p3', [1, 0, 0]).fit('srgb', method='raytrace'),
            Color('color(display-p3 0.92047 0.28549 0.21889)')
        )

    def test_generic_raytrace_lch(self):
        """Test generic ray trace with an LCh space."""

        self.assertColorEqual(
            Color('display-p3', [1, 0, 0]).fit('srgb', method='raytrace', pspace='lchuv'),
            Color('color(display-p3 0.91916 0.25208 0.25208)')
        )

    def test_generic_raytrace_lab(self):
        """Test generic ray trace with a Lab space."""

        self.assertColorEqual(
            Color('display-p3', [1, 0, 0]).fit('srgb', method='raytrace', pspace='luv'),
            Color('color(display-p3 0.91916 0.25208 0.25208)')
        )

    def test_raytrace_adaptive_lightness_lab(self):
        """Test ray trace adaptive lightness in ray trace."""

        options = {"method": 'raytrace', "pspace": 'oklab', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99227 0.99714 0.32949)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99241 0.99728 0.32955)')
        )

    def test_raytrace_adaptive_lightness_lch(self):
        """Test ray trace adaptive lightness in ray trace."""

        options = {"method": 'raytrace', "pspace": 'oklch', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99227 0.99714 0.32949)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99241 0.99728 0.32955)')
        )

    def test_raytrace_adaptive_lightness_generic_lab(self):
        """Test ray trace adaptive lightness in ray trace using generic path."""

        options = {"method": 'raytrace', "pspace": 'lab-d65', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99297 0.96086 0.70165)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99289 0.96042 0.69339)')
        )

    def test_raytrace_adaptive_lightness_generic_lch(self):
        """Test ray trace adaptive lightness in ray trace using generic path."""

        options = {"method": 'raytrace', "pspace": 'lch-d65', "adaptive": 0.05}

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99297 0.96086 0.70165)')
        )

        options['adaptive'] = 5

        self.assertColorEqual(
            Color('display-p3', [1, 1, 0]).fit('srgb', **options),
            Color('color(display-p3 0.99289 0.96042 0.69339)')
        )

    def test_edge_case_raytrace_adaptive_lightness_lch(self):
        """Test edge case ray trace adaptive lightness."""

        # Force projection out of range on high end. Rays cannot converge, so the intersection is solved directly.
        options = {"method": 'raytrace', "pspace": 'lchuv', "adaptive": 0.5}
        self.assertColorEqual(
            Color('rec2020-oetf', [0, 0, 0.5]).fit('srgb', **options),
            Color('color(--rec2020-oetf 0.04669 0.04669 0.37272)')
        )

    def test_sdr_extremes_low(self):
        """Test SDR extreme low case."""

        color = Color('oklch(-10% 0 none)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0 0 none)'))

    def test_sdr_extremes_high(self):
        """Test SDR extreme high case."""

        color = Color('oklch(110% 0 none)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(100% 0 none)'))

    def test_non_rgb_space(self):
        """Test coercion to RGB."""

        color = Color('oklch(90% .4 270)')
        self.assertColorEqual(color.fit('hpluv', method='raytrace', pspace='oklch'), Color('oklch(0.9 0.04254 270)'))

        color = Color('oklch(90% .4 270)')
        self.assertColorEqual(color.fit('okhsv', method='raytrace', pspace='oklch'), Color('oklch(0.9 0.04813 270)'))

    def test_sdr_extremes_high_non_rgb_space(self):
        """Test coercion of extreme high to RGB."""

        color = Color('oklch(110% 0 none)')
        self.assertColorEqual(color.fit('okhsl', method='raytrace', pspace='oklch'), Color('oklch(100% 0 none)'))

    def test_sdr_extremes_low_non_rgb_space(self):
        """Test failure with non-RGB space."""

        color = Color('oklch(-10% 0 none)')
        self.assertColorEqual(color.fit('okhsl', method='raytrace', pspace='oklch'), Color('oklch(0 0 none)'))

    def test_trace_face1(self):
        """Test tracing of face 1."""

        color = Color('oklch(30% .4 160)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.3 0.06787 160)'))

    def test_trace_face2(self):
        """Test tracing of face 2."""

        color = Color('oklch(90% .4 60)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.9 0.06478 60)'))

    def test_trace_face3(self):
        """Test tracing of face 3."""

        color = Color('oklch(30% .4 10)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.3 0.11997 10)'))

    def test_trace_face4(self):
        """Test tracing of face 4."""

        color = Color('oklch(90% .4 150)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.9 0.18156 150)'))

    def test_trace_face5(self):
        """Test tracing of face 5."""

        color = Color('oklch(30% .4 100)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.3 0.06237 100)'))

    def test_trace_face6(self):
        """Test tracing of face 6."""

        color = Color('oklch(90% .4 270)')
        self.assertColorEqual(color.fit('srgb', method='raytrace', pspace='oklch'), Color('oklch(0.9 0.04813 270)'))

    def test_trace_perpendicular(self):
        """
        Test perpendicular cases.

        Cases are unlikely to occur, but were broken in the original implementation.
        """

        self.assertEqual(raytrace_box([-2, 0.5, 0.5], [2, 0.5, 0.5]), [0, 0.5, 0.5])
        self.assertEqual(raytrace_box([0.5, -2, 0.5], [0.5, 2, 0.5]), [0.5, 0, 0.5])
        self.assertEqual(raytrace_box([0.5, 0.5, -2], [0.5, 0.5, 2]), [0.5, 0.5, 0])

        self.assertEqual(raytrace_box([2, 0.5, 0.5], [-2, 0.5, 0.5]), [1, 0.5, 0.5])
        self.assertEqual(raytrace_box([0.5, 2, 0.5], [0.5, -2, 0.5]), [0.5, 1, 0.5])
        self.assertEqual(raytrace_box([0.5, 0.5, 2], [0.5, 0.5, -2]), [0.5, 0.5, 1])

        self.assertEqual(raytrace_box([0, 2, 0.5], [1, -2, 0.5]), [0.25, 1, 0.5])
        self.assertEqual(raytrace_box([1, 2, 0.5], [0, -2, 0.5]), [0.75, 1, 0.5])

        self.assertEqual(raytrace_box([0.25, 2, 0.5], [0.75, -2, 0.5]), [0.375, 1.0, 0.5])
        self.assertEqual(raytrace_box([1, 2, 0.5], [0, -2, 0.5]), [0.75, 1.0, 0.5])

    def test_ray_extend(self):
        """Rays will extend out from the origin past the end."""

        self.assertEqual(raytrace_box([2, 0.5, 0.5], [1.5, 0.5, 0.5]), [1.0, 0.5, 0.5])

    def test_trace_miss(self):
        """Test some cases that completely miss the box."""

        self.assertEqual(raytrace_box([-1, -3, -1], [5, 6, 7]), [])
        self.assertEqual(raytrace_box([0.5, 1.1, -2], [0.5, 1.1, 2]), [])

        # Our use cases will discard hits that are caused by a point instead of a ray.
        # It is feasible that some implementations would prefer to count this as a hit,
        # but we prefer to ignore non-rays, in the context of gamut mapping, as they
        # represent a point already on the surface which require no further work.
        # Therefore, this case is a miss.
        self.assertEqual(raytrace_box([1, 0, 0], [1, 0, 0]), [])

    def test_ray_trace_no_intersect(self):
        """Test a scenario where an intersect cannot be found in an iteration."""

        # When the intersect is not found, the last good intersect will be selected.
        self.assertColorEqual(
            Color('lch-d65', [0.1, 50, 270]).fit('srgb', method='raytrace', pspace='hct', adaptive=0.05),
            Color('color(--lch-d65 0.08441 0.22909 34.545)')
        )

    def test_ray_trace_very_close_to_gamut(self):
        """Test a scenario where a color is very close to the gamut."""

        self.assertColorEqual(
            Color('srgb', [1.0000000000000004, 0.19694944045886786, 0.026717808177518357]).fit(method='raytrace'),
            Color('rgb(255 50.222 6.813)')
        )

        self.assertColorEqual(
            Color('oklch', [0.95, 0.08189384451629673, 151.5]).fit('srgb', method='raytrace'),
            Color('oklch(0.95 0.08189 151.5)')
        )

        self.assertColorEqual(
            Color('oklch', [0.9921875, 0.03125, 195.75]).fit('srgb', method='raytrace'),
            Color('oklch(0.99219 0.01099 195.75)')
        )

        self.assertColorEqual(
            Color('oklch', [0.9999999999990905, 0.4, 105.5]).fit('srgb', method='raytrace'),
            Color('oklch(1 0 0)')
        )

        self.assertColorEqual(
            Color('oklch', [0.0001220703125, 0.4, 19.75]).fit('srgb', method='raytrace'),
            Color('oklch(0.00012 0.00005 19.75)')
        )
        self.assertColorEqual(
            Color('oklch', [0.95, 0.09041434578382133, 152.5]).fit('display-p3', method='raytrace'),
            Color('oklch(0.95 0.09041 152.5)')
        )
        self.assertColorEqual(
            Color('oklch', [0.95, 0.10357579481449558, 156.5]).fit('rec2020', method='raytrace'),
            Color('oklch(0.95 0.10358 156.5)')
        )

    def test_ray_trace_very_dark_out_of_gamut(self):
        """
        Test that the ray threshold scales with the magnitude of the coordinates.

        Linear RGB values are roughly `L ** 3`, so for very dark colors, rays that are legitimately long relative
        to the color can still be smaller than an absolute threshold. Such rays must not be discarded, or chroma
        and hue will not be reduced along the proper path. Comparisons are done relative to lightness as the
        absolute values are too small to be compared directly.
        """

        for lightness, chroma, hue, expected_ratio, expected_hue in (
            (3.2e-6, 0.33, 142.6, 0.339, 142.61),
            (1e-5, 0.4, 250.0, 0.296, 251.62),
            (5e-5, 0.3, 30.0, 0.391, 30.91)
        ):
            c = Color('oklch', [lightness, chroma, hue]).fit('srgb', method='raytrace').convert('oklch')
            self.assertCompare(c['lightness'] / lightness, 1.0, 3)
            self.assertCompare(c['chroma'] / lightness, expected_ratio, 3)
            self.assertCompare(c['hue'], expected_hue, 2)

    def test_ray_trace_large_gamut_close_to_surface(self):
        """
        Test that the ray threshold scales with the magnitude of the coordinates for large (HDR) gamuts.

        ACEScg has a maximum of 65504, so floating point noise from conversions is much larger than an absolute
        threshold. Colors just outside the gamut should be mapped to the surface at the same lightness, hue, and
        maximum chroma instead of being thrown off by noise in a degenerate ray.
        """

        for lightness, chroma, hue, expected_chroma in (
            (39.60122570393925, 0.724552496102874, 10.933097235863002, 0.72455),
            (39.70448196515093, 0.4033122470304843, 302.55678982054434, 0.40331),
            (35.99018212562615, 6.565474388119603, 336.81235979206247, 6.56547),
            (39.1274450263796, 1.4455118736267205, 348.07538635801905, 1.44551)
        ):
            c = Color('oklch', [lightness, chroma, hue]).fit('acescg', method='raytrace').convert('oklch')
            self.assertCompare(c['lightness'], lightness, 4)
            self.assertCompare(c['chroma'], expected_chroma, 4)
            self.assertCompare(c['hue'], hue, 3)

    def solve_adaptive(self, color, pspace, rgb, linear, mx, adaptive):
        """Find the intersection of the chroma reduction path and gamut surface with simple bisection."""

        start = color.convert(pspace, norm=False)
        cs = start._space
        l, c1, c2 = cs.indexes()
        polar = cs.is_polar()
        if polar:
            chroma, hue = start[c1], start[c2]
        else:
            chroma, hue = math.hypot(start[c1], start[c2]), math.degrees(math.atan2(start[c2], start[c1]))
        white = Color(rgb, [1, 1, 1]).convert(pspace)[l]
        cusp = find_cusp(Color, pspace, rgb, hue)[0]
        anchor = adaptive_hue_dependent(start[l] / white, chroma / white, cusp / white, adaptive) * white

        def point(t):
            """Get the point on the path."""

            c = start.clone()
            c[l] = start[l] + (anchor - start[l]) * t
            c[c1] = start[c1] * (1 - t)
            if not polar:
                c[c2] = start[c2] * (1 - t)
            return c.convert(linear)

        low, high = 0.0, 1.0
        for _ in range(50):
            mid = (low + high) * 0.5
            if all(0 <= x <= mx for x in point(mid)[:-1]):
                high = mid
            else:
                low = mid
        return point(high)

    def test_adaptive_lightness_on_path(self):
        """Test that results are on the chroma reduction path, especially where casting rays fails to converge."""

        blues = [(l, c, h) for l in (3, 10, 20, 30) for c in (20, 100) for h in (262, 270, 285)]
        cases = [('lchuv', 'lchuv', x) for x in blues]
        cases += [('luv', 'lchuv', x) for x in blues]
        cases += [
            (space, 'oklch', (l, 0.3, h))
            for space in ('lch-d65', 'jzczhz', 'hct', 'cam16-jmh') for l in (0.4, 0.6) for h in (30, 150, 265)
        ]

        gamuts = (
            ('srgb', 'srgb-linear'),
            ('rec2020', 'rec2020-linear'),
            ('rec2100-hlg', 'rec2100-linear'),
            ('rec2100-pq', 'rec2100-linear')
        )

        for rgb, linear in gamuts:
            mx = Color(rgb, [1, 1, 1]).convert(linear)[0]
            for pspace, space, coords in cases:
                color = Color(space, coords)
                if all(-1e-6 <= x <= mx + 1e-6 for x in color.convert(linear)[:-1]):
                    continue
                for adaptive in (0.5, 2, 5):
                    with self.subTest(pspace=pspace, gamut=rgb, color=color.to_string(), adaptive=adaptive):
                        # Call the plugin directly as PQ cannot encode negative values, so `Color.fit()` will see
                        # colors that only exceed the minimum as in gamut and never call the plugin.
                        result = color.clone()
                        Color.FIT_MAP['raytrace'].fit(result, rgb, pspace=pspace, adaptive=adaptive)
                        expected = self.solve_adaptive(color, pspace, rgb, linear, mx, adaptive)
                        self.assertLess(result.delta_e(expected, method='ok'), 0.01)

    def test_adaptive_lightness_coerced(self):
        """Test that unconverged results are corrected when the target gamut is coerced to RGB."""

        for space, coords in (
            ('okhsl', [0.5, 0.3, 260]),
            ('okhsv', [0.5, 0.3, 250]),
        ):
            color = Color('oklch', coords)
            result = color.clone().fit(space, method='raytrace', pspace='lchuv', adaptive=0.5)
            l1, c1, h1 = color.convert('lchuv')[:-1]
            l2, c2, h2 = result.convert('lchuv')[:-1]
            cusp = find_cusp(Color, 'lchuv', space, h1)[0]
            anchor = adaptive_hue_dependent(l1 / 100, c1 / 100, cusp / 100, 0.5) * 100

            with self.subTest(gamut=space):
                # On the chroma reduction path
                self.assertAlmostEqual(h2, h1, places=3)
                self.assertAlmostEqual(l2, anchor + (l1 - anchor) * c2 / c1, places=3)

                # On the gamut surface: in gamut, but not if we move slightly back towards the original color
                self.assertTrue(result.in_gamut(space, tolerance=1e-6))
                outside = Color('lchuv', [l2 + (l1 - l2) * 0.001, c2 + (c1 - c2) * 0.001, h1])
                self.assertFalse(outside.in_gamut(space, tolerance=1e-6))

    def test_trace(self):
        """Test that collecting rays does not alter the result and that rays are what they claim to be."""

        color = Color('oklch', [0.7, 0.4, 150])
        for target, options, space, coerced in (
            ('srgb', {}, 'srgb-linear', False),
            ('srgb', {'pspace': 'oklab', 'adaptive': 0.5}, 'srgb-linear', False),
            ('srgb', {'pspace': 'lch-d65'}, 'srgb-linear', False),
            ('srgb', {'pspace': 'luv', 'adaptive': 0.5}, 'srgb-linear', False),
            ('okhsv', {'pspace': 'lch-d65'}, 'okhsv', True)
        ):
            with self.subTest(gamut=target, options=options):
                trace = []
                result = color.clone().fit(target, method='raytrace', trace=trace, **options)
                expected = color.clone().fit(target, method='raytrace', **options)
                self.assertEqual(result.coords(), expected.coords())
                self.assertEqual(len(trace), 1)

                entry = trace[0]
                pspace = options.get('pspace', 'oklch')
                self.assertEqual((entry['space'], entry['pspace'], entry['coerced']), (space, pspace, coerced))
                self.assertIsNone(entry['solved'])
                lightness = color.convert(pspace)[Color.CS_MAP[pspace].indexes()[0]]
                if options.get('adaptive'):
                    self.assertNotAlmostEqual(entry['lightness'], lightness, places=3)
                else:
                    self.assertAlmostEqual(entry['lightness'], lightness)

                self.assertEqual(len(entry['rays']), 4)
                for start, end, hit in entry['rays']:
                    # Every intersection is on the surface of the cube and on the line between the two points
                    self.assertAlmostEqual(min(min(abs(c), abs(c - 1)) for c in hit), 0)
                    i = max(range(3), key=lambda i: abs(end[i] - start[i]))
                    t = (hit[i] - start[i]) / (end[i] - start[i])
                    for a, b, c in zip(start, end, hit):
                        self.assertAlmostEqual(a + (b - a) * t, c)

                # The last intersection is the result
                last = entry['rays'][-1][2]
                if not coerced:
                    self.assertColorEqual(Color(space, last), result.convert(space))

    def test_trace_solved(self):
        """Test that it is noted when casting rays did not converge."""

        trace = []
        color = Color('oklch', [0.3, 0.4, 240])
        result = color.clone().fit('srgb', method='raytrace', pspace='lchuv', adaptive=0.5, trace=trace)
        self.assertColorEqual(Color(trace[0]['space'], trace[0]['solved']), result.convert('srgb-linear'))

    def test_trace_no_rays(self):
        """Test when there is no need to cast rays."""

        # Already in gamut
        trace = []
        Color('green').fit('srgb', method='raytrace', trace=trace)
        self.assertEqual(trace, [])

        # Too light, so it is just white
        for pspace in ('oklch', 'lch-d65'):
            with self.subTest(pspace=pspace):
                trace = []
                Color('oklch', [1.2, 0.2, 90]).fit('srgb', method='raytrace', pspace=pspace, trace=trace)
                self.assertEqual([entry['rays'] for entry in trace], [[]])

        # Entries are added to what is already there
        colors = Color.steps(['oklch(70% 0.4 0)', 'oklch(70% 0.4 90)'], steps=3)
        for c in colors:
            c.fit('srgb', method='raytrace', trace=trace)
        self.assertEqual(len(trace), 4)

    def test_solve_path_no_solution(self):
        """Test that nothing is returned if the path never enters the gamut."""

        self.assertEqual(
            solve_path(
                Color('srgb-linear', [0, 0, 0]), 'oklch', 'srgb-linear',
                [2.0, 0.4, 30.0], [1.5, 0.0, 30.0], 1, 2, True, 0.0, 1.0, None
            ),
            []
        )


class TestHCTGamut(util.ColorAsserts, unittest.TestCase):
    """
    Test HCT gamut mapping by producing tonal maps.

    When we are off, we seem to only be off on a given channel by at most < +/- 1 (between 0 - 255 floating point).
    As this is not a 1:1 port of the Material utilities, different precision of matrices and different gamut mapping
    can cause slight differences in results. We are not aiming to match the Material implementation, but aiming to match
    the intent.
    """

    def test_blue(self):
        """Test blue tonal maps."""

        hct = Color('#0000ff').convert('hct')
        tones = [100, 95, 90, 80, 70, 60, 50, 40, 30, 20, 10, 0]
        expect = ['#ffffff', '#f1efff', '#e0e0ff', '#bec2ff',
                  '#9da3ff', '#7c84ff', '#5a64ff', '#343dff',
                  '#0000ef', '#0001ac', '#00006e', '#000000']

        # A channel should be off no more than by 1 in a scale of 0 - 255
        # Due to the fact that Material uses less precise matrices
        options = {'method': 'hct-chroma', 'jnd': 0.0}
        for tone, answer in zip(tones, expect):
            s1 = [c * 255 for c in hct.clone().set('tone', tone).convert('srgb').fit(**options)[:-1]]
            s2 = [c * 255 for c in Color(answer)[:-1]]
            for c1, c2 in zip(s1, s2):
                self.assertTrue(math.isclose(c1, c2, abs_tol=1.0))

        hct.set('chroma', 16)
        expect = ['#ffffff', '#f1efff', '#e1e0f9', '#c5c4dd',
                  '#a9a9c1', '#8f8fa6', '#75758b', '#5c5d72',
                  '#444559', '#2e2f42', '#191a2c', '#000000']

        for tone, answer in zip(tones, expect):
            s1 = [c * 255 for c in hct.clone().set('tone', tone).convert('srgb').fit(**options)[:-1]]
            s2 = [c * 255 for c in Color(answer)[:-1]]
            for c1, c2 in zip(s1, s2):
                self.assertTrue(math.isclose(c1, c2, abs_tol=1.0))

    def test_inside_but_high_chroma(self):
        """Test gamut mapping a color with high chroma, but inside gamut due to technically of algorithm."""

        self.assertColorEqual(
            Color('hct', [270, 30, 0]).fit('srgb', method='hct-chroma'),
            Color('hct', [float('nan'), 0, 0])
        )


class TestPointerGamut(util.ColorAsserts, unittest.TestCase):
    """Test Pointer's gamut."""

    def test_in_pointer_gamut_too_light(self):
        """Test gamut check when too light."""

        self.assertFalse(Color('white').in_gamut('pointer-gamut'))

    def test_in_pointer_gamut_too_dark(self):
        """Test gamut check when too dark."""

        self.assertFalse(Color('black').in_gamut('pointer-gamut'))

    def test_in_pointer_gamut(self):
        """Test gamut check in gamut."""

        self.assertTrue(Color('orange').in_gamut('pointer-gamut'))

    def test_out_of_pointer_gamut(self):
        """Test gamut check out of gamut."""

        self.assertFalse(Color('red').in_gamut('pointer-gamut'))

    def test_fit_pointer_gamut_too_light(self):
        """Test fitting gamut when too light."""

        self.assertColorEqual(Color('white').fit('pointer-gamut'), Color('rgb(226.33 226.33 226.33)'))

    def test_fit_pointer_gamut_too_dark(self):
        """Test fitting gamut when too dark."""

        self.assertColorEqual(Color('black').fit('pointer-gamut'), Color('rgb(37.667 37.667 37.667)'))

    def test_fit_pointer_gamut(self):
        """Test gamut check out of gamut."""

        self.assertColorEqual(Color('red').fit('pointer-gamut'), Color('rgb(244 46.539 23.139)'))

    def test_fit_pointer_gamut_clip(self):
        """Test that the `clip` method gives the same result as the default when fitting Pointer's gamut."""

        color = Color('oklch(70% 0.4 150)')
        self.assertFalse(color.in_gamut('pointer-gamut'))
        self.assertColorEqual(
            color.clone().fit('pointer-gamut', method='clip'),
            color.clone().fit('pointer-gamut')
        )

    def test_pointer_boundary_too_light(self):
        """Test when pointer boundary is request is too light."""

        with self.assertRaises(ValueError):
            gamut.pointer.pointer_gamut_boundary(0)

    def test_pointer_boundary_too_dark(self):
        """Test when pointer boundary is request is too dark."""

        with self.assertRaises(ValueError):
            gamut.pointer.pointer_gamut_boundary(100)

    def test_pointer_boundary_mid(self):
        """Test when pointer boundary request."""

        boundary = gamut.pointer.pointer_gamut_boundary(50)
        # Test a sample of the values
        test = [boundary[0], boundary[5], boundary[8]]
        expected = [[0.47971142940104206, 0.2384179501289976, 0.18418651851244416],
                    [0.634800855490809, 0.35129621215430396, 0.18418651851244416],
                    [0.49892034937725527, 0.45347791373057683, 0.18418651851244416]]

        for coords1, coords2 in zip(test, expected):
            [self.assertCompare(a, b) for a, b in zip(coords1, coords2)]

    def test_pointer_boundary_max(self):
        """Test pointer boundary max request."""

        boundary = gamut.pointer.pointer_gamut_boundary()
        # Test a sample of the values
        test = [boundary[0], boundary[5], boundary[8]]
        expected = [[0.5076988072583095, 0.2255929648510513, 0.11250973799663784],
                    [0.634800855490809, 0.35129621215430396, 0.18418651851244416],
                    [0.5260711281340981, 0.462168144862833, 0.482781043708229]]

        for coords1, coords2 in zip(test, expected):
            [self.assertCompare(a, b) for a, b in zip(coords1, coords2)]


class TestMacadamLimits(util.ColorAsserts, unittest.TestCase):
    """Test Macadam limits."""

    def test_in_macadam_limits_too_light(self):
        """Test gamut check when too light."""

        self.assertFalse(Color('srgb', [1.1, 1.1, 1.1]).in_gamut('macadam-limits'))

    def test_in_macadam_limits_too_dark(self):
        """Test gamut check when too dark."""

        self.assertFalse(Color('srgb', [-0.1, -0.1, -0.1]).in_gamut('macadam-limits'))
    def test_in_macadam_limits(self):
        """Test gamut check in gamut."""

        self.assertTrue(Color('orange').in_gamut('macadam-limits'))
    def test_out_of_macadam_limits(self):
        """Test gamut check out of gamut."""

        self.assertFalse(Color('rec2020', [0, 1, 0]).in_gamut('macadam-limits'))
    def test_fit_macadam_limits_too_light(self):
        """Test fitting gamut when too light."""

        self.assertColorEqual(Color('srgb', [1.1, 1.1, 1.1]).fit('macadam-limits'), Color('white'))

    def test_fit_macadam_limits_too_dark(self):
        """Test fitting gamut when too dark."""

        self.assertColorEqual(Color('srgb', [-0.1, -0.1, -0.1]).fit('macadam-limits'), Color('black'))

    def test_fit_macadam_limits_gamut(self):
        """Test gamut check out of gamut."""

        self.assertColorEqual(
            Color('rec2020', [0, 1, 0]).fit('macadam-limits'),
            Color('color(rec2020 0.46617 0.96758 0.46617)')
        )

    def test_fit_macadam_limits_clip(self):
        """Test that the `clip` method gives the same result as the default when fitting the Macadam limits."""

        color = Color('oklch(70% 0.4 150)')
        self.assertFalse(color.in_gamut('macadam-limits'))
        self.assertColorEqual(
            color.clone().fit('macadam-limits', method='clip'),
            color.clone().fit('macadam-limits')
        )

    def test_macadam_limits_too_light(self):
        """Test when pointer boundary is request is too light."""

        with self.assertRaises(ValueError):
            gamut.macadam_limits.macadam_limits(-0.01)

    def test_macadam_limits_too_dark(self):
        """Test when pointer boundary is request is too dark."""

        with self.assertRaises(ValueError):
            gamut.macadam_limits.macadam_limits(1.01)

    def test_macadam_limits_mid(self):
        """Test when pointer boundary request."""

        boundary = gamut.macadam_limits.macadam_limits(0.5)
        # Test a sample of the values
        test = [boundary[0], boundary[5], boundary[8]]
        expected = [[0.48014756568499994, 0.329, 0.5],
                    [0.4956350272100697, 0.3450047410426876, 0.5],
                    [0.5064113262377211, 0.3562243514807566, 0.5]]

        for coords1, coords2 in zip(test, expected):
            [self.assertCompare(a, b) for a, b in zip(coords1, coords2)]

    def test_macadam_limits_max(self):
        """Test pointer boundary max request."""

        boundary = gamut.macadam_limits.macadam_limits()
        # Test a sample of the values
        test = [boundary[0], boundary[5], boundary[8]]
        expected = [[0.6707956551209999, 0.329, 1],
                    [0.6418735466024112, 0.35779895366033343, 1],
                    [0.626504624034622, 0.37310236379529593, 1]]

        for coords1, coords2 in zip(test, expected):
            [self.assertCompare(a, b) for a, b in zip(coords1, coords2)]


class TestVisibleSpectrum(util.ColorAsserts, unittest.TestCase):
    """Test visible spectrum."""

    def test_visible_spectrum(self):
        """Test gamut check in visible spectrum."""

        self.assertTrue(Color('rec2020', [1, 1, 1]).in_gamut('visible-spectrum'))
        self.assertTrue(Color('rec2020', [1, 0, 0]).in_gamut('visible-spectrum'))
        self.assertTrue(Color('rec2020', [0, 1, 0]).in_gamut('visible-spectrum'))
        self.assertTrue(Color('rec2020', [0, 0, 1]).in_gamut('visible-spectrum'))
        self.assertFalse(Color('rec2020', [1.1, 1.1, 1.1]).in_gamut('visible-spectrum'))
        self.assertFalse(Color('prophoto-rgb', [0, 0, 1]).in_gamut('visible-spectrum'))

    def test_visible_spectrum_xy_threshold(self):
        """Test gamut check using xy threshold."""

        # Rec. 2020 is right on the spectral locus, but uses rounded primaries
        self.assertTrue(Color('rec2020', [1, 1, 1]).in_gamut('visible-spectrum', xy_tolerance=0))
        self.assertFalse(Color('rec2020', [1, 0, 0]).in_gamut('visible-spectrum', xy_tolerance=0))
        self.assertFalse(Color('rec2020', [0, 1, 0]).in_gamut('visible-spectrum', xy_tolerance=0))
        self.assertFalse(Color('rec2020', [0, 0, 1]).in_gamut('visible-spectrum', xy_tolerance=0))

    def test_visible_spectrum_xy_threshold_none(self):
        """Test gamut check using assuming the normal threshold for xy threshold."""

        # Rec. 2020 is right on the spectral locus, but uses rounded primaries
        self.assertTrue(Color('rec2020', [1, 1, 1]).in_gamut('visible-spectrum', xy_tolerance=None))
        self.assertTrue(Color('rec2020', [1, 0, 0]).in_gamut('visible-spectrum', xy_tolerance=None))
        self.assertFalse(Color('rec2020', [0, 1, 0]).in_gamut('visible-spectrum', xy_tolerance=None))
        self.assertFalse(Color('rec2020', [0, 0, 1]).in_gamut('visible-spectrum', xy_tolerance=None))

    def test_fit_visible_spectrum(self):
        """Fit colors to visible spectrum."""

        self.assertTrue(
            Color('rec2020', [1.1, 1.1, 1.1]).fit('visible-spectrum'),
            Color('rec2020', [1, 1, 1])
        )
        self.assertColorEqual(
            Color('prophoto-rgb', [0, 1, 0]).fit('visible-spectrum'),
            Color('color(prophoto-rgb 0.14843 0.99272 0.14843)')
        )
        self.assertColorEqual(
            Color('prophoto-rgb', [0, 0, 1]).fit('visible-spectrum'),
            Color('color(prophoto-rgb 0.00137 0.00137 0.0158)')
        )

    def test_fit_visible_spectrum_threshold(self):
        """Fit colors to visible spectrum."""

        # Custom tolerance
        self.assertColorEqual(
            Color('rec2020', [0, 1, 0]).fit('visible-spectrum', xy_tolerance=0),
            Color('color(rec2020 0.03137 0.99995 0.03137)')
        )
        self.assertColorEqual(
            Color('rec2020', [0, 0, 1]).fit('visible-spectrum', xy_tolerance=None),
            Color('color(rec2020 0.03558 0.03558 0.99779)')
        )

        # Normal tolerance
        self.assertColorEqual(
            Color('rec2020', [1, 0, 0]).fit('visible-spectrum'),
            Color('rec2020', [1, 0, 0])
        )
        self.assertColorEqual(
            Color('rec2020', [0, 1, 0]).fit('visible-spectrum'),
            Color('rec2020', [0, 1, 0])
        )
        self.assertColorEqual(
            Color('rec2020', [0, 0, 1]).fit('visible-spectrum'),
            Color('rec2020', [0, 0, 1])
        )

    def test_fit_visible_spectrum_in_gamut(self):
        """Test that colors fit to the visible spectrum are in the visible spectrum."""

        for xy_tolerance in (1e-3, 0, 1e-2):
            for x in range(0, 90, 10):
                for y in range(5, 95, 10):
                    color = Color('xyy', [x / 100, y / 100, 0.2])
                    with self.subTest(color=color.to_string(), xy_tolerance=xy_tolerance):
                        color.fit('visible-spectrum', xy_tolerance=xy_tolerance)
                        self.assertTrue(color.in_gamut('visible-spectrum', xy_tolerance=xy_tolerance))

    def test_fit_visible_spectrum_clip(self):
        """Test that the `clip` method gives the same result as the default when fitting the visible spectrum."""

        color = Color('oklch(70% 0.4 150)')
        self.assertFalse(color.in_gamut('visible-spectrum'))
        self.assertColorEqual(
            color.clone().fit('visible-spectrum', method='clip'),
            color.clone().fit('visible-spectrum')
        )

    def test_fit_visible_spectrum_alpha(self):
        """Test that alpha is preserved when fitting the visible spectrum."""

        self.assertColorEqual(
            Color('prophoto-rgb', [0, 1, 0], 0.5).fit('visible-spectrum'),
            Color('color(prophoto-rgb 0.14843 0.99272 0.14843 / 0.5)')
        )
        self.assertColorEqual(
            Color('prophoto-rgb', [0, 1, 0], math.nan).fit('visible-spectrum'),
            Color('color(prophoto-rgb 0.14843 0.99272 0.14843 / none)'),
            none=True
        )

    def test_ignore_luminance(self):
        """Test ignore luminance."""

        self.assertFalse(Color('rec2100-hlg', [1, 1, 1]).in_gamut('visible-spectrum'))
        self.assertTrue(Color('rec2100-hlg', [1, 1, 1]).in_gamut('visible-spectrum', ignore_luminance=True))

        self.assertColorEqual(
            Color('rec2100-hlg', [0, 1, 0]).fit('visible-spectrum'),
            Color('color(rec2100-hlg 0 0.82507 0)')
        )
        self.assertColorEqual(
            Color('rec2100-hlg', [0, 1, 0]).fit('visible-spectrum', ignore_luminance=True),
            Color('color(rec2100-hlg 0 1 0)')
        )


class TestOkLChCubic(util.ColorAsserts, unittest.TestCase):
    """Test OkLCh cubic gamut mapping."""

    def test_map(self):
        """Test gamut mapping."""

        self.assertColorEqual(
            Color('rec2020', [1, 0, 0]).fit('display-p3', method='oklch-cubic').convert('display-p3'),
            Color('color(display-p3 1 0.28951 0.29785)')
        )
        self.assertColorEqual(
            Color('rec2020', [0, 1, 0]).fit('display-p3', method='oklch-cubic').convert('display-p3'),
            Color('color(display-p3 0 0.95922 0.42473)')
        )
        self.assertColorEqual(
            Color('rec2020', [0, 0, 1]).fit('display-p3', method='oklch-cubic').convert('display-p3'),
            Color('color(display-p3 0 0.31148 0.55913)')
        )
        self.assertColorEqual(
            Color('rec2020', [1.1, 1.1, 1.1]).fit('display-p3', method='oklch-cubic').convert('display-p3'),
            Color('color(display-p3 1 1 1)')
        )
        self.assertColorEqual(
            Color('rec2020', [-0.1, -0.1, -0.1]).fit('display-p3', method='oklch-cubic').convert('display-p3'),
            Color('color(display-p3 0 0 0)')
        )

    def test_map_white_point(self):
        """Test gamut mapping with different white point."""

        self.assertColorEqual(
            Color('oklch', [0.5, 0.8, 100]).fit('prophoto-rgb', method='oklch-cubic').convert('prophoto-rgb'),
            Color('color(prophoto-rgb 0.32585 0.31658 0)')
        )

    def test_cached_map(self):
        """Test gamut mapping with hue data cache."""

        self.assertColorEqual(
            Color('rec2020', [1, 0, 0]).fit('display-p3', method='oklch-cubic', cache=True).convert('display-p3'),
            Color('color(display-p3 1 0.28951 0.29785)')
        )
        self.assertColorEqual(
            Color('rec2020', [0, 1, 0]).fit('display-p3', method='oklch-cubic', cache=True).convert('display-p3'),
            Color('color(display-p3 0 0.95922 0.42473)')
        )
        self.assertColorEqual(
            Color('rec2020', [0, 0, 1]).fit('display-p3', method='oklch-cubic', cache=True).convert('display-p3'),
            Color('color(display-p3 0 0.31148 0.55913)')
        )
        self.assertColorEqual(
            Color('rec2020', [1.1, 1.1, 1.1]).fit('display-p3', method='oklch-cubic', cache=True).convert('display-p3'),
            Color('color(display-p3 1 1 1)')
        )
        self.assertColorEqual(
            Color(
                'rec2020', [-0.1, -0.1, -0.1]
            ).fit('display-p3', method='oklch-cubic', cache=True).convert('display-p3'),
            Color('color(display-p3 0 0 0)')
        )

        self.assertTrue(get_hue_data.cache_info().currsize != 0)
        Color('rec2020', [1, 0, 0]).fit('display-p3', method='oklch-cubic', clear_cache=True)
        self.assertTrue(get_hue_data.cache_info().currsize == 0)

    def test_hdr_max_lightness(self):
        """Test that HDR spaces use the HDR lightness limit and not the SDR limit."""

        mx = Color('rec2100-hlg', [1, 1, 1]).convert('rec2100-linear')[0]
        max_l = mx ** (1 / 3)

        # At or above the maximum lightness, we get the linear maximum, not SDR white
        for l in (max_l, max_l + 1):
            c = Color('oklch', [l, 0.2, 120]).fit('rec2100-hlg', method='oklch-cubic')
            self.assertColorEqual(c.convert('rec2100-linear'), Color('rec2100-linear', [mx, mx, mx]))
            self.assertColorEqual(c.convert('rec2100-hlg'), Color('rec2100-hlg', [1, 1, 1]))

        # Lightness above SDR is preserved and the result lands on the HDR gamut surface
        for cache in (False, True):
            c = Color('oklch', [1.3, 0.4, 250]).fit('rec2100-hlg', method='oklch-cubic', cache=cache)
            self.assertAlmostEqual(c.convert('oklch')['lightness'], 1.3, places=4)
            coords = c.convert('rec2100-linear')[:-1]
            self.assertTrue(all(-1e-6 <= x <= mx + 1e-6 for x in coords))
            self.assertTrue(any(abs(x) < 1e-6 or abs(x - mx) < 1e-6 for x in coords))
            self.assertTrue(c.in_gamut('rec2100-hlg', tolerance=1e-6))

    def test_hdr_cache_matches_uncached(self):
        """Test cached and uncached solvers agree for HDR gamuts."""

        for l in (0.3, 1.0, 1.4):
            for h in (30, 140, 260, 330):
                orig = Color('oklch', [l, 1.0, h])
                self.assertColorEqual(
                    orig.clone().fit('rec2100-hlg', method='oklch-cubic'),
                    orig.clone().fit('rec2100-hlg', method='oklch-cubic', cache=True)
                )

    def test_abstract_minimum(self):
        """Test that a non-zero minimum (not used by any registered space) is solved on both paths."""

        name = 'rec2020-linear'
        cs = Color.CS_MAP[name]
        cat = Color.CHROMATIC_ADAPTATION
        adapt = Color.CAT_MAP[cat]

        for mn, mx in ((0.05, 1.0), (0.05, 2.5), (-0.1, 1.0)):
            for l in (0.4, 0.7, 0.95):
                for h in (30, 140, 200, 300):
                    c1 = get_max_chroma(name, cs, cat, adapt, l, h, mn, mx)
                    c2 = get_max_chroma_cached(name, cs, cat, adapt, l, 5.0, h, mn, mx)
                    self.assertAlmostEqual(c1, c2, places=8)

                    # On the surface: in range, with a channel on a bound, and just past it is out of range
                    coords = Color('oklch', [l, c1, h]).convert(name, norm=False)[:-1]
                    self.assertTrue(all(mn - 1e-7 <= x <= mx + 1e-7 for x in coords))
                    self.assertTrue(any(abs(x - mn) < 1e-7 or abs(x - mx) < 1e-7 for x in coords))
                    coords = Color('oklch', [l, c1 + 1e-4, h]).convert(name, norm=False)[:-1]
                    self.assertFalse(all(mn <= x <= mx for x in coords))

    def test_bad_space(self):
        """Test unsupported space."""

        with self.assertRaises(ValueError):
            Color('rec2020', [1, 0, 0]).fit('hpluv', method='oklch-cubic')


class TestCusp(util.ColorAsserts, unittest.TestCase):
    """Test finding the cusp of an RGB gamut."""

    def assert_cusp(self, result, expected, places=5):
        """Compare the lightness and chroma of a cusp."""

        for a, b in zip(result, expected, strict=True):
            self.assertAlmostEqual(a, b, places=places)

    def test_corners(self):
        """Test that the hue of primary and secondary colors gives the color back."""

        for space in ('oklch', 'lch-d65', 'jzczhz', 'hct', 'cam16-jmh'):
            for name in ('red', 'yellow', 'lime', 'cyan', 'magenta'):
                c = Color(name).convert(space)
                l, chroma, h = (c[i] for i in c._space.indexes())
                with self.subTest(space=space, name=name):
                    self.assert_cusp(find_cusp(Color, space, 'srgb', h), [l, chroma])

    def test_against_okhsl(self):
        """Compare against the Oklab specific approach used in Okhsl."""

        for h in range(0, 360, 3):
            # The analytical approach does not account for the hue reversal near blue
            if 262 < h < 265:
                continue
            a, b = math.cos(math.radians(h)), math.sin(math.radians(h))
            with self.subTest(hue=h):
                self.assert_cusp(
                    find_cusp(Color, 'oklch', 'srgb', h),
                    okhsl.find_cusp(a, b, okhsl.LMS_TO_SRGBL, okhsl.SRGBL_COEFF),
                    places=3
                )

    def test_in_gamut_boundary(self):
        """Test that the cusp has the requested hue, is in gamut, and cannot have more chroma."""

        for space in ('oklch', 'lch-d65', 'lchuv', 'ictcp', 'ipt', 'hct'):
            # Use linear spaces as small errors near zero are greatly exaggerated by some transfer functions
            for rgb in ('srgb-linear', 'display-p3-linear', 'rec2020-linear'):
                for h in range(0, 360, 20):
                    l, c = find_cusp(Color, space, rgb, h)
                    colors = []
                    for scale in (1.0, 1.001):
                        coords = [0.0] * 3
                        cs = Color.CS_MAP[space]
                        i = cs.indexes()
                        coords[i[0]] = l
                        if cs.is_polar():
                            coords[i[1]], coords[i[2]] = c * scale, h
                        else:
                            coords[i[1]] = c * scale * math.cos(math.radians(h))
                            coords[i[2]] = c * scale * math.sin(math.radians(h))
                        colors.append(Color(space, coords))
                    with self.subTest(space=space, gamut=rgb, hue=h):
                        self.assertTrue(colors[0].in_gamut(rgb, tolerance=1e-5))
                        self.assertFalse(colors[1].in_gamut(rgb, tolerance=0))

    def test_rectangular_matches_polar(self):
        """Test that Lab-ish and LCh-ish forms give the same results."""

        for h in range(0, 360, 30):
            self.assert_cusp(find_cusp(Color, 'oklab', 'display-p3', h), find_cusp(Color, 'oklch', 'display-p3', h))

    def test_off_edge(self):
        """Test cases where the cusp is found inside a face, not on the edge of the RGB cube."""

        # Expected values were found by exhaustively searching the RGB surface
        self.assert_cusp(find_cusp(Color, 'lchuv', 'display-p3', 264.37), [39.28586, 139.80302], places=4)
        self.assert_cusp(find_cusp(Color, 'lchuv', 'rec2020', 259.37), [39.37568, 142.00931], places=4)

    def test_hue_reversal(self):
        """Test cases where the path along the RGB edges crosses the hue more than once."""

        # Expected values were found by exhaustively searching the RGB surface
        self.assert_cusp(find_cusp(Color, 'igpgtg', 'display-p3', 58.37), [0.57573, 0.462848], places=4)
        self.assert_cusp(find_cusp(Color, 'igpgtg', 'prophoto-rgb', 96.37), [0.83919, 0.733191], places=3)

    def test_hdr(self):
        """Test that the cusp scales with the size of an HDR gamut."""

        l1, c1 = find_cusp(Color, 'oklch', 'rec2020', 40)
        l2, c2 = find_cusp(Color, 'oklch', 'rec2100-pq', 40)
        self.assertAlmostEqual(c1 / l1, c2 / l2, places=5)
        self.assertAlmostEqual(l2 / l1, (10000 / 203) ** (1 / 3), places=5)

    def test_equivalent_gamuts(self):
        """Test that spaces that share the same RGB gamut give the same results."""

        expected = find_cusp(Color, 'oklch', 'srgb', 130)
        for rgb in ('srgb-linear', 'hsl', 'cmy', 'rec709'):
            with self.subTest(gamut=rgb):
                self.assert_cusp(find_cusp(Color, 'oklch', rgb, 130), expected)

    def test_coerced_gamut(self):
        """Test a cylindrical gamut with no RGB space, which should be close to sRGB in this case."""

        self.assert_cusp(find_cusp(Color, 'oklch', 'okhsl', 130), find_cusp(Color, 'oklch', 'srgb', 130), places=2)

    def test_radians(self):
        """Test that hue is given in the units of the space."""

        c = Color('srgb', [1, 0.5, 0]).convert('msh')
        l, s = find_cusp(Color, 'msh', 'srgb', c['h'])
        self.assertGreater(s, c['s'] - 1e-6)
        self.assertAlmostEqual(Color('msh', [l, s, c['h']]).convert('lab-d65').convert('msh')['h'], c['h'], places=5)

    def test_undefined_hue(self):
        """Test that an undefined hue is treated as zero."""

        self.assertEqual(find_cusp(Color, 'oklch', 'srgb', math.nan), find_cusp(Color, 'oklch', 'srgb', 0))

    def test_bad_space(self):
        """Test a space that has no concept of chroma."""

        with self.assertRaises(ValueError):
            find_cusp(Color, 'srgb', 'srgb', 0)

    def test_bad_gamut(self):
        """Test a space that does not have a gamut."""

        for rgb in ('xyz-d65', 'oklab'):
            with self.assertRaises(ValueError):
                find_cusp(Color, 'oklch', rgb, 0)

    def test_conversion(self):
        """Test that directly following the conversion chain is the same as converting a color."""

        # Includes chromatic adaptation, Lab-ish spaces, channels in a different order, and HDR
        for space in ('oklch', 'lab', 'lch', 'hct', 'jzczhz', 'xyb'):
            for rgb, linear in (
                ('srgb', 'srgb-linear'), ('prophoto-rgb', 'prophoto-rgb-linear'), ('rec2100-pq', 'rec2100-linear')
            ):
                finder = get_cusp_finder(Color, space, rgb)
                mx = Color(rgb, [1, 1, 1]).convert(linear)[0]
                for unit in ([1, 0.25, 0], [0, 1, 0.5], [0.75, 0, 1]):
                    c = Color(linear, [x * mx for x in unit]).convert(space, norm=False)
                    l, a, b = (c[i] for i in c._space.indexes())
                    if not c._space.is_polar():
                        a, b = math.hypot(a, b), math.degrees(math.atan2(b, a))
                    with self.subTest(space=space, gamut=rgb, unit=unit):
                        l2, c2, h2 = finder.lch(unit)
                        self.assertAlmostEqual(l2, l, places=10)
                        self.assertAlmostEqual(c2, a, places=10)
                        self.assertAlmostEqual(hue_diff(h2, b), 0, places=9)

    def test_lookup(self):
        """Test that no segment that crosses a hue is missed when segments are looked up by hue."""

        for space, rgb in (('oklch', 'srgb'), ('igpgtg', 'prophoto-rgb'), ('ipt', 'srgb'), ('lchuv', 'display-p3')):
            finder = get_cusp_finder(Color, space, rgb)
            # Include the hues where segments meet and whole degrees
            hues = [s[3] for s in finder.segments] + list(range(360)) + [x + 0.37 for x in range(360)]
            for h in hues:
                expected = [
                    s for s in finder.segments
                    if hue_diff(s[3], h) * hue_diff(s[4], h) <= 0 and abs(hue_diff(s[3], h) - hue_diff(s[4], h)) < 180
                ]
                found = finder.lookup[math.floor(h) % 360]
                self.assertTrue(expected)
                self.assertTrue(all(s in found for s in expected), msg=f'{space} {rgb} {h}')

    def test_hue_wrap(self):
        """Test that equivalent hues give the same cusp."""

        for h in (0, 0.25, 40, 359.75):
            expected = find_cusp(Color, 'oklch', 'srgb', h)
            for offset in (-720, -360, 360, 720):
                self.assert_cusp(find_cusp(Color, 'oklch', 'srgb', h + offset), expected, places=6)

    def test_tolerance(self):
        """Test that the hue tolerance does not meaningfully affect the cusp."""

        from coloraide.gamut import tools
        from unittest import mock

        for space, rgb in (('oklch', 'srgb'), ('jzczhz', 'srgb'), ('ictcp', 'rec2100-pq'), ('ipt', 'display-p3')):
            finder = get_cusp_finder(Color, space, rgb)
            for h in range(3, 360, 9):
                l1, c1 = finder.find(h)
                with mock.patch.object(tools, 'CUSP_HUE_TOLERANCE', 1e-10):
                    l2, c2 = finder.find(h)
                with self.subTest(space=space, gamut=rgb, hue=h):
                    self.assertLess(abs(l1 - l2) / finder.max_light, 2e-5)
                    self.assertLess(abs(c1 - c2) / finder.max_light, 2e-5)


class TestAdaptiveLightness(util.ColorAsserts, unittest.TestCase):
    """Test adaptive lightness."""

    OPTIONS = {'adaptive': 0.5}

    def test_formula(self):
        """Test the calculation of the lightness anchor."""

        for cusp in (0.25, 0.5, 0.9):
            # No change if there is no chroma, or if the lightness is already the same as the cusp
            for l in (0.0, 0.2, 0.6, 1.0):
                self.assertAlmostEqual(adaptive_hue_dependent(l, 0.0, cusp, 0.5), l)
            self.assertAlmostEqual(adaptive_hue_dependent(cusp, 0.4, cusp, 0.5), cusp)

            # More chroma, or a larger factor, moves the anchor closer to the cusp, but never past it
            for l in (0.0, 1.0):
                steps = ((0.1, 0.5), (0.4, 0.5), (0.4, 5), (4, 50))
                anchors = [adaptive_hue_dependent(l, c, cusp, a) for c, a in steps]
                distance = [abs(x - cusp) for x in anchors]
                self.assertEqual(distance, sorted(distance, reverse=True))
                self.assertTrue(all((x - cusp) * (l - cusp) > 0 for x in anchors))

    def test_approaches_cusp(self):
        """Test that a very large factor sends an extremely chromatic color towards the cusp's lightness."""

        for method in ('raytrace', 'minde-chroma'):
            for h in (30, 110, 200, 300):
                cusp = find_cusp(Color, 'oklch', 'srgb', h)
                options = {'method': method, 'adaptive': 1000}
                if method == 'minde-chroma':
                    options['jnd'] = 0
                for l in (0.35, 0.95):
                    c = Color('oklch', [l, 5, h]).fit('srgb', **options).convert('oklch')
                    with self.subTest(method=method, hue=h, lightness=l):
                        self.assertAlmostEqual(c['l'], cusp[0], delta=0.03)
                        self.assertAlmostEqual(c['c'], cusp[1], delta=0.03)

    def test_methods_agree(self):
        """Test that ray trace and MINDE chroma, with no JND, give similar results in SDR and HDR."""

        for pspace in ('oklch', 'oklab', 'lch-d65', 'lab-d65', 'ictcp'):
            for rgb in ('srgb', 'display-p3', 'rec2100-pq'):
                for h in range(0, 360, 45):
                    c = Color('oklch', [0.7, 0.45, h])
                    with self.subTest(pspace=pspace, gamut=rgb, hue=h):
                        a = c.clone().fit(rgb, method='raytrace', pspace=pspace, **self.OPTIONS)
                        b = c.clone().fit(rgb, method='minde-chroma', pspace=pspace, jnd=0, **self.OPTIONS)
                        self.assertTrue(a.in_gamut(rgb, tolerance=1e-6))
                        self.assertLess(a.delta_e(b, method='ok'), 0.02)

    def test_no_cusp(self):
        """Test that adaptive lightness is ignored if the gamut cannot be treated as an RGB gamut."""

        from coloraide.spaces import Space, Luminant
        from coloraide.channels import Channel

        class Box(Luminant, Space):
            """A bounded space that is not RGB and cannot be coerced to RGB."""

            BASE = 'oklab'
            NAME = 'test-box'
            SERIALIZE = ('--test-box',)
            CHANNELS = (
                Channel('l', 0.0, 1.0, bound=True),
                Channel('a', -0.1, 0.1, bound=True),
                Channel('b', -0.1, 0.1, bound=True)
            )
            WHITE = Color.CS_MAP['oklab'].WHITE

            def to_base(self, coords):
                """To Oklab."""

                return coords

            def from_base(self, coords):
                """From Oklab."""

                return coords

        class Custom(Color):
            """Custom color class."""

        Custom.register(Box())
        for method in ('raytrace', 'minde-chroma'):
            c = Custom('oklch', [0.8, 0.3, 40])
            self.assertColorEqual(
                c.clone().fit('test-box', method=method, **self.OPTIONS),
                c.clone().fit('test-box', method=method)
            )

    def test_unusable_cusp(self):
        """Test that adaptive lightness is ignored if the cusp is not between black and white."""

        # The cusp has a negative lightness in both of these cases
        for pspace, rgb, hue, color in (
            ('orgb', 'rec2020', 185, Color('orgb', [0.5, *alg.polar_to_rect(1.5, 185)])),
            ('oklch', 'aces2065-1', 240, Color('oklch', [0.5, 1, 240]))
        ):
            self.assertLess(find_cusp(Color, pspace, rgb, hue)[0], 0)
            self.assertFalse(color.in_gamut(rgb))
            for method in ('raytrace', 'minde-chroma'):
                with self.subTest(pspace=pspace, gamut=rgb, method=method):
                    self.assertColorEqual(
                        color.clone().fit(rgb, method=method, pspace=pspace, **self.OPTIONS),
                        color.clone().fit(rgb, method=method, pspace=pspace)
                    )
