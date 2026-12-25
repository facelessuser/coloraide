"""Test Evenlch library."""
import math
import unittest
from . import util
from coloraide.everything import ColorAll as Color
from coloraide import NaN
import pytest


class TestEvenlch(util.ColorAssertsPyTest):
    """Test Evenlch."""

    COLORS = [
        ('red', 'color(--evenlch 0.53237 0.41892 32.287)'),
        ('orange', 'color(--evenlch 0.74934 0.35538 67.215)'),
        ('yellow', 'color(--evenlch 0.97139 0.38943 98.825)'),
        ('green', 'color(--evenlch 0.46228 0.3273 138.17)'),
        ('blue', 'color(--evenlch 0.32301 0.49084 259.71)'),
        ('indigo', 'color(--evenlch 0.2047 0.36365 286.87)'),
        ('violet', 'color(--evenlch 0.69695 0.34258 322.07)'),
        ('white', 'color(--evenlch 1 0 none)'),
        ('gray', 'color(--evenlch 0.53585 0 none)'),
        ('black', 'color(--evenlch 0 0 none)'),
        # Test color
        ('color(--evenlch 1.0 0.5 270)', 'color(--evenlch 1 0.5 270)'),
        ('color(--evenlch 1.0 0.5 270 / 0.5)', 'color(--evenlch 1 0.5 270 / 0.5)'),
        ('color(--evenlch 50% 50% 180 / 50%)', 'color(--evenlch 0.5 0.25 180 / 0.5)'),
        ('color(--evenlch none none none / none)', 'color(--evenlch none none none / none)'),
        # Test percent ranges
        ('color(--evenlch 0% 0% 0)', 'color(--evenlch 0 0 none)'),
        ('color(--evenlch 100% 100% 360)', 'color(--evenlch 1 0.5 360)'),
        ('color(--evenlch -100% -100% -360)', 'color(--evenlch -1 -0.5 -360)')
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        self.assertColorEqual(Color(color1).convert('evenlch'), Color(color2))


class TestEvenlchSerialize(util.ColorAssertsPyTest):
    """Test Evenlch serialization."""

    COLORS = [
        # Test color
        ('color(--evenlch 0.75 0.5 50 / 0.5)', {}, 'color(--evenlch 0.75 0.5 50 / 0.5)'),
        # Test alpha
        ('color(--evenlch 0.75 0.5 50)', {'alpha': True}, 'color(--evenlch 0.75 0.5 50 / 1)'),
        ('color(--evenlch 0.75 0.5 50 / 0.5)', {'alpha': False}, 'color(--evenlch 0.75 0.5 50)'),
        # Test None
        ('color(--evenlch none 0.5 50)', {}, 'color(--evenlch 0 0.5 50)'),
        ('color(--evenlch none 0.5 50)', {'none': True}, 'color(--evenlch none 0.5 50)'),
        # Test Fit (not bound)
        ('color(--evenlch 0.75 0.50 50)', {}, 'color(--evenlch 0.75 0.5 50)'),
        ('color(--evenlch 0.75 0.50 50)', {'fit': False}, 'color(--evenlch 0.75 0.5 50)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestEvenlchProperties(util.ColorAsserts, unittest.TestCase):
    """Test Evenlch."""

    def test_lightness(self):
        """Test `lightness`."""

        c = Color('color(--evenlch 90% 0.5 120 / 1)')
        self.assertEqual(c['lightness'], 0.9)
        c['lightness'] = 0.3
        self.assertEqual(c['lightness'], 0.3)

    def test_chroma(self):
        """Test `chroma`."""

        c = Color('color(--evenlch 90% 0.5 120 / 1)')
        self.assertEqual(c['chroma'], 0.5)
        c['chroma'] = 0.2
        self.assertEqual(c['chroma'], 0.2)

    def test_hue(self):
        """Test `hue`."""

        c = Color('color(--evenlch 90% 0.5 120 / 1)')
        self.assertEqual(c['hue'], 120)
        c['hue'] = 110
        self.assertEqual(c['hue'], 110)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(--evenlch 90% 0.5 120 / 1)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)


class TestNull(util.ColorAsserts, unittest.TestCase):
    """Test Null cases."""

    def test_null_input(self):
        """Test null input."""

        c = Color('evenlch', [0.75, 0.2, NaN], 1)
        self.assertTrue(c.is_nan('hue'))

    def test_none_input(self):
        """Test `none` null."""

        c = Color('color(--evenlch 0.75 0 none / 1)')
        self.assertTrue(c.is_nan('hue'))

    def test_near_zero_null(self):
        """
        Test very near zero null.

        This is a fix up to help give more sane hues
        when chroma is very close to zero.
        """

        c = Color('color(--evenlch 0.75 0.000000000009 120 / 1)').convert('evenlab').convert('evenlch')
        self.assertTrue(c.is_nan('hue'))

    def test_from_evenlab(self):
        """Test null from Evenlab conversion."""

        c1 = Color('color(--evenlab 90% 0 0)')
        c2 = c1.convert('evenlch')
        self.assertColorEqual(c2, Color('color(--evenlch 90% 0 0)'))
        self.assertTrue(c2.is_nan('hue'))

    def test_null_normalization_min_chroma(self):
        """Test minimum saturation."""

        c = Color('color(--evenlch 90% 0 120 / 1)').normalize()
        self.assertTrue(c.is_nan('hue'))

    def test_white_point(self):
        """Test that the white point matches the base Evenlab space."""

        self.assertEqual(Color('evenlch', []).white(), Color('evenlab', []).white())

    def test_achromatic_hue(self):
        """Test that all RGB-ish colors convert to Evenlch with a null hue."""

        for space in ('srgb', 'display-p3', 'rec2020', 'a98-rgb', 'prophoto-rgb'):
            for x in range(0, 256):
                color = Color('color({space} {num:f} {num:f} {num:f})'.format(space=space, num=x / 255))
                color2 = color.convert('evenlch')
                self.assertTrue(color2.is_nan('hue'))


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('evenlch', [0.3, 0, 270]).is_achromatic(), True)
        self.assertEqual(Color('evenlch', [0.3, 0.0000001, 270]).is_achromatic(), True)
        self.assertEqual(Color('evenlch', [NaN, 0.0000001, 270]).is_achromatic(), True)
        self.assertEqual(Color('evenlch', [0, NaN, 270]).is_achromatic(), True)
        self.assertEqual(Color('evenlch', [0, 0.4, 270]).is_achromatic(), False)
        self.assertEqual(Color('evenlch', [NaN, 0.1, 270]).is_achromatic(), False)
        self.assertEqual(Color('evenlch', [0.3, NaN, 270]).is_achromatic(), True)
        self.assertEqual(Color('evenlch', [NaN, NaN, 270]).is_achromatic(), True)


class TestEvenlchHue(util.ColorAsserts, unittest.TestCase):
    """Test the hue correction."""

    def test_hue_correction(self):
        """Test that hue is not just the angle in the a-b plane."""

        lab = Color('blue').convert('evenlab')
        angle = math.degrees(math.atan2(lab['b'], lab['a'])) % 360
        self.assertCompare(angle, 276.4753)
        self.assertCompare(Color('blue').convert('evenlch')['hue'], 259.71306)

    def test_round_trip(self):
        """Test that solving for the hue inverts the correction for all hues."""

        for l in (0.0, 0.25, 0.5, 0.75, 1.0):
            for c in (0.01, 0.25, 0.5):
                for h in range(0, 360, 5):
                    c1 = Color('evenlch', [l, c, h])
                    c2 = c1.convert('evenlab').convert('evenlch')
                    self.assertAlmostEqual(c1['l'], c2['l'], delta=1e-12)
                    self.assertAlmostEqual(c1['c'], c2['c'], delta=1e-12)
                    # Compare across the seam where 0 and 360 meet
                    self.assertAlmostEqual((c1['h'] - c2['h'] + 180) % 360 - 180, 0, delta=1e-9)

    def test_negative_chroma(self):
        """Test that negative chroma gives the same color whether or not it is normalized first."""

        for h in range(0, 360, 30):
            color = Color('evenlch', [0.5, -0.2, h])
            self.assertColorEqual(color.convert('evenlab'), color.clone().normalize().convert('evenlab'))
