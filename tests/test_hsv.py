"""Test HSV library."""
import unittest
from . import util
from coloraide import Color, NaN
from coloraide.everything import ColorAll
import pytest


class TestHSV(util.ColorAssertsPyTest):
    """Test HSV."""

    COLORS = [
        ('red', 'color(--hsv 0 1 1)'),
        ('orange', 'color(--hsv 38.824 1 1)'),
        ('yellow', 'color(--hsv 60 1 1)'),
        ('green', 'color(--hsv 120 1 0.50196)'),
        ('blue', 'color(--hsv 240 1 1)'),
        ('indigo', 'color(--hsv 274.62 1 0.5098)'),
        ('violet', 'color(--hsv 300 0.45378 0.93333)'),
        ('white', 'color(--hsv none 0 1)'),
        ('gray', 'color(--hsv none 0 0.50196)'),
        ('black', 'color(--hsv none 0 0)'),
        # Test color
        ('color(--hsv 270 0.3 0.5)', 'color(--hsv 270 0.3 0.5)'),
        ('color(--hsv 270 0.3 0.5 / 0.5)', 'color(--hsv 270 0.3 0.5 / 0.5)'),
        ('color(--hsv 180 50% 50% / 50%)', 'color(--hsv 180 0.5 0.5 / 0.5)'),
        ('color(--hsv none none none / none)', 'color(--hsv none none none / none)'),
        # Test percent ranges
        ('color(--hsv 0 0% 0%)', 'color(--hsv 0 0 none)'),
        ('color(--hsv 360 100% 100%)', 'color(--hsv 360 1 1 / 1)'),
        ('color(--hsv -360 -100% -100%)', 'color(--hsv -360 -1 -1 / 1)')
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        self.assertColorEqual(Color(color1).convert('hsv'), Color(color2))


class TestHSVSerialize(util.ColorAssertsPyTest):
    """Test HSV serialization."""

    COLORS = [
        # Test color
        ('color(--hsv 50 0.3 0.5 / 0.5)', {}, 'color(--hsv 50 0.3 0.5 / 0.5)'),
        # Test alpha
        ('color(--hsv 50 0.3 0.5)', {'alpha': True}, 'color(--hsv 50 0.3 0.5 / 1)'),
        ('color(--hsv 50 0.3 0.5 / 0.5)', {'alpha': False}, 'color(--hsv 50 0.3 0.5)'),
        # Test None
        ('color(--hsv 50 0.3 none)', {}, 'color(--hsv 50 0.3 0)'),
        ('color(--hsv 50 0.3 none)', {'none': True}, 'color(--hsv 50 0.3 none)'),
        # Test Fit (not bound)
        ('color(--hsv 50 1.1 0.5)', {}, 'color(--hsv 49.409 1 0.49682)'),
        ('color(--hsv 50 1.1 0.5)', {'fit': False}, 'color(--hsv 50 1.1 0.5)'),
        ('color(--hsv 180 -1 1)', {}, 'color(--hsv 0 0 1)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestMiscHSV(util.ColorAsserts, unittest.TestCase):
    """Test miscellaneous HSV cases."""

    def test_normalize_negative_saturation(self):
        """Test normalization of negative saturation."""

        self.assertColorEqual(
            Color('color(--hsv 180 -1 1)').normalize(),
            Color('color(--hsv 0 0.5 2)')
        )


class TestHSVProperties(util.ColorAsserts, unittest.TestCase):
    """Test HSV."""

    def test_names(self):
        """Test HSV-ish names."""

        c = Color('color(--hsv 120 50% 50% / 1)')
        self.assertEqual(c._space.names(), ('h', 's', 'v'))
        self.assertEqual(c._space.radial_name(), 's')
        self.assertEqual(c._space.hue_name(), 'h')
        self.assertEqual(c._space.lightness_name(), 'v')

    def test_hue(self):
        """Test `hue`."""

        c = Color('color(--hsv 120 50% 50% / 1)')
        self.assertEqual(c['hue'], 120)
        c['hue'] = 110
        self.assertEqual(c['hue'], 110)

    def test_saturation(self):
        """Test `saturation`."""

        c = Color('color(--hsv 120 50% 50% / 1)')
        self.assertEqual(c['saturation'], 0.5)
        c['saturation'] = 0.6
        self.assertEqual(c['saturation'], 0.6)

    def test_value(self):
        """Test `value`."""

        c = Color('color(--hsv 120 50% 50% / 1)')
        self.assertEqual(c['value'], 0.5)
        c['value'] = 0.4
        self.assertEqual(c['value'], 0.4)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(--hsv 120 50% 50% / 1)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)


class TestNull(util.ColorAsserts, unittest.TestCase):
    """Test Null cases."""

    def test_null_input(self):
        """Test null input."""

        c = Color('hsv', [NaN, 0.5, 0.75], 1)
        self.assertTrue(c.is_nan('hue'))

    def test_none_input(self):
        """Test `none` null."""

        c = Color('color(--hsv none 0% 0.75 / 1)')
        self.assertTrue(c.is_nan('hue'))

    def test_black_noise(self):
        """Test that floating point noise in black is not amplified into saturation."""

        for space in ('ryb', 'ryb-biased'):
            with self.subTest(space=space):
                self.assertColorEqual(
                    ColorAll('black').convert(space).convert('hsv'),
                    ColorAll('hsv', [NaN, 0, 0])
                )

    def test_null_normalization_min_sat(self):
        """Test minimum saturation."""

        c = Color('color(--hsv 270 0% 0.75 / 1)').normalize()
        self.assertTrue(c.is_nan('hue'))

    def test_to_hsl(self):
        """Test null from Lab conversion."""

        c1 = Color('color(--hsv 0 0% 50%)')
        c2 = c1.convert('hsl')
        self.assertColorEqual(c2, Color('hsl(0 0% 50%)'))
        self.assertTrue(c2.is_nan('hue'))

    def test_from_hsl(self):
        """Test null from Lab conversion."""

        c1 = Color('hsl(0 0% 50%)')
        c2 = c1.convert('hsv')
        self.assertColorEqual(c2, Color('color(--hsv 0 0% 50%)'))
        self.assertTrue(c2.is_nan('hue'))


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('hsv', [270, 0.5, 0]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, 0, 0.5]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, 0.0000001, 0.5]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, NaN, 0]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, 0.0, NaN]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, 0.5, 1]).is_achromatic(), False)
        self.assertEqual(Color('hsv', [270, NaN, 1]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, 0.5, NaN]).is_achromatic(), True)
        self.assertEqual(Color('hsv', [270, NaN, NaN]).is_achromatic(), True)
