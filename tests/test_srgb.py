"""Test sRGB library."""
import unittest
from . import util
from coloraide import Color, NaN
import pytest


class TestsRGB(util.ColorAssertsPyTest):
    """Test sRGB."""

    COLORS = [
        # Test general conversion
        ('red', 'color(srgb 1 0 0)'),
        ('orange', 'color(srgb 1 0.64706 0)'),
        ('yellow', 'color(srgb 1 1 0)'),
        ('green', 'color(srgb 0 0.50196 0)'),
        ('blue', 'color(srgb 0 0 1)'),
        ('indigo', 'color(srgb 0.29412 0 0.5098)'),
        ('violet', 'color(srgb 0.93333 0.5098 0.93333)'),
        ('white', 'color(srgb 1 1 1)'),
        ('gray', 'color(srgb 0.50196 0.50196 0.50196)'),
        ('black', 'color(srgb 0 0 0)'),
        # Test Hex
        ('#ee82ee', 'color(srgb 0.93333 0.5098 0.93333)'),
        ('#ee82ee80', 'color(srgb 0.93333 0.5098 0.93333 / 0.50196)'),
        ('#383', 'color(srgb 0.2 0.53333 0.2)'),
        ('#3838', 'color(srgb 0.2 0.53333 0.2 / 0.53333)'),
        # Test legacy CSS
        ('rgb(0, 128, 0)', 'color(srgb 0 0.50196 0)'),
        ('rgb(0%, 50%, 0%)', 'color(srgb 0 0.5 0)'),
        ('rgb(0, 128, 0, 0.5)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgb(0, 128, 0, 50%)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgba(0, 128, 0)', 'color(srgb 0 0.50196 0)'),
        ('rgba(0%, 50%, 0%)', 'color(srgb 0 0.5 0)'),
        ('rgba(0, 128, 0, 0.5)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgba(0, 128, 0, 50%)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgb(none, 128, 0)', None),
        ('rgb(50%, 128, 0)', None),
        ('rgba(none, 128, 0)', None),
        ('rgba(50%, 128, 0)', None),
        ('rgb(128, 0)', None),
        ('rgb(128, 0, 128,)', None),
        ('rgb(128, 0, 128, 0.5,)', None),
        ('rgb(128, 0, 128, 3deg)', None),
        ('rgb(128deg, 0, 128)', None),
        # Test CSS
        ('rgb(0 128 0)', 'color(srgb 0 0.50196 0)'),
        ('rgb(0% 50% 0%)', 'color(srgb 0 0.5 0)'),
        ('rgb(0 128 0 / 0.5)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgb(0 128 0 / 50%)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgb(none none none / none)', 'color(srgb none none none / none)'),
        ('rgba(0 128 0)', 'color(srgb 0 0.50196 0)'),
        ('rgba(0% 50% 0%)', 'color(srgb 0 0.5 0)'),
        ('rgba(0 128 0 / 0.5)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgba(0 128 0 / 50%)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('rgba(none none none / none)', 'color(srgb none none none / none)'),
        ('rgb(50% 128 0)', 'color(srgb 0.5 0.50196 0)'),
        ('rgba(50% 128 0)', 'color(srgb 0.5 0.50196 0)'),
        ('rgb(128 0)', None),
        ('rgb(1 2 / 0.5)', None),
        ('rgb(128 0 128 / 3deg)', None),
        ('rgb(128deg 0 128)', None),
        ('rgb(128 128 128 0.5)', None),
        # Test CSS color
        ('color(srgb 0 0.50196 0)', 'color(srgb 0 0.50196 0)'),
        ('color(srgb 0 0.50196 0 / 0.5)', 'color(srgb 0 0.50196 0 / 0.5)'),
        ('color(srgb 50% 50% 50% / 50%)', 'color(srgb 0.5 0.5 0.5 / 0.5)'),
        ('color(srgb none none none / none)', 'color(srgb none none none / none)'),
        ('color(sRGB 1 0 0)', 'color(srgb 1 0 0)'),
        ('color(srgb 1 0 0 / NONE)', 'color(srgb 1 0 0 / none)'),
        # Test range
        ('color(srgb 0% 0% 0%)', 'color(srgb 0 0 0)'),
        ('color(srgb 100% 100% 100%)', 'color(srgb 1 1 1)'),
        ('color(srgb -100% -100% -100%)', 'color(srgb -1 -1 -1)'),
        # Test corner cases
        ('color(srgb 0.5-0.3.8)', 'color(srgb 0.5 -0.3 0.8)'),
        ('rgb(50%none+20%)', 'color(srgb 0.5 none 0.2)'),
        ('rgb(1none 3)', None),
        ('rgb(none2 3)', None),
        ('rgb(none-2 3)', None),
        ('rgb(1 nonenone)', None),
        # Numbers should not be split to make them valid
        ('rgb(1e21e2 3)', None),
        ('color(srgb 1e-21e-2 0)', None),
        # Space after the identifier is optional if the value cannot be part of the identifier
        ('color(srgb.5 0 0)', 'color(srgb 0.5 0 0)'),
        ('color(srgb+1 0 0)', 'color(srgb 1 0 0)'),
        ('color(srgb-1 0 0)', None),
        ('color(srgb1 0 0)', None),
        ('color(srgbnone 0 0)', None),
        ('color(srgb/1 0 0)', None),
        ('color(srgb)', None),
        # Only CSS whitespace is allowed
        ('color(\tsrgb\n1\r\n0\f0 / 1 )', 'color(srgb 1 0 0)'),
        ('rgb(255\v0 0)', None),
        ('rgb(255\xa00 0)', None),
        ('rgb(\u2003255 0 0)', None),
        ('rgb(255\xa0, 0, 0)', None),
        ('rgb(255 0 0\xa0/ 1)', None),
        ('rgb(255 0 0\xa0)', None),
        ('color(srgb\xa01 0 0)', None)
    ]

    @pytest.mark.parametrize('color1,color2', COLORS)
    def test_colors(self, color1, color2):
        """Test colors."""

        if color2 is None:
            with pytest.raises(ValueError):
                Color(color1)
        else:
            self.assertColorEqual(Color(color1).convert('srgb'), Color(color2), color=True)

    @pytest.mark.parametrize('color', [
        'color(srgb 1deg 0 0)',
        'color(srgb 1 0 0 / 50deg)',
        'color(--hsl 50% 50% 50%)'
    ])
    def test_match_bad_units(self, color):
        """Test that matching a color with misplaced units fails instead of raising an exception."""

        assert Color.match(color) is None


class TestsRGBSerialize(util.ColorAssertsPyTest):
    """Test sRGB serialization."""

    COLORS = [
        # Test hex no options
        ('rgb(255 0 0)', {}, 'rgb(255 0 0)'),
        # Test CSS names
        ('rgb(255 0 0)', {'names': True}, 'red'),
        # Test hex
        ('rgb(255 0 0)', {'hex': True}, '#ff0000'),
        ('rgb(255 0 0)', {'hex': True, 'compress': True}, '#f00'),
        ('rgb(255 0 0 / 0.53333)', {'hex': True}, '#ff000088'),
        ('rgb(255 0 0 / 0.53333)', {'hex': True, 'compress': True}, '#f008'),
        ('rgb(255 0 0 / 0.53333)', {'hex': True, 'upper': True}, '#FF000088'),
        # Test alpha
        ('rgb(255 0 0 / 0.5)', {}, 'rgb(255 0 0 / 0.5)'),
        ('rgb(255 0 0)', {'alpha': True}, 'rgb(255 0 0 / 1)'),
        ('rgb(255 0 0 / 0.5)', {'alpha': False}, 'rgb(255 0 0)'),
        # Test percent
        ('rgb(255 0 0)', {'percent': True}, 'rgb(100% 0% 0%)'),
        ('rgb(255 0 0)', {'percent': True, 'alpha': True}, 'rgb(100% 0% 0% / 1)'),
        # Test None
        ('rgb(none 128 10)', {}, 'rgb(0 128 10)'),
        ('rgb(none 128 10)', {'none': True}, 'rgb(none 128 10)'),
        # Test fit
        ('rgb(260 0 0 )', {}, 'rgb(255 33.116 23.151)'),
        ('rgb(260 0 0 )', {'fit': False}, 'rgb(260 0 0)'),
        ('rgb(260 0 0 )', {'hex': True}, '#ff2117'),
        # Test legacy
        ('rgb(255 0 0)', {'comma': True}, 'rgb(255, 0, 0)'),
        # Legacy RGB requires uniform units, independent of alpha
        ('rgb(51 102 153)', {'comma': True, 'percent': [True]}, 'rgb(51, 102, 153)'),
        ('rgb(51 102 153)', {'comma': True, 'percent': [True, True, True]}, 'rgb(20%, 40%, 60%)'),
        (
            'rgb(51 102 153 / 0.5)',
            {'comma': True, 'percent': [False, True, True, True]},
            'rgba(51, 102, 153, 50%)'
        ),
        ('rgb(51 102 153)', {'percent': [True]}, 'rgb(20% 102 153)'),
        # Test legacy alpha
        ('rgb(255 0 0 / 0.5)', {'comma': True}, 'rgba(255, 0, 0, 0.5)'),
        ('rgb(255 0 0)', {'comma': True, 'alpha': True}, 'rgba(255, 0, 0, 1)'),
        ('rgb(255 0 0 / 0.5)', {'comma': True, 'alpha': False}, 'rgb(255, 0, 0)'),
        # Test legacy None
        ('rgb(none 128 10)', {'comma': True}, 'rgb(0, 128, 10)'),
        ('rgb(none 128 10)', {'comma': True, 'none': True}, 'rgb(0, 128, 10)'),
        # Test color
        ('rgb(none 255 25.5 / 0.5)', {'color': True}, 'color(srgb 0 1 0.1 / 0.5)'),
        ('rgb(none 255 25.5)', {'color': True, 'none': True}, 'color(srgb none 1 0.1)'),
        ('rgb(0 255 25.5)', {'color': True, 'alpha': True}, 'color(srgb 0 1 0.1 / 1)'),
        ('rgb(0 255 25.5 / 0.5)', {'color': True, 'alpha': False}, 'color(srgb 0 1 0.1)'),
        # Test Fit
        ('color(srgb 1.2 0.2 0)', {'color': True}, 'color(srgb 1 0.49075 0.40204)'),
        (
            'color(srgb 1.2 0.2 0)',
            {'color': True, 'fit': {'method': 'raytrace', 'pspace': 'lch-d65'}},
            'color(srgb 1 0.45963 0.31602)'
        ),
        ('color(srgb 1.2 0.2 0)', {'color': True, 'fit': False}, 'color(srgb 1.2 0.2 0)')
    ]

    @pytest.mark.parametrize('color1,options,color2', COLORS)
    def test_colors(self, color1, options, color2):
        """Test colors."""

        self.assertEqual(Color(color1).to_string(**options), color2)


class TestsRGBProperties(util.ColorAsserts, unittest.TestCase):
    """Test sRGB."""

    def test_red(self):
        """Test `red`."""

        c = Color('color(srgb 0.1 0.2 0.3 / 1)')
        self.assertEqual(c['red'], 0.1)
        c['red'] = 0.2
        self.assertEqual(c['red'], 0.2)

    def test_green(self):
        """Test `green`."""

        c = Color('color(srgb 0.1 0.2 0.3 / 1)')
        self.assertEqual(c['green'], 0.2)
        c['green'] = 0.1
        self.assertEqual(c['green'], 0.1)

    def test_blue(self):
        """Test `blue`."""

        c = Color('color(srgb 0.1 0.2 0.3 / 1)')
        self.assertEqual(c['blue'], 0.3)
        c['blue'] = 0.1
        self.assertEqual(c['blue'], 0.1)

    def test_alpha(self):
        """Test `alpha`."""

        c = Color('color(srgb 0.1 0.2 0.3 / 1)')
        self.assertEqual(c['alpha'], 1)
        c['alpha'] = 0.5
        self.assertEqual(c['alpha'], 0.5)


class TestsAchromatic(util.ColorAsserts, unittest.TestCase):
    """Test achromatic."""

    def test_achromatic(self):
        """Test when color is achromatic."""

        self.assertEqual(Color('srgb', [0.3, 0.3, 0.3]).is_achromatic(), True)
        self.assertEqual(Color('srgb', [0.3, 0.3, 0.30000001]).is_achromatic(), True)
        self.assertEqual(Color('srgb', [0.3, 0.4, 0.3]).is_achromatic(), False)
        self.assertEqual(Color('srgb', [0.3, 0.3, NaN]).is_achromatic(), False)
