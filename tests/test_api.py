"""Test miscellaneous API features."""
import unittest
from copy import copy
from coloraide import Color, NaN
from coloraide.channels import ANGLE_DEG, ANGLE_GRAD, ANGLE_RAD, ANGLE_TURN, Channel, FLG_ANGLE
from coloraide.everything import ColorAll
from coloraide.spaces.hsl import HSL
from . import util
import math
import pytest


class TestMisc(util.ColorAsserts, unittest.TestCase):
    """Test miscellaneous API features."""

    def test_precision_cases(self):
        """Test some precision cases."""

        self.assertEqual(
            Color('srgb', [0.000000000123] * 3).to_string(color=True, precision=11),
            'color(srgb 0.00000000012 0.00000000012 0.00000000012)'
        )

    def test_coord_precision(self):
        """Test coordinate precision."""

        self.assertEqual(Color('purple').coords(precision=3), [0.502, 0.0, 0.502])

    def test_alpha_precision(self):
        """Test coordinate precision."""

        self.assertEqual(Color('purple').set('alpha', 0.751).alpha(precision=1), 0.8)

    def test_alpha_precision_zero(self):
        """Test that a precision of zero rounds alpha to an integer, just like the other coordinates."""

        c = Color('purple').set('alpha', 0.75)
        self.assertEqual(c.coords(precision=0), [1.0, 0.0, 1.0])
        self.assertEqual(c.alpha(precision=0), 1.0)
        self.assertEqual(c.to_dict(precision=0)['alpha'], 1.0)
        self.assertEqual(c.to_dict(precision=[0, 0, 0, 2])['alpha'], 0.75)

    def test_get_precision(self):
        """Test get precision."""

        c1 = Color('purple').set('alpha', 0.7512).convert('lab')
        coords = [c1.get(str(i), precision=3) for i in range(4)]
        self.assertEqual(coords, [29.7, 56.1, -36.3, 0.751])

        coords = [c1.get(str(i), precision=2, rounding="decimal") for i in range(4)]
        self.assertEqual(coords, [29.69, 56.11, -36.29, 0.75])

        coords = [c1.get(str(i), precision=2, rounding='sigfig') for i in range(4)]
        self.assertEqual(coords, [30.0, 56.0, -36.0, 0.75])

        coords = c1.get(['0', '1', '2', '3'], precision=[0, 0, 0, 2])
        self.assertEqual(coords, [30.0, 56.0, -36.0, 0.75])

        coords = c1.get(['0', '1', '2', '3'], precision=[2, 2, 2, 3], rounding='decimal')
        self.assertEqual(coords, [29.69, 56.11, -36.29, 0.751])

    def test_get_precision_short_sequence(self):
        """Test that `get()` falls back to default precision for omitted indices in a precision sequence."""

        c1 = Color('purple').set('alpha', 0.751234).convert('lab')
        self.assertEqual(c1.get('0', precision=[]), c1.get('0', precision=c1.PRECISION))
        self.assertEqual(c1.get(['0', '1', '2', '3'], precision=[0, 0, 0]), [30.0, 56.0, -36.0, 0.75123])
        self.assertEqual(c1.get(['0', '1', '2'], precision=[2]), c1.coords(precision=[2]))

        class CustomColor(Color):
            PRECISION = 3

        c2 = CustomColor('purple').set('alpha', 0.751234).convert('lab')
        self.assertEqual(c2.get('0', precision=[]), 29.7)
        self.assertEqual(c2.get(['0', '3'], precision=[0]), [30.0, 0.751])

    def test_to_string_alpha_precision(self):
        """Test control of alpha precision."""

        self.assertEqual(
            Color('purple').convert('lab').set('alpha', 0.5234).to_string(precision=3),
            'lab(29.7 56.1 -36.3 / 0.523)'
        )

        self.assertEqual(
            Color('purple').convert('lab').set('alpha', 0.5234).to_string(precision=[0, 0, 0, 3]),
            'lab(30 56 -36 / 0.523)'
        )

    def test_to_string_angle(self):
        """Test string output with user specified angle."""

        self.assertEqual(
            Color('purple').convert('hsl').to_string(),
            'hsl(300 100 25.098)'
        )

        self.assertEqual(
            Color('purple').convert('hsl').to_string(angle='rad'),
            'hsl(5.236rad 100 25.098)'
        )

    def test_to_string_angle_none(self):
        """Test that an undefined hue is output as `none` with no angle unit."""

        self.assertEqual(
            Color('hsl(none 50% 50%)').to_string(none=True, angle='rad'),
            'hsl(none 50 50)'
        )

        self.assertEqual(
            Color('hsl(none 50% 50%)').to_string(none=True, angle='grad'),
            'hsl(none 50 50)'
        )

        self.assertEqual(
            Color('oklch(0.5 0.1 none)').to_string(none=True, angle='turn'),
            'oklch(0.5 0.1 none)'
        )

        self.assertEqual(
            Color('oklch(0.5 0.1 none)').to_string(none=True, angle='turn', color=True),
            'color(--oklch 0.5 0.1 none)'
        )

    def test_to_string_bad_value(self):
        """Test that serializing infinity fails."""

        with self.assertRaises(ValueError):
            Color('srgb', [float('inf')] * 3).to_string(fit=False)

    def test_to_string_no_modify(self):
        """Test that serializing an out of gamut color does not alter the color."""

        for kwargs in (
            {},
            {'hex': True},
            {'hex': True, 'fit': False},
            {'comma': True},
            {'percent': True},
            {'names': True},
            {'color': True},
            {'fit': 'clip'},
            {'fit': {'method': 'oklch-chroma'}},
            {'fit': False}
        ):
            with self.subTest(kwargs=kwargs):
                color = Color('srgb', [-0.2, 0.6, 0.1], 0.5)
                color.to_string(**kwargs)
                self.assertEqual(color[:], [-0.2, 0.6, 0.1, 0.5])

        color = Color('srgb', [-0.2, 0.6, 0.1], 0.5)
        color.serialize(fit=True)
        self.assertEqual(color[:], [-0.2, 0.6, 0.1, 0.5])

    def test_to_string_no_modify_cylindrical(self):
        """Test that serializing does not alter the hue of a color."""

        color = Color('hsl', [400, 1.2, 0.5])
        self.assertEqual(color.to_string(fit='clip'), 'hsl(40 100 50)')
        self.assertEqual(color[:], [400, 1.2, 0.5, 1.0])

    def test_max_precision(self):
        """Test max precision."""

        self.assertEqual(
            Color('purple').convert('lab').to_string(precision=-1),
            'lab(29.691524241522878 56.111666988711342 -36.292665410325654)'
        )

    def test_percent_bool_list(self):
        """Test percent boolean list."""

        self.assertEqual(
            Color('purple').convert('lab').set('alpha', 0.5).to_string(percent=[True, False, False, True]),
            'lab(29.692% 56.112 -36.293 / 50%)'
        )

    def test_percent_bool_list_implied_false(self):
        """Test percent boolean list with implied `False` values."""

        self.assertEqual(
            Color('purple').convert('lab').set('alpha', 0.5).to_string(percent=[True]),
            'lab(29.692% 56.112 -36.293 / 0.5)'
        )

    def test_repr(self):
        """Test string representation."""

        self.assertEqual(str(Color('red')), 'color(srgb 1 0 0 / 1)')

    def test_repr_percent(self):
        """Test string percent representation."""

        self.assertEqual(str(Color('white').convert('lab')), 'color(--lab 100 0 0 / 1)')

    def test_repr_angle_units(self):
        """Test that the representation of each angle unit can be read back in."""

        for unit, postfix in ((ANGLE_DEG, 'deg'), (ANGLE_RAD, 'rad'), (ANGLE_GRAD, 'grad'), (ANGLE_TURN, 'turn')):

            class AngleHSL(HSL):
                """HSL with a hue in a specific unit."""

                NAME = 'angle-hsl'
                SERIALIZE = ('--angle-hsl',)
                CHANNELS = (
                    Channel('h', flags=FLG_ANGLE, angle=unit),
                    Channel('s', 0.0, 1.0),
                    Channel('l', 0.0, 1.0)
                )

            class Custom(Color):
                """Custom color."""

            Custom.register(AngleHSL())

            c = Custom('angle-hsl', [0.5, 1, 0.5])
            self.assertEqual(str(c), f'color(--angle-hsl 0.5{postfix} 1 0.5 / 1)')
            self.assertEqual(Custom(str(c))[:], c[:])

    def test_color_indexing(self):
        """Test color indexing."""

        c1 = Color('red')
        self.assertEqual(len(c1), 4)
        self.assertEqual(c1[0], 1)
        self.assertEqual(c1[:], [1, 0, 0, 1])
        c1[2] = 1
        self.assertEqual(c1[2], 1)
        c2 = Color('blue')
        c1[:] = c2[:]
        self.assertColorEqual(c1, c2)

    def test_none(self):
        """Test none."""

        c = Color('color(srgb 1 none 1)')
        self.assertEqual(c[:-1:2], [1, 1])
        self.assertTrue(c.is_nan('green'))
        self.assertTrue(Color('color(srgb 1 1 1 / none)').is_nan('alpha'))

    def test_percent_none(self):
        """Test none for percents."""

        c = Color('color(--lch none 0 none)')
        self.assertEqual(c[1], 0)
        self.assertTrue(c.is_nan('l') and c.is_nan('h'))
        c = Color('hsl(30 none none)')
        self.assertEqual(c[0], 30)
        self.assertTrue(c.is_nan('s') and c.is_nan('l'))

    def test_normalize(self):
        """
        Test normalize.

        Should do nothing on a non-hue color.
        """

        self.assertColorEqual(Color('white').normalize(), Color('white'))
        self.assertColorNotEqual(Color('hsl(270 0% 50%)').normalize(), Color('hsl(270 0% 50%)'))

    def test_normalize_tiny_negative_hue(self):
        """Test that normalizing a very small negative hue never leaves the hue at 360."""

        for name, cs in ColorAll.CS_MAP.items():
            if not cs.is_polar():
                continue
            hue = cs.hue_index()
            mx = cs.channels[hue].high
            coords = [0.5] * 3
            coords[hue] = -1e-17
            c = ColorAll(name, coords).normalize(nans=False)
            self.assertTrue(0.0 <= c[hue] < mx, f"{name} hue is {c[hue]}")

    def test_msh_tiny_negative_hue(self):
        """Test that Msh, which uses radians, never produces a hue of a full turn."""

        from coloraide.spaces.msh import lab_to_msh

        self.assertEqual(lab_to_msh([50.0, 1.0, -1e-17])[2], 0.0)

    def test_color_dict(self):
        """Color dictionaries."""

        c1 = Color('red')
        d = c1.to_dict()
        c2 = Color(d)

        self.assertEqual(c1, c2)

    def test_color_dict_precision(self):
        """Color dictionary precision."""

        c1 = Color('purple').set('alpha', 0.7512).convert('lab')
        d = c1.to_dict(precision=3)

        self.assertEqual(d, {'space': 'lab', 'coords': [29.7, 56.1, -36.3], 'alpha': 0.751})

        d = c1.to_dict(precision=2, rounding="decimal")
        self.assertEqual(d, {'alpha': 0.75, 'coords': [29.69, 56.11, -36.29], 'space': 'lab'})

        d2 = c1.to_dict(precision=[0, 0, 0, 2])
        self.assertEqual(d2, {'space': 'lab', 'coords': [30.0, 56.0, -36.0], 'alpha': 0.75})

        d = c1.to_dict(precision=[2, 2, 2, 3], rounding='decimal')
        self.assertEqual(d, {'alpha': 0.751, 'coords': [29.69, 56.11, -36.29], 'space': 'lab'})

    def test_context_manager(self):
        """Test access by context manager."""

        color = Color("orange")
        a = color.clone()
        with a.within('hsl') as c:
            c['lightness'] = 0.80
            c['hue'] = 0.2
        b = color.clone().set({'hsl.lightness': 0.80, 'hsl.hue': 0.2})
        self.assertColorEqual(a, b)

    def test_context_manager_no_normalize(self):
        """Test access by context manager."""

        color = Color("gray")
        a = color.clone()
        with a.within('hsl') as c:
            self.assertTrue(math.isnan(c['hue']))

        b = color.clone()
        with b.within('hsl', norm=False) as c:
            self.assertTrue(not math.isnan(c['hue']))

    def test_dict_input(self):
        """Test dictionary inputs."""

        c1 = Color('srgb', [1, 0, 1], 0.5)
        c2 = Color({'space': 'srgb', 'coords': [1, 0, 1], 'alpha': 0.5})
        c3 = Color({'space': 'srgb', 'coords': [1, 0, 1], 'alpha': 0.5})
        self.assertColorEqual(c1, c2)
        self.assertColorEqual(c1, c3)

    def test_white(self):
        """Test white."""

        self.assertEqual(Color('red').white(), [0.9504559270516716, 1, 1.0890577507598784])

    def test_less_input(self):
        """Test when not enough color channels are provided."""

        with self.assertRaises(ValueError):
            Color('color(srgb 1)')

    def test_non_ident(self):
        """Test color when its missing the identifier."""

        with self.assertRaises(ValueError):
            Color('color(1 1 1 / 0.5)')

    def test_missing_alpha(self):
        """Test missing alpha after slash."""

        with self.assertRaises(ValueError):
            Color('color(srgb 1 1 1 /)')

    def test_bad_color_channel_type(self):
        """Test bad color channel type."""

        with self.assertRaises(ValueError):
            Color('color(srgb 1deg 1 1)')

    def test_missing_end(self):
        """Test missing function end."""

        with self.assertRaises(ValueError):
            Color('color(srgb 1 1 1')

    def test_less_raw_input(self):
        """Test when not enough color channels are provided via raw input."""

        self.assertEqual(Color("srgb", [1]), Color("srgb", [1, NaN, NaN]))

    def test_too_many_input(self):
        """Test when too many color channels are provided."""

        with self.assertRaises(ValueError):
            Color("color(srgb 1 0 0 0 / 1)")

    def test_too_many_raw_input(self):
        """Test when too many color channels are provided via raw input."""

        with self.assertRaises(AttributeError):
            Color("srgb", [1, 0, 0, 0])

    def test_bad_input(self):
        """Test bad input."""

        with self.assertRaises(TypeError):
            Color(3)

    def test_bad_sytnax_input(self):
        """Test bad string syntax input."""

        with self.assertRaises(ValueError):
            Color("nope")

        with self.assertRaises(ValueError):
            Color("nope", [0, 0, 0])

    def test_bad_class(self):
        """Test bad class."""

        c = ColorAll('hunter-lab', [0, 0, 0])
        with self.assertRaises(ValueError):
            Color(c)

    def test_bad_data_input(self):
        """Test bad data input."""

        with self.assertRaises(ValueError):
            Color("srgb")

    def test_missing_values(self):
        """Test missing values."""

        with self.assertRaises(ValueError):
            Color('color(srgb)')

    def test_missing_inputs(self):
        """Test missing inputs."""

        coords = Color("srgb", [])[:-1]
        for c in coords:
            self.assertTrue(math.isnan(c))

    def test_new(self):
        """Test new."""

        c1 = Color('purple')
        c2 = c1.new('purple')
        self.assertEqual(c1, c2)

    def test_clone(self):
        """Test clone."""

        c1 = Color('purple')
        c2 = c1.clone()
        self.assertEqual(c1, c2)

        # Changing the clone should not affect the original
        c2['red'] = 1
        c2['alpha'] = 0.5
        self.assertEqual(c1, Color('purple'))

    def test_copy(self):
        """Test that a shallow copy is a clone."""

        original = Color('blue')
        copied = copy(original)
        self.assertEqual(copied, original)
        copied.convert('hsl', in_place=True)
        copied['hue'] = 0
        self.assertEqual(original, Color('blue'))

    def test_copy_subclass(self):
        """Test that copying a subclass that customizes creation runs its creation logic."""

        class Custom(Color):
            """Custom color with additional state."""

            def __init__(self, *args, **kwargs):
                """Initialize."""

                super().__init__(*args, **kwargs)
                self.metadata = []

        original = Custom('blue')
        original.metadata.append(1)
        copied = copy(original)
        self.assertIs(type(copied), Custom)
        self.assertEqual(copied, original)
        self.assertEqual(copied.metadata, [])

    def test_clone_undefined(self):
        """Test that undefined values survive cloning."""

        c1 = Color('hsl(none 0% 50% / none)')
        c2 = c1.clone()
        self.assertEqual(c1, c2)
        self.assertTrue(c2.is_nan('hue'))
        self.assertTrue(c2.is_nan('alpha'))

    def test_clone_subclass(self):
        """Test that cloning a subclass gives the subclass."""

        class Custom(Color):
            """Custom color."""

        self.assertIs(type(Custom('purple').clone()), Custom)
        self.assertIs(type(Custom('purple').convert('hsl')), Custom)

    def test_clone_custom_creation(self):
        """Test that cloning uses the normal creation process if a subclass, or something it inherits, alters it."""

        class CustomInit(Color):
            """Custom initialization."""

            def __init__(self, *args, **kwargs):
                """Initialize."""

                super().__init__(*args, **kwargs)
                self.custom = True

        class CustomNew(Color):
            """Custom `new`."""

            @classmethod
            def new(cls, *args, **kwargs):
                """Create a new color."""

                obj = super().new(*args, **kwargs)
                obj.custom = True
                return obj

        class Mixin:
            """Mixin that alters creation."""

            def __new__(cls, *args, **kwargs):
                """Create a new object."""

                obj = super().__new__(cls)
                obj.custom = True
                return obj

        class CustomMixin(Mixin, Color):
            """Custom color with a mixin."""

        class Derived(CustomInit):
            """Derived from a class with custom initialization."""

        for cls in (CustomInit, CustomNew, CustomMixin, Derived):
            with self.subTest(cls=cls.__name__):
                color = cls('purple')
                self.assertTrue(color.clone().custom)
                self.assertTrue(color.convert('hsl').custom)
                self.assertEqual(color.clone(), color)

    def test_update(self):
        """Test update."""

        c1 = Color('orange')
        c2 = Color('purple')
        self.assertNotEqual(c1, c2)
        c2.update(c1)
        self.assertEqual(c1, c2)

    def test_update_different_space(self):
        """Update from different space."""

        c1 = Color('orange')
        c2 = c1.convert('hsl')
        c3 = Color('purple').convert('hsl')
        self.assertEqual(c2, c3.update(c1))

    def test_update_self(self):
        """Update with self."""

        c1 = Color('orange')
        self.assertEqual(c1.update(c1), c1)

    def test_mutate(self):
        """Test mutate."""

        c1 = Color('orange').convert('lch')
        c2 = Color('orange')
        self.assertNotEqual(c1, c2)
        c2.mutate(c1)
        self.assertEqual(c1, c2)

    def test_convert(self):
        """Test convert."""

        c1 = Color('orange')
        c2 = c1.convert('hsl')
        self.assertColorEqual(c2, Color('hsl(39, 100%, 50%)'), precision=0)

    @pytest.mark.filterwarnings("ignore")
    def test_convert_fit(self):
        """Test convert fit."""

        c1 = Color('color(srgb 2 -1 0)')
        self.assertFalse(c1.in_gamut())
        c2 = c1.convert("display-p3", fit=True)
        self.assertTrue(c2.in_gamut())
        c3 = c1.convert('display-p3').fit()
        self.assertColorEqual(c2, c3)

    @pytest.mark.filterwarnings("ignore")
    def test_convert_fit_clip(self):
        """Test convert fit."""

        c1 = Color('color(srgb 2 -1 0)')
        self.assertFalse(c1.in_gamut())
        c2 = c1.convert("hsl", fit="clip")
        self.assertTrue(c2.in_gamut())
        c3 = c1.convert('hsl').clone().fit(method="clip")
        self.assertColorEqual(c2, c3)
        c4 = c1.convert("hsl", fit=True)
        self.assertColorNotEqual(c2, c4)

    def test_property(self):
        """Test set."""

        c1 = Color('red')
        self.assertEqual(c1.get('green'), 0)
        c1.set('green', 0.5)
        self.assertEqual(c1.get('green'), 0.5)

    def test_get(self):
        """Test get."""

        c1 = Color('orange')
        self.assertEqual(c1.get("red"), 1.0)

    def test_get_num(self):
        """Test get numerical."""

        c1 = Color('orange')
        self.assertEqual(c1.get("0"), 1.0)

    def test_get_no_nans(self):
        """Test get with no NaN."""

        self.assertEqual(Color('white').convert('lch').get('h', nans=False), 0.0)
        self.assertEqual(Color('white').convert('lch').get(['c', 'h'], nans=False), [0.0, 0.0])

    def test_space_get(self):
        """Test get with another space."""

        c1 = Color('orange')
        self.assertEqual(c1.get("hsl.lightness"), 0.5)

    def test_space_get_num(self):
        """Test get with another space and numerical channel."""

        c1 = Color('orange')
        self.assertEqual(c1.get("hsl.2"), 0.5)

    def test_get_bad(self):
        """Test bad get."""

        c1 = Color('orange')

        with self.assertRaises(ValueError):
            c1.get("bad")

    def test_get_bad_chain(self):
        """Test bad get."""

        c1 = Color('orange')

        with self.assertRaises(ValueError):
            c1.get("hsl.hue.wrong")

    def test_set(self):
        """Test set."""

        c1 = Color('orange')
        c1.set("red", 0.5)
        self.assertEqual(c1.get("red"), 0.5)

    def test_set_num(self):
        """Test set numerical."""

        c1 = Color('orange')
        c1.set("red", 0.5)
        self.assertEqual(c1.get("0"), 0.5)

    def test_set_undefined(self):
        """Test set."""

        def set_test(value):
            """Test that value is not NaN."""

            assert not math.isnan(value)
            return value

        c1 = Color('gray').convert('hsl')
        c1.set("hue", set_test, nans=False)

    def test_set_undefined_space(self):
        """Test set."""

        def set_test(value):
            """Test that value is not NaN."""

            assert not math.isnan(value)
            return value

        Color('gray').set('hsl.hue', set_test, nans=False)

    def test_multi_set_undefined(self):
        """Test set."""

        def set_test(value):
            """Test that value is not NaN."""

            assert not math.isnan(value)
            return value

        c1 = Color('gray').convert('hsl')
        c1.set({'lightness': 0.5, "hue": set_test}, nans=False)

    def test_multi_set_undefined_space(self):
        """Test set."""

        def set_test(value):
            """Test that value is not NaN."""

            assert not math.isnan(value)
            return value

        Color('gray').set({'hsl.saturation': 0.5, 'hsl.hue': set_test}, nans=False)

    def test_multi_set(self):
        """Test setting multiple channels via set."""

        color = Color('orange')
        color2 = color.clone()
        color2.convert('oklch', in_place=True)
        color2.set('hue', 270).set('lightness', lambda l: l - l * 0.25)
        color2.convert('srgb', in_place=True).set('alpha', 0.5)
        color.set(
            {
                'oklch.lightness': lambda l: l - l * 0.25,
                'alpha': 0.5,
                'oklch.hue': 270
            }
        )

        self.assertColorEqual(color, color2)

    def test_bad_multi_set_dict(self):
        """Test that a dictionary input with a value fails."""

        with self.assertRaises(ValueError):
            Color('red').set({'red': 0}, 0)

    def test_bad_multi_set_string(self):
        """Test that a string input with no value fails."""

        with self.assertRaises(ValueError):
            Color('red').set('red')

    def test_multi_get(self):
        """Test that we can get multiple values."""

        color = Color('orange')
        color.get(['oklch.lightness', 'alpha', 'oklch.hue'])
        oklch = color.convert('oklch')
        self.assertEqual(
            color.get(['oklch.lightness', 'alpha', 'oklch.hue']),
            [oklch['l'], color[-1], oklch['h']]
        )

    def test_space_set(self):
        """Test set in another space."""

        c1 = Color('orange')
        c1.set("hsl.hue", 270)
        self.assertEqual(c1.get("hsl.hue"), 270)

    def test_space_set_num(self):
        """Test set in another space numerical."""

        c1 = Color('orange')
        c1.set("hsl.0", 270)
        self.assertEqual(c1.get("hsl.0"), 270)

    def test_function_set(self):
        """Test set with a function."""

        c1 = Color('orange')
        c1.set("red", lambda x: x * 0.3)
        self.assertEqual(c1.get("red"), 0.3)

    def test_set_bad(self):
        """Test bad set."""

        c1 = Color('orange')

        with self.assertRaises(ValueError):
            c1.set("bad", 0.5)

    def test_set_bad_chain(self):
        """Test bad set."""

        c1 = Color('orange')

        with self.assertRaises(ValueError):
            c1.set("hsl.hue.wrong", 0.5)

    def test_set_bad_input(self):
        """Test bad set."""

        c1 = Color('orange')

        with self.assertRaises(ValueError):
            c1.set("red", "bad")

    def test_is_achromatic(self):
        """Test the default `is_achroamtic` (evaluation in XYZ-d65) when space reports it doesn't know."""

        from coloraide.spaces.srgb.css import sRGB

        class TempsRGB(sRGB):
            """Construct an sRGB class that defaults to fallback achromatic test."""

            def is_achromatic(self, coords):
                """
                If no undefined, report we don't know if the color is achromatic.

                This is the default and allows us to test the fallback achromatic test.
                """

                return None

        class TempColor(Color):
            """Temporary color class."""

        TempColor.register(TempsRGB(), overwrite=True)

        self.assertFalse(TempColor('red').is_achromatic())
        self.assertTrue(TempColor('gray').is_achromatic())

    def test_is_nan_false(self):
        """Test when `is_nan` is false."""

        self.assertFalse(Color('red').convert('hsl').is_nan('hue'))

    def test_is_nan_true(self):
        """Test when `is_nan` is true."""

        self.assertTrue(Color('white').convert('hsl').is_nan('hue'))

    def test_is_nan_false_different_space(self):
        """Test when `is_nan` is false."""

        self.assertFalse(Color('red').is_nan('hsl.hue'))

    def test_is_nan_true_different_space(self):
        """Test when `is_nan` is true."""

        self.assertTrue(Color('white').is_nan('hsl.hue'))

    def test_match(self):
        """Test match."""

        obj = Color.match('red')
        self.assertEqual(obj.color, Color('red'))
        self.assertEqual(obj.start, 0)
        self.assertEqual(obj.end, 3)

    def test_match_no_fullmatch(self):
        """Test match without full match."""

        obj = Color.match('red more text')
        self.assertEqual(obj.color, Color('red'))
        self.assertEqual(obj.start, 0)
        self.assertEqual(obj.end, 3)

    def test_match_fullmatch(self):
        """Test match with full match."""

        self.assertIsNone(Color.match('red more text', fullmatch=True))
        self.assertIsNotNone(Color.match('red', fullmatch=True))

    def test_match_offset(self):
        """Test match with offset."""

        obj = Color.match('yellow green #0000FF rgb(1, 0, 0)', start=7)
        self.assertEqual(obj.color, Color('green'))
        self.assertEqual(obj.start, 7)
        self.assertEqual(obj.end, 12)

        obj = Color.match('yellow green #0000FF rgb(1, 0, 0)', start=13)
        self.assertEqual(obj.color, Color('blue'))
        self.assertEqual(obj.start, 13)
        self.assertEqual(obj.end, 20)

        obj = Color.match('yellow green #0000FF rgb(255, 0, 0)', start=21)
        self.assertEqual(obj.color, Color('red'))
        self.assertEqual(obj.start, 21)
        self.assertEqual(obj.end, 35)

    def test_mask_in_place(self):
        """Test masking "in place"."""

        c1 = Color('white')
        c2 = c1.mask('red')
        self.assertNotEqual(c1, c2)
        self.assertIsNot(c1, c2)
        c3 = c1.mask('red', in_place=True)
        self.assertEqual(c1, c3)
        self.assertIs(c1, c3)

    def test_parse_float(self):
        """Test one that we generally handle floats with scientific notation."""

        self.assertColorEqual(Color("color(srgb 3.2e-2 0.1e+1 0.1e1 / 0.5)"), Color("color(srgb 0.032 1 1 / 0.5)"))
        self.assertColorEqual(Color("color(srgb +3.2e-2 +0.1e+1 +0.1e1 / 0.5)"), Color("color(srgb 0.032 1 1 / 0.5)"))

    def test_random_space(self):
        """Test that random colors are generated in the specified space."""

        c = Color.random('srgb')
        self.assertEqual(c.space(), 'srgb')

        c = Color.random('hsl')
        self.assertEqual(c.space(), 'hsl')

    def test_random_range(self):
        """Test that random colors are generated within the space's range."""

        for _ in range(10):
            for c in Color.random('srgb'):
                self.assertTrue(0 <= c <= 1)

    def test_random_limits(self):
        """Test random limits."""

        for _ in range(10):
            for i, c in enumerate(Color.random('srgb', limits=[None, (0, 0.5)])):
                if i == 1:
                    self.assertTrue(0 <= c <= 0.5)
                else:
                    self.assertTrue(0 <= c <= 1)
