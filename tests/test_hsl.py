"""Test HSL library."""
from coloraide import NaN
import unittest
from . import util
from coloraide import Color
from coloraide.everything import ColorAll
import pytest


class TestHSL(util.ColorAssertsPyTest):
    """Test HSL."""

    COLORS = [
        ('red', 'color(--hsl 0 1 0.5)'),
        ('orange', 'color(--hsl 38.824 1 0.5)'),
        ('yellow', 'color(--hsl 60 1 0.5)'),
        ('green', 'color(--hsl 120 1 0.25098)'),
        ('blue', 'color(--hsl 240 1 0.5)'),
        ('indigo', 'color(--hsl 274.62 1 0.2549)'),
        ('violet', 'color(--hsl 300 0.76056 0.72157)'),
        ('white', 'color(--hsl none 0 1)'),
        ('gray', 'color(--hsl none 0 0.50196)'),
        ('black', 'color(--hsl none 0 0)'),
        # Test legacy CSS
        ('hsl(270, 30%, 50%)', 'color(--hsl 270 0.3 0.5)'),
        ('hsl(270, 30%, 50%, 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsl(270, 30%, 50%, 50%)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsla(270, 30%, 50%)', 'color(--hsl 270 0.3 0.5)'),
        ('hsla(270, 30%, 50%, 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsla(270, 30%, 50%, 50%)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsl(none, 30%, 50%)', None),
        ('hsl(50%, 50%, 50%)', None),
        ('hsla(none, 30%, 50%)', None),
        ('hsla(50%, 50%, 50%)', None),
        ('hsl(50%, 50%)', None),
        ('hsl(270, 30, 50)', None),
        ('hsl(270, 30%, 50%, 3deg)', None),
        # Test CSS
        ('hsl(270 30% 50%)', 'color(--hsl 270 0.3 0.5)'),
        ('hsl(270 30% 50% / 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsl(270 30% 50% / 50%)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsl(none none none / none)', 'color(--hsl none none none / none)'),
        ('hsla(270 30% 50%)', 'color(--hsl 270 0.3 0.5)'),
        ('hsla(270 30% 50% / 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsla(270 30% 50% / 50%)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsla(none none none / none)', 'color(--hsl none none none / none)'),
        ('hsl(270 30 50)', 'color(--hsl 270 0.3 0.5)'),
        ('hsl(270 30% 50)', 'color(--hsl 270 0.3 0.5)'),
        ('hsla(270 30 50 / 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('hsl(50% 30 50)', None),
        ('hsl(1 2% / 0.5)', None),
        ('hsl(270 30deg 50)', None),
        ('hsl(270 30% 50% 30%)', None),
        ('hsl(270 30% 50% / 3deg)', None),
        # Test CSS color
        ('color(--hsl 270 0.3 0.5)', 'color(--hsl 270 0.3 0.5)'),
        ('color(--hsl 270 0.3 0.5 / 0.5)', 'color(--hsl 270 0.3 0.5 / 0.5)'),
        ('color(--hsl 180 50% 50% / 50%)', 'color(--hsl 180 0.5 0.5 / 0.5)'),
        ('color(--hsl none none none / none)', 'color(--hsl none none none / none)'),
        ('color(--hsl 30DEG 50% 50%)', 'color(--hsl 30 0.5 0.5)'),
        ('color(--HSL 30 50% 50%)', 'color(--hsl 30 0.5 0.5)'),
        # Test range
        ('color(--hsl 0 0% 0%)', 'color(--hsl 0 0 0)'),
        ('color(--hsl 360 100% 100%)', 'color(--hsl 360 1 1)'),
        ('color(--hsl -360 -100% -100%)', 'color(--hsl -360 -1 -1)'),
        # Test corner cases
        ('hsl(120deg.5% 50%)', 'color(--hsl 120 0.005 0.5)'),
        ('hsl(120deg100% 50%)', None),
        ('hsl(120deg-100% 50%)', None),
        ('hsl(120degnone 50%)', None)
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        if color2 is None:
            with pytest.raises(ValueError):
                Color(color1)
        else:
            self.assertColorEqual(Color(color1).convert('hsl'), Color(color2), color=True)


class TestHSLSerialize(util.ColorAssertsPyTest):
    """Test HSL serialization."""

    COLORS = [
        # Test hex no options
        ('hsl(270 30% 75%)', {}, 'hsl(270 30 75)'),
        # Test alpha
        ('hsl(270 30% 75% / 0.5)', {}, 'hsl(270 30 75 / 0.5)'),
        ('hsl(270 30% 75%)', {'alpha': True}, 'hsl(270 30 75 / 1)'),
        ('hsl(270 30% 75% / 0.5)', {'alpha': False}, 'hsl(270 30 75)'),
        # Test percent
        ('hsl(270 30% 75% / 50%)', {'percent': True}, 'hsl(270 30% 75% / 0.5)'),
        ('hsl(270 30% 75% / 50%)', {'percent': [False, True, False, True]}, 'hsl(270 30% 75 / 50%)'),
        # Test None
        ('hsl(none 30% 75%)', {}, 'hsl(0 30 75)'),
        ('hsl(none 30% 75%)', {'none': True}, 'hsl(none 30 75)'),
        # Test fit
        ('hsl(20 150% 75%)', {}, 'hsl(19.129 100 77.756)'),
        ('hsl(20 150% 75%)', {'fit': False}, 'hsl(20 150 75)'),
        # Test legacy
        ('hsl(270 30% 75%)', {'comma': True}, 'hsl(270, 30%, 75%)'),
        # Test legacy alpha
        ('hsl(270 30% 75% / 0.5)', {'comma': True}, 'hsla(270, 30%, 75%, 0.5)'),
        ('hsl(270 30% 75%)', {'comma': True, 'alpha': True}, 'hsla(270, 30%, 75%, 1)'),
        ('hsl(270 30% 75% / 0.5)', {'comma': True, 'alpha': False}, 'hsl(270, 30%, 75%)'),
        # Test legacy percent
        ('hsl(270 30% 75% / 50%)', {'comma': True, 'percent': False}, 'hsla(270, 30%, 75%, 0.5)'),
        ('hsl(270 30% 75% / 50%)', {'comma': True, 'percent': [False, False, False, True]}, 'hsla(270, 30%, 75%, 50%)'),
        # Test legacy None
        ('hsl(none 30% 75%)', {'comma': True}, 'hsl(0, 30%, 75%)'),
        ('hsl(none 30% 75%)', {'comma': True, 'none': True}, 'hsl(0, 30%, 75%)'),
        # Test color
        ('hsl(none 30% 75% / 0.5)', {'color': True}, 'color(--hsl 0 0.3 0.75 / 0.5)'),
        ('hsl(none 30% 75%)', {'color': True, 'none': True}, 'color(--hsl none 0.3 0.75)'),
        ('hsl(0 30% 75%)', {'color': True, 'alpha': True}, 'color(--hsl 0 0.3 0.75 / 1)'),
        ('hsl(0 30% 75% / 0.5)', {'color': True, 'alpha': False}, 'color(--hsl 0 0.3 0.75)'),
        # Test color ignores legacy
        ('hsl(270 30% 75%)', {'color': True, 'comma': True}, 'color(--hsl 270 0.3 0.75)'),
        ('hsl(270 30% 75%)', {'color': True, 'comma': True, 'percent': True}, 'color(--hsl 270 30% 75%)'),
        (
            'hsl(270 30% 75%)',
            {'color': True, 'comma': True, 'percent': [False, True, False]},
            'color(--hsl 270 30% 0.75)'
        ),
        # Test Fit
        ('color(--hsl 0 -1.1 0.3)', {'color': True}, 'color(--hsl 179.99 1 0.31468)'),
        ('color(--hsl 0 -1.1 0.3)', {'color': True, 'fit': False}, 'color(--hsl 0 -1.1 0.3)'),
        ('color(--hsl 180 -1 0.5)', {'color': True}, 'color(--hsl 0 1 0.5)'),
        # Test corner cases
        ('hsl(270deg -0.9%.9)', {'color': True, 'fit': False}, 'color(--hsl 270 -0.009 0.009)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestHSLProperties(util.ColorAsserts, unittest.TestCase):
    """Test HSL."""

    def test_names(self):
        """Test HSL-ish names."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c._space.names(), ('h', 's', 'l'))
        self.assertEqual(c._space.radial_name(), 's')
        self.assertEqual(c._space.hue_name(), 'h')
        self.assertEqual(c._space.lightness_name(), 'l')

    def test_indexes(self):
        """Test HSL-ish indexes."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c._space.indexes(), [0, 1, 2])
        self.assertEqual(c._space.lightness_index(), 2)

    def test_hue(self):
        """Test `hue`."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c['hue'], 120)
        c['hue'] = 110
        self.assertEqual(c['hue'], 110)

    def test_saturation(self):
        """Test `saturation`."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c['saturation'], 0.5)
        c['saturation'] = 0.6
        self.assertEqual(c['saturation'], 0.6)

    def test_lightness(self):
        """Test `lightness`."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c['lightness'], 0.9)
        c['lightness'] = 0.8
        self.assertEqual(c['lightness'], 0.8)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(--hsl 120 50% 90% / 1)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)


class TestNull(util.ColorAsserts, unittest.TestCase):
    """Test Null cases."""

    def test_null_input(self):
        """Test null input."""

        c = Color('hsl', [NaN, 0.5, 1], 1)
        self.assertTrue(c.is_nan('hue'))

    def test_none_input(self):
        """Test `none` null."""

        c = Color('hsl(none 0% 75% / 1)')
        self.assertTrue(c.is_nan('hue'))

    def test_null_normalization_min_sat(self):
        """Test minimum saturation."""

        c = Color('hsl(270 0% 75% / 1)').normalize()
        self.assertTrue(c.is_nan('hue'))

    def test_null_normalization_max_light(self):
        """Test maximum lightness."""

        c = Color('hsl(270 20% 100% / 1)').normalize()
        self.assertTrue(c.is_nan('hue'))

    def test_null_normalization_min_light(self):
        """Test minimum lightness."""

        c = Color('hsl(270 20% 0% / 1)').normalize()
        self.assertTrue(c.is_nan('hue'))

    def test_corner_case_null(self):
        """Test corner case that produces null."""

        c = Color('color(srgb -2 0 2)').convert('hsl')
        self.assertTrue(c.is_nan('hue'))

    def test_black_noise(self):
        """Test that floating point noise in black is not amplified into saturation."""

        for space in ('ryb', 'ryb-biased'):
            with self.subTest(space=space):
                self.assertColorEqual(
                    ColorAll('black').convert(space).convert('hsl'),
                    ColorAll('hsl', [NaN, 0, 0])
                )

    def test_white_noise(self):
        """Test that floating point noise in white is not amplified into saturation."""

        for space in ('lab', 'lch', 'oklab', 'oklch', 'jzazbz', 'xyz-d65', 'display-p3', 'rec2100-pq'):
            with self.subTest(space=space):
                c = Color('white').convert(space).convert('hsl')
                self.assertColorEqual(c, Color('hsl', [NaN, 0, 1]))
                self.assertTrue(c.in_gamut())
                self.assertColorEqual(
                    Color('white').convert(space).mix('red', space='hsl'),
                    Color('white').mix('red', space='hsl')
                )

    def test_near_white_saturation(self):
        """Test that actual colors that are close to white keep their saturation."""

        self.assertColorEqual(Color('color(srgb 1 0.9999 0.9999)').convert('hsl'), Color('hsl', [0, 1, 0.99995]))
        self.assertColorEqual(Color('#fffffe').convert('hsl'), Color('hsl', [60, 1, 0.99804]))


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('hsl', [270, 0.5, 0]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0.5, 1]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0, 0.5]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0.0000001, 0.5]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0.5, 0.9999999]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, NaN, 0]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, NaN, 1]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0.0, NaN]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, 0.5, NaN]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, NaN, 0.5]).is_achromatic(), True)
        self.assertEqual(Color('hsl', [270, NaN, NaN]).is_achromatic(), True)
