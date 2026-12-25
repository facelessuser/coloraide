"""Test Evenlab."""
import unittest
from . import util
from coloraide.everything import ColorAll as Color, NaN
import pytest


class TestEvenlab(util.ColorAssertsPyTest):
    """Test Evenlab."""

    COLORS = [
        ('red', 'color(--evenlab 0.53237 0.33574 0.25053)'),
        ('orange', 'color(--evenlab 0.74934 0.10466 0.33962)'),
        ('yellow', 'color(--evenlab 0.97139 -0.10024 0.37631)'),
        ('green', 'color(--evenlab 0.46228 -0.24211 0.22025)'),
        ('blue', 'color(--evenlab 0.32301 0.05535 -0.48771)'),
        ('indigo', 'color(--evenlab 0.2047 0.19372 -0.30776)'),
        ('violet', 'color(--evenlab 0.69695 0.27711 -0.20143)'),
        ('white', 'color(--evenlab 1 0 0)'),
        ('gray', 'color(--evenlab 0.53585 0 0)'),
        ('black', 'color(--evenlab 0 0 0)'),
        # Test color
        ('color(--evenlab 0.5 0.1 -0.1)', 'color(--evenlab 0.5 0.1 -0.1)'),
        ('color(--evenlab 0.5 0.1 -0.1 / 0.5)', 'color(--evenlab 0.5 0.1 -0.1 / 0.5)'),
        ('color(--evenlab 50% 50% -50% / 50%)', 'color(--evenlab 0.5 0.25 -0.25 / 0.5)'),
        ('color(--evenlab none none none / none)', 'color(--evenlab none none none / none)'),
        # Test percent ranges
        ('color(--evenlab 0% 0% 0%)', 'color(--evenlab 0 0 0)'),
        ('color(--evenlab 100% 100% 100%)', 'color(--evenlab 1 0.5 0.5)'),
        ('color(--evenlab -100% -100% -100%)', 'color(--evenlab -1 -0.5 -0.5)')
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        self.assertColorEqual(Color(color1).convert('evenlab'), Color(color2))


class TestEvenlabSerialize(util.ColorAssertsPyTest):
    """Test Evenlab serialization."""

    COLORS = [
        # Test color
        ('color(--evenlab 0.1 0.75 -0.1 / 0.5)', {}, 'color(--evenlab 0.1 0.75 -0.1 / 0.5)'),
        # Test alpha
        ('color(--evenlab 0.1 0.75 -0.1)', {'alpha': True}, 'color(--evenlab 0.1 0.75 -0.1 / 1)'),
        ('color(--evenlab 0.1 0.75 -0.1 / 0.5)', {'alpha': False}, 'color(--evenlab 0.1 0.75 -0.1)'),
        # Test None
        ('color(--evenlab none 0.75 -0.1)', {}, 'color(--evenlab 0 0.75 -0.1)'),
        ('color(--evenlab none 0.75 -0.1)', {'none': True}, 'color(--evenlab none 0.75 -0.1)'),
        # Test Fit (not bound)
        ('color(--evenlab 1.2 0.75 -0.1)', {}, 'color(--evenlab 1.2 0.75 -0.1)'),
        ('color(--evenlab 1.2 0.75 -0.1)', {'fit': False}, 'color(--evenlab 1.2 0.75 -0.1)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestEvenlabProperties(util.ColorAsserts, unittest.TestCase):
    """Test Evenlab."""

    def test_l(self):
        """Test `l`."""

        c = Color('color(--evenlab -0.02 0.7 0.04)')
        self.assertEqual(c['l'], -0.02)
        c['l'] = 0.1
        self.assertEqual(c['l'], 0.1)

    def test_a(self):
        """Test `a`."""

        c = Color('color(--evenlab -0.02 0.7 0.04)')
        self.assertEqual(c['a'], 0.7)
        c['a'] = 0.2
        self.assertEqual(c['a'], 0.2)

    def test_b(self):
        """Test `b`."""

        c = Color('color(--evenlab -0.02 0.7 0.04)')
        self.assertEqual(c['b'], 0.04)
        c['b'] = 0.1
        self.assertEqual(c['b'], 0.1)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(--evenlab -0.02 0.7 0.04)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)

    def test_labish_names(self):
        """Test `labish_names`."""

        c = Color('color(--evenlab -0.02 0.7 0.03 / 1)')
        self.assertEqual(c._space.names(), ('l', 'a', 'b'))


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('evenlab', [0.3, 0, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [0.3, 0.0000001, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [NaN, 0.0000001, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [0, NaN, NaN]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [0, NaN, NaN]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [0, 0.1, -0.2]).is_achromatic(), False)
        self.assertEqual(Color('evenlab', [NaN, 0, -0.1]).is_achromatic(), False)
        self.assertEqual(Color('evenlab', [0.3, NaN, 0]).is_achromatic(), True)
        self.assertEqual(Color('evenlab', [NaN, NaN, 0]).is_achromatic(), True)


class TestEvenlabWhite(util.ColorAsserts, unittest.TestCase):
    """Test white precision."""

    def test_white(self):
        """Test that white resolves to `[1, 0, 0]` within 64 bit precision, not just the 10 digits Evenlab documents."""

        for a, b in zip(Color('srgb-linear', [1, 1, 1]).convert('evenlab').coords(), [1, 0, 0]):
            self.assertAlmostEqual(a, b, delta=1e-14)

        for a, b in zip(Color('evenlab', [1, 0, 0]).convert('srgb-linear').coords(), [1, 1, 1]):
            self.assertAlmostEqual(a, b, delta=1e-14)

    def test_lightness(self):
        """Test that lightness is the same as CIELab D65's lightness, just scaled."""

        for name in ('red', 'green', 'blue', 'orange', '#010101'):
            self.assertAlmostEqual(
                Color(name).convert('evenlab')['l'],
                Color(name).convert('lab-d65')['l'] / 100,
                delta=1e-14
            )
