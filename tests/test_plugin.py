"""Test plugins and general configuration."""
import unittest
from coloraide import Color
from coloraide import util as cutil
from . import util


class TestCustom(util.ColorAsserts, unittest.TestCase):
    """Test custom overrides and plugins."""

    def test_override_precision(self):
        """Test precision override."""

        class Color2(Color):
            """Color."""

            PRECISION = 3

        self.assertEqual(
            Color('color(srgb 0.1234567 0.1234567 0.1234567)').to_string(color=True),
            'color(srgb 0.12346 0.12346 0.12346)'
        )

        self.assertEqual(
            Color2('color(srgb 0.1234567 0.1234567 0.1234567)').to_string(color=True),
            'color(srgb 0.123 0.123 0.123)'
        )

    def test_override_fit(self):
        """Test fit override."""

        class Color2(Color):
            """Color."""

            FIT = "clip"

        self.assertEqual(
            Color('color(srgb 2 -1 0)').fit().to_string(),
            'rgb(255 161.97 173.92)'
        )

        self.assertEqual(
            Color2('color(srgb 2 -1 0)').fit().to_string(),
            'rgb(255 0 0)'
        )

    def test_override_interpolate(self):
        """Test interpolation override."""

        class Color2(Color):
            """Color."""

            INTERPOLATE = "lab"

        self.assertEqual(
            Color('red').mix('green').to_string(),
            Color('red').mix('green', space=cutil.DEF_INTERPOLATE).to_string()
        )
        self.assertEqual(
            Color2('red').mix('green').to_string(),
            Color2('red').mix('green', space='lab').to_string()
        )

    def test_override_harmony(self):
        """Test harmony override."""

        class Color2(Color):
            """Color."""

            HARMONY = "hsl"

        self.assertEqual(
            Color('red').harmony('complement'),
            Color('red').harmony('complement', space=Color.HARMONY)
        )
        self.assertEqual(
            Color2('red').harmony('complement'),
            Color2('red').harmony('complement', space='hsl')
        )

    def test_override_delta_e(self):
        """Test delta e override."""

        class Color2(Color):
            """Color."""

            DELTA_E = "2000"

        self.assertCompare(
            Color('red').delta_e("blue"),
            176.3085
        )

        self.assertCompare(
            Color2('red').delta_e("blue"),
            52.8782
        )

    def test_plugin_registration_space(self):
        """Test plugin registration of `Space`."""

        from coloraide.spaces import lab_d65

        expected = Color('red').convert('lab-d65').to_string()

        class Custom(Color):
            pass

        Custom.deregister('space:lab-d65')
        # Deregistration should have taken place
        with self.assertRaises(ValueError):
            Custom('red').convert('lab-d65')

        # But it should not affect the base class
        self.assertEqual(Color('red').convert('lab-d65').to_string(), expected)

        # Now it is registered again
        Custom.register(lab_d65.LabD65())
        self.assertEqual(Custom('red').convert('lab-d65').to_string(), expected)

    def test_incompatible_spaces(self):
        """
        Test two incompatible spaces.

        Just because a color space shares the same name, doesn't mean it is compatible.
        A color space must be of the exact same type to be considered compatible.
        """

        srgb = type(Color.CS_MAP['srgb'])

        class sRGB2(srgb):
            pass

        class Custom(Color):
            pass

        Custom.register(sRGB2(), overwrite=True)

        with self.assertRaises(ValueError):
            Color(Custom('red'))

    def test_color_function_space_name_case(self):
        """Test `color()` matches a registered space name with upper case letters in any case."""

        class MySpace(type(Color.CS_MAP['srgb'])):
            NAME = 'MySpace'
            SERIALIZE = ('MySpace',)

        class Custom(Color):
            pass

        Custom.register(MySpace())
        self.assertEqual(Custom('color(myspace 1 0 0)').space(), 'MySpace')

    def test_plugin_registration_delta_e(self):
        """Test plugin registration of `DeltaE`."""

        from coloraide.distance import delta_e_2000

        expected = Color('red').delta_e('green', method='2000')

        class Custom(Color):
            pass

        Custom.deregister('delta-e:2000')
        # Deregistration should have taken place
        with self.assertRaises(ValueError):
            Custom('red').delta_e('green', method='2000')

        # But it should not affect the base class
        self.assertEqual(Color('red').delta_e('green', method='2000'), expected)

        # Now it is registered again
        Custom.register(delta_e_2000.DE2000())
        self.assertEqual(Custom('red').delta_e('green', method='2000'), expected)

    def test_plugin_registration_fit(self):
        """Test plugin registration of `Fit`."""

        from coloraide.gamut import fit_lch_chroma

        expected = Color('color(srgb 110% 140% 20%)').fit(method='lch-chroma').to_string()

        class Custom(Color):
            pass

        Custom.deregister('fit:lch-chroma')
        # Deregistration should have taken place
        with self.assertRaises(ValueError):
            Custom('color(srgb 110% 140% 20%)').fit(method='lch-chroma')

        # But it should not affect the base class
        self.assertEqual(Color('color(srgb 110% 140% 20%)').fit(method='lch-chroma').to_string(), expected)

        # Now it is registered again
        Custom.register(fit_lch_chroma.LChChroma())
        self.assertEqual(Custom('color(srgb 110% 140% 20%)').fit(method='lch-chroma').to_string(), expected)

    def test_plugin_registration_gamut(self):
        """Test plugin registration of `Gamut`."""

        from coloraide.gamut import pointer

        expected = Color('color(srgb 110% 140% 20%)').fit('pointer-gamut').to_string()

        class Custom(Color):
            pass

        Custom.deregister('gamut:pointer-gamut')
        # Deregistration should have taken place
        with self.assertRaises(ValueError):
            Custom('color(srgb 110% 140% 20%)').fit('pointer-gamut')

        # But it should not affect the base class
        self.assertEqual(Color('color(srgb 110% 140% 20%)').fit('pointer-gamut').to_string(), expected)

        # Now it is registered again
        Custom.register(pointer.PointerGamut())
        self.assertEqual(Custom('color(srgb 110% 140% 20%)').fit('pointer-gamut').to_string(), expected)

    def test_plugin_registration_contrast(self):
        """Test plugin registration of `ColorContrast`."""

        from coloraide.contrast import wcag21

        expected = Color('red').contrast('blue', method='wcag21')

        class Custom(Color):
            pass

        Custom.deregister('contrast:wcag21')
        # Deregistration should have taken place
        with self.assertRaises(ValueError):
            Custom('red').contrast('blue', method='wcag21')

        # But it should not affect the base class
        self.assertEqual(Color('red').contrast('blue', method='wcag21'), expected)

        # Now it is registered again
        Custom.register(wcag21.WCAG21Contrast())
        self.assertEqual(Custom('red').contrast('blue', method='wcag21'), expected)

    def test_plugin_registration_cat(self):
        """Test plugin registration of `cat`."""

        from coloraide.cat import VonKries, WHITES

        expected = [0.42980066937825673, 0.21417803538899308, 0.01464563975730511]

        # Deregistration should have taken place
        class Custom(Color):
            pass

        c1 = Custom('red').convert('xyz-d65')

        # Register the plugin
        Custom.register(VonKries())
        self.assertEqual(
            Custom.chromatic_adaptation(
                WHITES['2deg']['D65'],
                WHITES['2deg']['D50'],
                c1[:-1],
                method='von-kries'
            ),
            expected
        )

        # But it should not affect the base class
        with self.assertRaises(ValueError):
            Color.chromatic_adaptation(
                WHITES['2deg']['D65'],
                WHITES['2deg']['D50'],
                c1[:-1],
                method='von-kries'
            )

        Custom.deregister('cat:von-kries')
        with self.assertRaises(ValueError):
            Custom.chromatic_adaptation(
                WHITES['2deg']['D65'],
                WHITES['2deg']['D50'],
                c1[:-1],
                method='von-kries'
            )

    def test_plugin_registration_filter(self):
        """Test plugin registration of `filter`."""

        from coloraide.filters.w3c_filter_effects import Sepia

        # Deregistration should have taken place
        class Custom(Color):
            pass

        Custom.deregister('filter:sepia')
        color = Color('red').filter('sepia')

        with self.assertRaises(ValueError):
            Custom('red').filter('sepia')

        # Now it is registered again
        Custom.register(Sepia())
        self.assertColorEqual(
            Custom('red').filter('sepia'),
            color
        )

    def test_plugin_registration_interpolate(self):
        """Test plugin registration of `interpolate`."""

        from coloraide.interpolate.bspline import BSpline

        # Deregistration should have taken place
        class Custom(Color):
            pass

        Custom.deregister('interpolate:bspline')
        color = Color('red').mix('blue', method='bspline')

        with self.assertRaises(ValueError):
            Custom('red').mix('blue', method='bspline')

        # Now it is registered again
        Custom.register(BSpline())
        self.assertColorEqual(
            Custom('red').mix('blue', method='bspline'),
            color
        )

    def test_plugin_registration_cct(self):
        """Test plugin registration of `cct`."""

        from coloraide.temperature.robertson_1968 import Robertson1968

        # Deregistration should have taken place
        class Custom(Color):
            pass

        Custom.deregister('cct:robertson-1968')
        color = Color.blackbody('srgb-linear', 5000, method='robertson-1968')

        with self.assertRaises(ValueError):
            Custom.blackbody('srgb-linear', 5000, method='robertson-1968')

        # Now it is registered again
        Custom.register(Robertson1968())
        self.assertColorEqual(
            Custom.blackbody('srgb-linear', 5000, method='robertson-1968'),
            color
        )

    def test_deregister_all_category(self):
        """Test deregistration of all plugins in a category."""

        class Custom(Color):
            pass

        Custom.deregister('fit:*')
        self.assertEqual(Custom.FIT_MAP, {})
        self.assertNotEqual(Custom.CS_MAP, {})

    def test_deregister_all(self):
        """Test deregistration of all plugins."""

        class Custom(Color):
            pass

        Custom.deregister('*')
        self.assertEqual(Custom.FIT_MAP, {})
        self.assertEqual(Custom.CS_MAP, {})
        self.assertEqual(Custom.DE_MAP, {})
        self.assertEqual(Custom.INTERPOLATE_MAP, {})
        self.assertEqual(Custom.FILTER_MAP, {})
        self.assertEqual(Custom.CAT_MAP, {})
        self.assertEqual(Custom.CONTRAST_MAP, {})
        self.assertEqual(Custom.CCT_MAP, {})

    def test_deregister_all_clears_conversion_cache(self):
        """Test conversion after deregistering all plugins."""

        class Custom(Color):
            pass

        color = Custom('red')
        color.convert('oklab')

        Custom.deregister('*')

        with self.assertRaisesRegex(ValueError, "'oklab' is not a valid color space"):
            color.convert('oklab', in_place=True)

    def test_failed_register_clears_conversion_cache(self):
        """Test that a replaced color space is used even if a later plugin in the list fails."""

        from coloraide.spaces.oklab.css import Oklab
        from coloraide.spaces.srgb.css import sRGB

        class CustomOklab(Oklab):
            def from_base(self, coords):
                return [0.1, 0.2, 0.3]

        class BadSpace(sRGB):
            NAME = 'pointer-gamut'

        class BadGamut(type(Color.GAMUT_MAP['pointer-gamut'])):
            NAME = 'srgb'

        for bad in (BadSpace(), BadGamut(), object()):
            with self.subTest(bad=type(bad).__name__):
                class Custom(Color):
                    pass

                Custom('red').convert('oklab')

                with self.assertRaises((ValueError, TypeError)):
                    Custom.register([CustomOklab(), bad], overwrite=True)

                self.assertEqual(Custom('red').convert('oklab')[:-1], [0.1, 0.2, 0.3])

    def test_failed_deregister_clears_conversion_cache(self):
        """Test that a removed color space is not used even if a later name in the list fails."""

        for bad in ('bad', 'bad:name', 'space:bad', 'fit:clip'):
            with self.subTest(bad=bad):
                class Custom(Color):
                    pass

                color = Custom('red')
                color.convert('oklab')

                with self.assertRaises(ValueError):
                    Custom.deregister(['space:oklab', bad])

                with self.assertRaisesRegex(ValueError, "'oklab' is not a valid color space"):
                    color.convert('oklab', in_place=True)

    def test_reserved_registration_fit(self):
        """Test override registration of reserved fit method."""

        from coloraide.gamut import Fit

        class Custom(Color):
            pass

        class CustomFit(Fit):
            NAME = 'clip'

            def fit(self, color, space, **kwargs):
                return [0, 0, 0]

        with self.assertRaises(ValueError):
            Custom.register(CustomFit(), overwrite=True)

    def test_reserved_registration_fit_message(self):
        """Test that the reserved fit method error message includes the name."""

        from coloraide.gamut import Fit

        class Custom(Color):
            pass

        class CustomFit(Fit):
            NAME = 'clip'

            def fit(self, color, space, **kwargs):
                return [0, 0, 0]

        with self.assertRaisesRegex(ValueError, "^'clip' is a reserved name"):
            Custom.register(CustomFit(), overwrite=True)

    def test_reserved_gamut_name_registration(self):
        """Test override registration of reserved fit method."""

        from coloraide.spaces import Space

        class Custom(Color):
            pass

        class CustomSpace(Space):
            NAME = 'pointer-gamut'

            def to_base(self, coords):
                """To base color."""

                return coords

            def from_base(self, coords):
                """From base color."""

                return coords

        with self.assertRaises(ValueError):
            Custom.register(CustomSpace(), overwrite=True)

    def test_reserved_space_name_registration(self):
        """Test override registration of reserved fit method."""

        from coloraide.gamut import Gamut

        class Custom(Color):
            pass

        class CustomGamut(Gamut):
            NAME = 'xyz-d65'

            def in_gamut(self, color, tolerance, **kwargs):
                """Check if in gamut."""

                return True

            def fit(self, color, **kwargs):
                """Check if in gamut."""

        with self.assertRaises(ValueError):
            Custom.register(CustomGamut(), overwrite=True)

    def test_bad_registration_type(self):
        """Test bad registration type."""

        class Custom(Color):
            pass

        class BadClass:
            pass

        with self.assertRaises(TypeError):
            Custom.register(BadClass())

    def test_bad_registration_star(self):
        """Test bad registration type."""

        from coloraide.distance import DeltaE

        class Custom(Color):
            pass

        class CustomDE(DeltaE):
            NAME = '*'

            def distance(self, color, sample, **kwargs):
                return 0

        with self.assertRaises(ValueError):
            Custom.register(CustomDE())

    def test_bad_registration_exists(self):
        """Test bad registration of plugin that exists."""

        from coloraide.spaces.lab_d65 import LabD65

        class Custom(Color):
            pass

        with self.assertRaises(ValueError):
            Custom.register(LabD65())

        Custom.register(LabD65(), overwrite=True)

    def test_silent_registration_exists(self):
        """Test silent handling of already registered plugin."""

        from coloraide.spaces.jzazbz import Jzazbz

        class Custom(Color):
            pass

        Custom.register(Jzazbz(), silent=True)

    def test_bad_deregister_category(self):
        """Test bad deregistration category."""

        class Custom(Color):
            pass

        with self.assertRaises(ValueError):
            Custom.deregister('bad:srgb')

    def test_bad_deregister_plugin(self):
        """Test bad deregistration category."""

        class Custom(Color):
            pass

        with self.assertRaises(ValueError):
            Custom.deregister('space:bad')

    def test_reserved_deregistration_fit(self):
        """Test deregistration of reserved fit method."""

        class Custom(Color):
            pass

        with self.assertRaises(ValueError):
            Custom.deregister('fit:clip')

    def test_silent_deregister_not_exists(self):
        """Test if a non-existing plugin is removed from a proper category, that silent will cause no error."""

        class Custom(Color):
            pass

        Custom.deregister('space:bad', silent=True)
