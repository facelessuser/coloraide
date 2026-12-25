"""Test Evenlab Uniform."""
import unittest
from . import util
from coloraide.everything import ColorAll as Color, NaN
import pytest


class TestEvenlabUniform(util.ColorAssertsPyTest):
    """Test Evenlab Uniform."""

    COLORS = [
        ('red', 'color(--evenlab-uniform 62.674 54.519 36.207)'),
        ('orange', 'color(--evenlab-uniform 90.589 16.751 48.377)'),
        ('yellow', 'color(--evenlab-uniform 114.04 -15.34 51.254)'),
        ('green', 'color(--evenlab-uniform 53.22 -33.251 26.921)'),
        ('blue', 'color(--evenlab-uniform 34.925 8.0715 -63.293)'),
        ('indigo', 'color(--evenlab-uniform 20.668 24.03 -33.976)'),
        ('violet', 'color(--evenlab-uniform 84.197 34.516 -22.33)'),
        ('white', 'color(--evenlab-uniform 116.61 0 0)'),
        ('gray', 'color(--evenlab-uniform 63.142 0 0)'),
        ('black', 'color(--evenlab-uniform 0 0 0)'),
        # Test color
        ('color(--evenlab-uniform 0.5 0.1 -0.1)', 'color(--evenlab-uniform 0.5 0.1 -0.1)'),
        ('color(--evenlab-uniform 0.5 0.1 -0.1 / 0.5)', 'color(--evenlab-uniform 0.5 0.1 -0.1 / 0.5)'),
        ('color(--evenlab-uniform 50% 50% -50% / 50%)', 'color(--evenlab-uniform 58.307 32.5 -32.5 / 0.5)'),
        ('color(--evenlab-uniform none none none / none)', 'color(--evenlab-uniform none none none / none)'),
        # Test percent ranges
        ('color(--evenlab-uniform 0% 0% 0%)', 'color(--evenlab-uniform 0 0 0)'),
        ('color(--evenlab-uniform 100% 100% 100%)', 'color(--evenlab-uniform 116.61 65 65)'),
        ('color(--evenlab-uniform -100% -100% -100%)', 'color(--evenlab-uniform -116.61 -65 -65)')
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        self.assertColorEqual(Color(color1).convert('evenlab-uniform'), Color(color2))


class TestEvenlabUniformSerialize(util.ColorAssertsPyTest):
    """Test Evenlab Uniform serialization."""

    COLORS = [
        # Test color
        ('color(--evenlab-uniform 0.1 0.75 -0.1 / 0.5)', {}, 'color(--evenlab-uniform 0.1 0.75 -0.1 / 0.5)'),
        # Test alpha
        ('color(--evenlab-uniform 0.1 0.75 -0.1)', {'alpha': True}, 'color(--evenlab-uniform 0.1 0.75 -0.1 / 1)'),
        ('color(--evenlab-uniform 0.1 0.75 -0.1 / 0.5)', {'alpha': False}, 'color(--evenlab-uniform 0.1 0.75 -0.1)'),
        # Test None
        ('color(--evenlab-uniform none 0.75 -0.1)', {}, 'color(--evenlab-uniform 0 0.75 -0.1)'),
        ('color(--evenlab-uniform none 0.75 -0.1)', {'none': True}, 'color(--evenlab-uniform none 0.75 -0.1)'),
        # Test Fit (not bound)
        ('color(--evenlab-uniform 1.2 0.75 -0.1)', {}, 'color(--evenlab-uniform 1.2 0.75 -0.1)'),
        ('color(--evenlab-uniform 1.2 0.75 -0.1)', {'fit': False}, 'color(--evenlab-uniform 1.2 0.75 -0.1)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestEvenlabUniformProperties(util.ColorAsserts, unittest.TestCase):
    """Test Evenlab Uniform."""

    def test_l(self):
        """Test `l`."""

        c = Color('color(--evenlab-uniform -0.02 0.7 0.04)')
        self.assertEqual(c['l'], -0.02)
        c['l'] = 0.1
        self.assertEqual(c['l'], 0.1)

    def test_a(self):
        """Test `a`."""

        c = Color('color(--evenlab-uniform -0.02 0.7 0.04)')
        self.assertEqual(c['a'], 0.7)
        c['a'] = 0.2
        self.assertEqual(c['a'], 0.2)

    def test_b(self):
        """Test `b`."""

        c = Color('color(--evenlab-uniform -0.02 0.7 0.04)')
        self.assertEqual(c['b'], 0.04)
        c['b'] = 0.1
        self.assertEqual(c['b'], 0.1)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(--evenlab-uniform -0.02 0.7 0.04)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)

    def test_labish_names(self):
        """Test `labish_names`."""

        c = Color('color(--evenlab-uniform -0.02 0.7 0.03 / 1)')
        self.assertEqual(c._space.names(), ('l', 'a', 'b'))


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('evenlab-uniform', [0.3, 0, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [0.3, 0.0000001, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [NaN, 0.0000001, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [0, NaN, NaN]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [0, NaN, NaN]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [0, 0.1, -0.2]).is_achromatic(), False)
        self.assertEqual(Color('evenlab-uniform', [NaN, 0, -0.1]).is_achromatic(), False)
        self.assertEqual(Color('evenlab-uniform', [0.3, NaN, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab-uniform', [NaN, NaN, 0]).is_achromatic(), True)


class TestEvenlabUniformDistance(util.ColorAsserts, unittest.TestCase):
    """Test distance."""

    def test_distance(self):
        """Test that Euclidean distance between two grays is the difference in lightness."""

        self.assertCompare(Color('white').distance('black', space='evenlab-uniform'), 116.61369)
