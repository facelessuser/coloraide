"""Test Interpolation."""
import unittest
import math
from itertools import pairwise
from coloraide.everything import ColorAll as Color
from coloraide import NaN, stop, hint, ease_in
from coloraide.distance import DeltaE
from coloraide.interpolate import spectral
from . import util
import pytest


class TestCarryFoward(util.ColorAssertsPyTest):
    """Test carry forward."""

    CASES = [
        [
            'oklab',
            4,
            ['lch(none 30 270)', 'lab(none -2 12)', 'hsl(30 80 none)', 'oklab(0.5 0.3 -0.1)'],
            ('l', 0.5)
        ],
        [
            'oklab',
            3,
            ['lab(40 none 20)', 'oklab(0.2 none -0.2)', 'oklab(0.5 0.3 -0.1)'],
            ('a', 0.3)
        ],
        [
            'oklab',
            3,
            ['lab(40 20 none)', 'oklab(0.2 0.2 none)', 'oklab(0.5 0.3 -0.1)'],
            ('b', -0.1)
        ],
        [
            'oklch',
            5,
            [
                'lch(40 none 270)', 'hsl(30 none 75)', 'color(--hsv 300 none 0.5)',
                'color(--hsi 90 none 0.2)', 'color(--oklch 0.5 0.2 30)'],
            ('c', 0.2)
        ],
        [
            'hsl',
            5,
            [
                'lch(40 none 270)', 'color(--hsv 300 none 0.5)', 'color(--hsi 90 none 0.2)',
                'color(--oklch 0.5 none 30)', 'hsl(30 30 75)'],
            ('s', 0.3)
        ],
        [
            'hsv',
            5,
            [
                'lch(40 none 270)', 'hsl(30 none 75)', 'color(--hsi 90 none 0.2)',
                'color(--oklch 0.5 none 30)', 'color(--hsv 300 0.3 0.5)'],
            ('s', 0.3)
        ],
        [
            'hsl',
            6,
            [
                'lch(40 10 none)', 'color(--hsv none 0.1 0.5)', 'hwb(none 30 75)',
                'color(--hsi none 0.1 0.2)', 'color(--oklch 0.5 0.1 none)', 'hsl(30 30 75)'],
            ('h', 30)
        ],
        [
            'hwb',
            6,
            [
                'lch(40 10 none)', 'color(--hsv none 0.1 0.5)', 'hsl(none 30 75)',
                'color(--hsi none 0.1 0.2)', 'color(--oklch 0.5 0.1 none)', 'hwb(30 30 75)'],
            ('h', 30)
        ],
        [
            'oklab',
            3,
            [
                'lch(40 10 270 / none)', 'rgb(220 0 47 / none)', 'hsl(30 30 75 / 0.5)',
            ],
            ('alpha', 0.5)
        ],
        [
            'srgb',
            3,
            [
                'color(xyz-d65 0.24 0.34 none)', 'color(display-p3 0 1 none)', 'rgb(30 30 75)'
            ],
            ('blue', 75 / 255)
        ]
    ]

    @pytest.mark.parametrize('space, steps, colors, cmp', CASES)
    def test_round_trip(self, space, steps, colors, cmp):
        """Test round trip."""

        results = Color.steps(colors, steps=steps, space=space, method='monotone', carryforward=True)
        assert all(abs(r[cmp[0]] - cmp[1]) < 1e-12 for r in results), f"{cmp[0]} != {cmp[1]} : {results}"


class TestPowerless(util.ColorAsserts, unittest.TestCase):
    """Test powerless."""

    def test_powerless(self):
        """Test powerless."""

        self.assertEqual(
            Color('oklch(0.5 0 30)').mix('oklch(0.75 0.2 120)', space='oklch', powerless=True).to_string(),
            'oklch(0.625 0.1 120)'
        )

        self.assertEqual(
            Color('oklch(0.75 0.2 120)').mix('oklch(0.5 0 30)', space='oklch', powerless=True).to_string(),
            'oklch(0.625 0.1 120)'
        )

    def test_powerless_carryforward(self):
        """Test powerless with carry forward."""

        self.assertEqual(
            Color('oklch(0.5 none 30)').mix(
                'oklch(0.75 0.2 120)',
                space='oklch',
                powerless=True,
                carryforward=True
            ).to_string(),
            'oklch(0.625 0.2 120)'
        )


class TestInterpolation(util.ColorAsserts, unittest.TestCase):
    """Test interpolation."""

    def test_inputs_unmodified(self):
        """Test that interpolation inputs are unmodified."""

        c1 = Color('red')
        c2 = Color('blue')
        _ = Color.interpolate([c1, c2], space='oklab')
        self.assertEqual(c1.to_string(), 'rgb(255 0 0)')
        self.assertEqual(c2.to_string(), 'rgb(0 0 255)')

    def test_out_space_cylindrical(self):
        """Test out space with cylindrical color space."""

        i = Color.interpolate(['transparent', 'hsl(30deg 30% 40%)'], steps=100, space='hsl', out_space='srgb')
        self.assertColorEqual(i(0.5), Color('srgb', [0.52, 0.4, 0.28], 0.5))

    def test_domain(self):
        """Test that domains work."""

        i = Color.interpolate(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=[-32, 32, 60, 85, 95],
        )

        self.assertColorEqual(i(-32), Color('oklab(0.45201 -0.03246 -0.31153)'))
        self.assertColorEqual(i(35), Color('oklab(0.56778 -0.13292 0.11741)'))
        self.assertColorEqual(i(60), Color('oklab(0.96798 -0.07137 0.19857)'))
        self.assertColorEqual(i(79), Color('oklab(0.83476 0.0259 0.17031)'))
        self.assertColorEqual(i(95), Color('oklab(0.62796 0.22486 0.12585)'))

    def test_nan_point(self):
        """A NaN point cannot be located, with or without a domain."""

        for domain in (None, [0, 10]):
            gradient = Color.interpolate(['red', 'blue'], domain=domain)
            with self.assertRaises(ValueError):
                gradient(math.nan)

    def test_domain_at_hard_stop(self):
        """A domain boundary at 3 / 10 must land exactly on the stop."""

        colors = ['red', stop('red', 0.3), stop('blue', 0.3), 'blue']
        gradient = Color.interpolate(colors, space='srgb', domain=list(range(11)))
        self.assertColorEqual(gradient(3), Color('blue'))
        self.assertColorEqual(gradient(3 - 1e-9), Color('red'))

    def test_steps_domain_at_hard_stop(self):
        """Normalizing the domain must not shift a boundary below 8 / 10."""

        colors = ['red', stop('red', 0.8), stop('blue', 0.8), 'blue']
        steps = Color.steps(colors, space='srgb', steps=11, domain=list(range(10, -1, -1)))
        self.assertColorEqual(steps[7], Color('red'))
        self.assertColorEqual(steps[8], Color('blue'))

    def test_domain_reversed(self):
        """Test that domains work."""

        i = Color.interpolate(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=list(reversed([-32, 32, 60, 85, 95])),
        )

        self.assertColorEqual(i(-32), Color('oklab(0.62796 0.22486 0.12585)'))
        self.assertColorEqual(i(35), Color('oklab(0.81147 0.0429 0.16537)'))
        self.assertColorEqual(i(60), Color('oklab(0.96798 -0.07137 0.19857)'))
        self.assertColorEqual(i(79), Color('oklab(0.62733 -0.12376 0.12949)'))
        self.assertColorEqual(i(95), Color('oklab(0.45201 -0.03246 -0.31153)'))

    def test_domain_extrapolation(self):
        """Test extrapolation with custom domain."""

        i = Color.interpolate(['red', 'blue'], extrapolate=True, domain=[-25, 25])
        self.assertColorEqual(i(-30), Color('oklab(0.64555 0.2506 0.16958)'))
        self.assertColorEqual(i(30), Color('oklab(0.43442 -0.05819 -0.35527)'))

    def test_domain_of_one(self):
        """
        Test domain of one.

        This is pointless, but we won't break because of it.
        """

        i = Color.interpolate(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=[1]
        )

        self.assertColorEqual(i(-1), Color('oklab(0.45201 -0.03246 -0.31153)'))
        self.assertColorEqual(i(0), Color('oklab(0.45201 -0.03246 -0.31153)'))
        self.assertColorEqual(i(1), Color('oklab(0.45201 -0.03246 -0.31153)'))
        self.assertColorEqual(i(2), Color('oklab(0.62796 0.22486 0.12585)'))

    def test_domain_no_span_extrapolation(self):
        """Test that a domain with no span is clamped when extrapolation is enabled."""

        colors = ['red', 'blue']
        for domain in ([1], [1, 1], [0, 1, 0]):
            with self.subTest(domain=domain):
                i = Color.interpolate(colors, domain=domain, extrapolate=True)
                clamped = Color.interpolate(colors, domain=domain)
                for point in (-1, 0, 0.5, 1, 2):
                    self.assertColorEqual(i(point), clamped(point))

                steps = Color.steps(colors, steps=3, domain=domain, extrapolate=True)
                for step, expected in zip(steps, Color.steps(colors, steps=3, domain=domain)):
                    self.assertColorEqual(step, expected)

                self.assertColorEqual(
                    Color('red').mix('blue', 0.5, domain=domain, extrapolate=True),
                    Color('red').mix('blue', 0.5, domain=domain)
                )

    def test_domain_in_step(self):
        """Test domains work in steps."""

        steps = Color.steps(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            steps=11,
            domain=[-32, 32, 60, 85, 95]
        )

        self.assertColorEqual(steps[0], Color('oklab(0.45201 -0.03246 -0.31153)'))
        self.assertColorEqual(steps[3], Color('oklab(0.49234 -0.09666 -0.06197)'))
        self.assertColorEqual(steps[5], Color('oklab(0.51922 -0.13946 0.1044)'))
        self.assertColorEqual(steps[7], Color('oklab(0.91836 -0.079 0.18851)'))
        self.assertColorEqual(steps[10], Color('oklab(0.62796 0.22486 0.12585)'))

    def test_domain_in_interpolator_steps(self):
        """An interpolation with a custom domain samples its full range, like `Color.steps()`."""

        colors = ['blue', 'green', 'yellow', 'orange', 'red']
        for domain in ([10, 20], [-32, 32, 60, 85, 95], [20, 10]):
            for kwargs in ({'steps': 5}, {'steps': 1}, {'steps': 2, 'max_delta_e': 10}):
                with self.subTest(domain=domain, kwargs=kwargs):
                    steps = Color.interpolate(colors, domain=domain).steps(**kwargs)
                    expected = Color.steps(colors, domain=domain, **kwargs)
                    self.assertEqual(len(steps), len(expected))
                    for step, color in zip(steps, expected):
                        self.assertColorEqual(step, color)

    def test_reversed_domain_in_interpolator_steps_at_hard_stop(self):
        """Steps follow the order of the colors, so a reversed domain does not change which side of a stop is used."""

        i = Color.interpolate([stop('red', 0.5), stop('blue', 0.5)], space='srgb', domain=[20, 10])
        self.assertColorEqual(i.steps(3)[1], Color('blue'))
        # The interpolation itself is unaffected, and still favors the larger values of its domain
        self.assertColorEqual(i(15), Color('red'))

    def test_domain_of_one_in_steps(self):
        """A domain with no span still gives both end colors."""

        steps = Color.steps(['red', 'blue'], space='srgb', domain=[10])
        self.assertColorEqual(steps[0], Color('red'))
        self.assertColorEqual(steps[1], Color('blue'))

    def test_domain_in_interpolator_discretize(self):
        """An interpolation with a custom domain is discretized over its full range."""

        i = Color.interpolate(['red', 'blue'], space='srgb', domain=[10, 20]).discretize(3)
        self.assertColorEqual(i(0), Color('red'))
        self.assertColorEqual(i(0.5), Color('color(srgb 0.5 0 0.5)'))
        self.assertColorEqual(i(1), Color('blue'))

    def test_domain_mix(self):
        """Test domains in mix."""

        self.assertColorEqual(
            Color('red').mix('blue', 0.75, domain=[0.0, 0.75, 1.0]),
            Color('red').mix('blue', 0.5)
        )

    def test_mix(self):
        """Test interpolation via mixing."""

        self.assertColorEqual(Color('red').mix('blue', 1), Color("color(--oklab 0.45201 -0.03246 -0.31153 / 1)"))
        self.assertColorEqual(Color('red').mix('blue', 0.75), Color("color(--oklab 0.496 0.03187 -0.20218 / 1)"))
        self.assertColorEqual(Color('red').mix('blue'), Color("color(--oklab 0.53998 0.0962 -0.09284 / 1)"))
        self.assertColorEqual(Color('red').mix('blue', 0.25), Color("color(--oklab 0.58397 0.16053 0.0165 / 1)"))
        self.assertColorEqual(Color('red').mix('blue', 0.0), Color("color(--oklab 0.62796 0.22486 0.12585 / 1)"))

    def test_mix_dict(self):
        """Test mixing with a mapping."""

        c1 = Color('blue')
        self.assertEqual(
            c1.mix("yellow"),
            c1.mix({"space": "srgb", "coords": [1, 1, 0]})
        )

    def test_bad_mix_input(self):
        """Test bad mix input."""

        with self.assertRaises(TypeError):
            Color('red').mix(1)

    def test_mix_space(self):
        """Test color mix in different space."""

        self.assertColorEqual(Color('red').mix('blue', 1, space="srgb"), Color("srgb", [0, 0, 1]))
        self.assertColorEqual(Color('red').mix('blue', 0.75, space="srgb"), Color("srgb", [0.25, 0, 0.75]))
        self.assertColorEqual(Color('red').mix('blue', space="srgb"), Color("srgb", [0.5, 0, 0.5]))
        self.assertColorEqual(Color('red').mix('blue', 0.25, space="srgb"), Color("srgb", [0.75, 0, 0.25]))
        self.assertColorEqual(Color('red').mix('blue', 0.0, space="srgb"), Color("srgb", [1, 0, 0]))

    def test_mix_out_space(self):
        """Test interpolation."""

        self.assertColorEqual(
            Color('red').mix('blue', 1, space="lab", out_space="lab"),
            Color("lab(29.568% 68.287 -112.03)")
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.75, space="lab", out_space="lab"),
            Color("lab(35.749% 71.417 -66.55)")
        )
        self.assertColorEqual(
            Color('red').mix('blue', space="lab", out_space="lab"),
            Color("lab(41.929% 74.546 -21.069)")
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.25, space="lab", out_space="lab"),
            Color("lab(48.11% 77.676 24.411)")
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.0, space="lab", out_space="lab"),
            Color("lab(54.291% 80.805 69.891)")
        )

    def test_mix_alpha(self):
        """Test mixing alpha."""

        self.assertColorEqual(
            Color('color(srgb 1 0 0 / 0.75)').mix('color(srgb 0 0 1 / 0.25)', space="srgb"),
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_mix_premultiplied_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color('color(srgb 1 0 0 / 0.75)').mix('color(srgb 0 0 1 / 0.25)', premultiplied=True, space="srgb"),
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_mix_premultiplied_no_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color('color(srgb 1 0 0)').mix('color(srgb 0 0 1)', premultiplied=True, space="srgb"),
            Color('color(srgb 1 0 0)').mix('color(srgb 0 0 1)', space="srgb")
        )

    def test_mix_premultiplied_cylindrical(self):
        """Test premultiplication in a cylindrical space."""

        self.assertColorEqual(
            Color('color(--hsl 20 30% 75% / 0.5)').mix(
                'color(--hsl 20 60% 10% / 0.75)', premultiplied=True, space="hsl"
            ),
            Color('hsl(20 48% 36% / 0.625)')
        )

    def test_mix_in_place(self):
        """Test mix in place."""

        color = Color('red')
        color2 = color.mix('blue', space="srgb")
        self.assertIsNot(color, color2)
        self.assertColorEqual(color2, Color("srgb", [0.5, 0, 0.5]))
        color = Color('red')
        color2 = color.mix('blue', space="srgb", in_place=True)
        self.assertIs(color, color2)
        self.assertColorEqual(color, Color("srgb", [0.5, 0, 0.5]))

    def test_mix_nan(self):
        """Test mixing with NaN."""

        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [0.75, 0, 0])
        self.assertColorEqual(c1.mix(c2, space="srgb"), Color("srgb", [0.75, 0.5, 0.5]))
        c1 = Color("srgb", [0.25, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(c1.mix(c2, space="srgb"), Color("srgb", [0.25, 0.5, 0.5]))
        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(c1.mix(c2, space="srgb"), Color("srgb", [0, 0.5, 0.5]))

    def test_mix_mask(self):
        """Test mix adjust method."""

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(c1.mix(c2.mask("red"), space="srgb"), Color("srgb", [0.25, 0.5, 0.5]))

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(c1.mask("red").mix(c2, space="srgb"), Color("srgb", [0.75, 0.5, 0.5]))

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(c1.mask("red").mix(c2.mask("red"), space="srgb"), Color("srgb", [0.0, 0.5, 0.5]))

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(c1.mix(c2.mask(["red", "green"]), space="srgb"), Color("srgb", [0.25, 1, 0.5]))

    def test_mix_mask_invert(self):
        """Test mix adjust method."""

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            c1.mix(c2.mask(["green", "blue"], invert=True), space="srgb"),
            Color("srgb", [0.25, 0.5, 0.5])
        )

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            c1.mask(["green", "blue"], invert=True).mix(c2, space="srgb"),
            Color("srgb", [0.75, 0.5, 0.5])
        )

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            c1.mask(["green", "blue", "alpha"], invert=True).mix(
                c2.mask(["green", "blue", "alpha"], invert=True),
                space="srgb"
            ),
            Color("srgb", [0.0, 0.5, 0.5])
        )

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            c1.mix(c2.mask("blue", invert=True), space="srgb"),
            Color("srgb", [0.25, 1, 0.5])
        )

    def test_mix_hue_adjust(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="shorter", space="lch"),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="longer", space="lch"),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="increasing", space="lch"),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="decreasing", space="lch"),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="specified", space="lch"),
            Color("lch(32.393 61.244 432.89)")
        )

    def test_hue_shorter_cases(self):
        """Cover shorter hue cases."""

        # c2 - c1 > 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 350)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch"),
            Color("lch(75% 50 375)")
        )

        # c2 - c1 < -180
        c1 = Color('lch(30% 30 350)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch"),
            Color("lch(30% 30 375)")
        )

    def test_hue_longer_cases(self):
        """Cover longer hue cases."""

        # 0 < (c2 - c1) < 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch"),
            Color("lch(75% 50 230)")
        )

        # -180 < (c2 - c1) < 0
        c1 = Color('lch(30% 30 60)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch"),
            Color("lch(30% 30 230)")
        )

    def test_hue_increasing_cases(self):
        """Cover increasing hue cases."""

        # c2 < c1
        c1 = Color('lch(75% 50 60)')
        c2 = Color('lch(30% 30 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="increasing", space="lch"),
            Color("lch(75% 50 230)")
        )

    def test_hue_decreasing_cases(self):
        """Cover decreasing hue cases."""

        # c1 < c2
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="decreasing", space="lch"),
            Color("lch(75% 50 230)")
        )

    def test_mix_hue_adjust_bad(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        with self.assertRaises(ValueError):
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="bad", space="lch")

    def test_mix_hue_nan(self):
        """Test mix hue with `NaN`."""

        self.assertColorEqual(
            Color('hsl', [NaN, 0, 0.25]).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl"),
            Color("hsl(0, 0%, 57.5%)")
        )

        self.assertColorEqual(
            Color('hsl', [NaN, 0, 0.25]).mix(Color('hsl', [120, 0.5, 0.9]), 0.50, space="hsl"),
            Color("hsl(120, 25%, 57.5%)")
        )

        self.assertColorEqual(
            Color('hsl', [120, 0.5, 0.25]).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl"),
            Color("hsl(120, 25%, 57.5%)")
        )

    def test_specified_hue_undefined(self):
        """Test that an undefined hue takes on the defined hue when no hue fix-up is applied."""

        # Hues are used as specified, so they should not be wrapped
        for h in (240, 600, -120):
            a, b = Color('hsl', [NaN, 0, 1]), Color('hsl', [h, 1, 0.5])
            for method in ('linear', 'continuous'):
                for colors in ([a, b], [b, a], [b, a, b], [a, b, a]):
                    with self.subTest(h=h, method=method, colors=colors):
                        i = Color.interpolate(colors, space='hsl', method=method, hue='specified')
                        for x in range(9):
                            self.assertAlmostEqual(i(x / 8)['hue'], h)

            with self.subTest(h=h, method='weighted_mix'):
                self.assertColorEqual(
                    a.mix(b, space='hsl', hue='specified'),
                    Color.weighted_mix([a, b], space='hsl', hue='specified')
                )

    def test_specified_hue_undefined_end(self):
        """Test that interpolating from an achromatic color ends at the final color when no hue fix-up is applied."""

        self.assertColorEqual(
            Color.steps(['white', 'blue'], steps=3, space='hsl', out_space='srgb', hue='specified')[-1],
            Color('blue')
        )

    def test_specified_hue_all_undefined(self):
        """Test that the hue remains undefined if neither color defines it and no hue fix-up is applied."""

        i = Color.interpolate(['white', 'black'], space='hsl', hue='specified')
        for x in range(5):
            self.assertTrue(i(x / 4).is_nan('hue'))

    def test_mix_progress(self):
        """Test custom progress."""

        results = [
            Color('color(--lab 54.291 80.805 69.891 / 1)'),
            Color('color(--lab 51.98 79.635 52.888 / 1)'),
            Color('color(--lab 46.494 76.857 12.521 / 1)'),
            Color('color(--lab 38.917 73.021 -43.239 / 1)'),
            Color('color(--lab 29.568 68.287 -112.03 / 1)')
        ]
        self.assertColorEqual(
            Color('red').mix('blue', 1, out_space="lab", space="lab", progress=ease_in),
            results[4]
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.75, out_space="lab", space="lab", progress=ease_in),
            results[3]
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.5, out_space="lab", space="lab", progress=ease_in),
            results[2]
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.25, out_space="lab", space="lab", progress=ease_in),
            results[1]
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0, out_space="lab", space="lab", progress=ease_in),
            results[0]
        )

    def test_interpolate(self):
        """Test interpolation."""

        self.assertColorEqual(Color.interpolate(['red', 'blue'], space="srgb")(1), Color("srgb", [0, 0, 1]))
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space="srgb")(0.75), Color("srgb", [0.25, 0, 0.75]))
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space="srgb")(0.5), Color("srgb", [0.5, 0, 0.5]))
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space="srgb")(0.25), Color("srgb", [0.75, 0, 0.25]))
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space="srgb")(0), Color("srgb", [1, 0, 0]))

    def test_interpolate_bspline(self):
        """Test interpolation B-spline."""

        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space="srgb", method="bspline")(1), Color("srgb", [0, 0, 1])
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space="srgb", method="bspline")(0.75), Color("srgb", [0.25, 0, 0.75])
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space="srgb", method="bspline")(0.5), Color("srgb", [0.5, 0, 0.5])
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space="srgb", method="bspline")(0.25), Color("srgb", [0.75, 0, 0.25])
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space="srgb", method="bspline")(0), Color("srgb", [1, 0, 0])
        )

    def test_interpolate_channel(self):
        """Test interpolating a specific channel differently."""

        self.assertColorEqual(
            Color.interpolate(['red', Color('blue').set('alpha', 0)], progress={'alpha': lambda t: t ** 3})(0.5),
            Color('oklab(0.35883 0.12849 0.07191 / 0.875)')
        )

    def test_interpolate_channel_bspline(self):
        """Test interpolating a specific channel differently."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)], progress={'alpha': lambda t: t ** 3}, method='bspline'
            )(0.5),
            Color('oklab(0.35883 0.12849 0.07191 / 0.875)')
        )

    def test_interpolate_easing_inline(self):
        """Test interpolating a specific channel differently."""

        self.assertColorEqual(
            Color.interpolate(['red', lambda t: t ** 3, 'blue'])(0.5),
            Color('oklab(0.60596 0.1927 0.07117)')
        )

    def test_interpolate_color_hint(self):
        """Test interpolating with color hints."""

        self.assertColorEqual(
            Color.interpolate(['red', hint(0.75), 'blue'])(0.5),
            Color('oklab(0.59484 0.17643 0.04352)')
        )

    def test_interpolate_color_hint_at_stop(self):
        """A hint at either end of a segment leaves both stop colors intact."""

        for mid, expected in ((0, 'blue'), (1, 'red')):
            with self.subTest(mid=mid):
                gradient = Color.interpolate(['red', hint(mid), 'blue'], space='srgb')
                self.assertColorEqual(gradient(0), Color('red'))
                self.assertColorEqual(gradient(0.5), Color(expected))
                self.assertColorEqual(gradient(1), Color('blue'))

    def test_interpolate_hint_at_implicit_end(self):
        """Spacing six intervals must not push the last stop past 1."""

        gradient = Color.interpolate(['red'] * 6 + [hint(1), 'blue'], space='srgb')
        self.assertColorEqual(gradient(1), Color('blue'))

    def test_interpolate_channel_all(self):
        """Test interpolating a specific channel differently, but setting the others via all."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)],
                progress={
                    'alpha': lambda t: t ** 3,
                    'all': lambda t: 0,
                },
                space='srgb'
            )(0.5),
            Color('rgb(291.43 0 0 / 0.875)')
        )

    def test_interpolate_channel_aliases(self):
        """Test interpolating a specific channel using a color's channel alias."""

        expected = Color.interpolate(
            ['orange', Color('purple')],
            progress={
                'r': lambda t: t ** 3
            },
            space='srgb'
        )(0.5)
        self.assertColorEqual(expected, Color('rgb(239.125 82.5 64)'))
        self.assertColorEqual(
            Color.interpolate(
                ['orange', Color('purple')],
                progress={
                    'red': lambda t: t ** 3
                },
                space='srgb'
            )(0.5),
            expected
        )

    def test_interpolate_channel_aliases_with_all(self):
        """Test channel alias overriding 'all' in a progress mapping."""

        expected = Color.interpolate(
            ['orange', Color('purple')],
            progress={
                'all': lambda t: 0,
                'r': lambda t: t ** 3
            },
            space='srgb'
        )(0.5)
        self.assertColorEqual(
            Color.interpolate(
                ['orange', Color('purple')],
                progress={
                    'all': lambda t: 0,
                    'red': lambda t: t ** 3
                },
                space='srgb'
            )(0.5),
            expected
        )

    def test_interpolate_channel_aliases_spaces_and_methods(self):
        """Test channel aliases across non-sRGB spaces and interpolation methods."""

        for method in ('linear', 'continuous', 'bspline'):
            expected = Color.interpolate(
                ['orange', 'purple'],
                progress={'l': lambda t: t ** 3, 'h': lambda t: 0},
                space='hsl',
                method=method
            )(0.5)
            actual = Color.interpolate(
                ['orange', 'purple'],
                progress={'lightness': lambda t: t ** 3, 'hue': lambda t: 0},
                space='hsl',
                method=method
            )(0.5)
            self.assertColorEqual(actual, expected)

    def test_interpolate_channel_aliases_inline_override(self):
        """Test inline easing overrides aliased progress mapping only on its segment."""

        expected = Color.interpolate(
            ['orange', lambda t: 0, 'green', 'purple'],
            progress={'r': lambda t: t ** 3},
            space='srgb'
        )
        actual = Color.interpolate(
            ['orange', lambda t: 0, 'green', 'purple'],
            progress={'red': lambda t: t ** 3},
            space='srgb'
        )
        self.assertColorEqual(actual(0.25), Color('orange'))
        self.assertColorEqual(actual(0.75), expected(0.75))

    def test_interpolate_channel_aliases_mix_and_steps(self):
        """Test channel aliases in progress mappings via mix and steps."""

        expected = Color('rgb(239.125 82.5 64)')
        self.assertColorEqual(
            Color('orange').mix('purple', 0.5, progress={'red': lambda t: t ** 3}, space='srgb'),
            expected
        )
        self.assertColorEqual(
            Color.steps(['orange', 'purple'], steps=3, progress={'red': lambda t: t ** 3}, space='srgb')[1],
            expected
        )

    def test_interpolate_input_piecewise(self):
        """Test interpolation with piecewise."""

        self.assertColorEqual(
            Color.interpolate(['red', stop('blue', 0.5)], space="srgb")(0.5), Color("srgb", [0, 0, 1])
        )

    def test_interpolate_input_bspline(self):
        """Test interpolation with piecewise."""

        self.assertColorEqual(
            Color.interpolate(['red', stop('blue', 0.5)], space="srgb", method='bspline')(0.5),
            Color("srgb", [0, 0, 1])
        )

    def test_interpolate_stop(self):
        """Test interpolation with piecewise."""

        self.assertColorEqual(
            Color.interpolate([stop('red', 0.6), 'blue'], space="srgb")(0.5), Color('red')
        )
        self.assertColorEqual(
            Color.interpolate([stop('red', 0.6), 'blue'], space="srgb")(0.7), Color('rgb(191.25 0 63.75)')
        )

    def test_interpolate_stop_bspline(self):
        """Test interpolation with piecewise."""

        self.assertColorEqual(
            Color.interpolate([stop('red', 0.6), 'blue'], space="srgb", method='bspline')(0.5), Color('red')
        )

    def test_interpolate_space(self):
        """Test color mix in different space."""

        self.assertColorEqual(Color.interpolate(['red', 'blue'], space='lab')(1), Color("lab(29.568 68.287 -112.03)"))
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space='lab')(0.75), Color("lab(35.749 71.417 -66.55)")
        )
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space='lab')(0.5), Color("lab(41.929 74.546 -21.069)"))
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], space='lab')(0.25), Color("lab(48.11 77.676 24.411)")
        )
        self.assertColorEqual(Color.interpolate(['red', 'blue'], space='lab')(0), Color("lab(54.291 80.805 69.891)"))

    def test_interpolate_empty_list(self):
        """Test interpolate with empty list."""

        with self.assertRaises(ValueError):
            Color('green').interpolate([])(0.5)

    def test_interpolate_piecewise(self):
        """Test multiple inputs for interpolation."""

        func = Color.interpolate(['white', 'red', 'black'])
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('color(--oklab 0.81398 0.11243 0.06292 / 1)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.62796 0.22486 0.12585 / 1)'))
        self.assertColorEqual(func(0.75), Color('color(--oklab 0.31398 0.11243 0.06292 / 1)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0 0 0 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0 0 0 / 1)'))

    def test_interpolate_multi_bspline(self):
        """Test multiple inputs for B-spline interpolation."""

        func = Color.interpolate(['white', 'red', 'black'], method='bspline')
        self.assertColorEqual(func(0), Color('oklab(1.1047 0.03748 0.02097)'))
        self.assertColorEqual(func(0.25), Color('oklab(0.82173 0.10775 0.0603)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.5853 0.14991 0.0839 / 1)'))
        self.assertColorEqual(func(0.75), Color('oklab(0.3009 0.10775 0.0603)'))
        self.assertColorEqual(func(1), Color('oklab(-0.06201 0.03748 0.02097)'))
        self.assertColorEqual(func(-0.1), Color('oklab(1.1047 0.03748 0.02097)'))
        self.assertColorEqual(func(1.1), Color('oklab(-0.06201 0.03748 0.02097)'))

    def test_interpolate_multi_natural(self):
        """Test multiple inputs for Natural B-spline interpolation."""

        func = Color.interpolate(['white', 'red', 'black'], method='natural')
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('color(--oklab 0.83797 0.15459 0.08652 / 1)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.62796 0.22486 0.12585 / 1)'))
        self.assertColorEqual(func(0.75), Color('color(--oklab 0.33797 0.15459 0.08652 / 1)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0 0 0 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0 0 0 / 1)'))

    def test_interpolate_multi_natural_more(self):
        """Test more inputs for Natural B-spline interpolation."""

        func = Color.interpolate(['white', 'red', 'black', 'purple'], method='natural')
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('color(--oklab 0.7663 0.21652 0.11694 / 1)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.25451 0.11694 0.07997 / 1)'))
        self.assertColorEqual(func(0.75), Color('color(--oklab 0.00785 -0.00275 -0.03301 / 1)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0.42091 0.1647 -0.10147 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0.42091 0.1647 -0.10147 / 1)'))

    def test_interpolate_multi_natural_even_more(self):
        """Test even more inputs for Natural B-spline interpolation."""

        func = Color.interpolate(['white', 'red', 'black', 'purple', 'green'], method='natural')
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('color(--oklab 0.62796 0.22486 0.12585 / 1)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0 0 0 / 1)'))
        self.assertColorEqual(func(0.75), Color('color(--oklab 0.42091 0.1647 -0.10147 / 1)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0.51975 -0.1403 0.10768 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0.51975 -0.1403 0.10768 / 1)'))

    def test_interpolate_multi_catmull_rom(self):
        """Test multiple inputs for Catmull-Rom spline interpolation."""

        func = Color.interpolate(['white', 'red', 'black'], method='catrom')
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('oklab(0.79072 0.12649 0.07079)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.62796 0.22486 0.12585 / 1)'))
        self.assertColorEqual(func(0.75), Color('oklab(0.35322 0.12649 0.07079)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0 0 0 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0 0 0 / 1)'))

    def test_interpolate_multi_monotone(self):
        """Test multiple inputs for monotone interpolation."""

        func = Color.interpolate(['white', 'red', 'black'], method='monotone')
        self.assertColorEqual(func(0), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(0.25), Color('oklab(0.79072 0.11243 0.06292)'))
        self.assertColorEqual(func(0.5), Color('color(--oklab 0.62796 0.22486 0.12585 / 1)'))
        self.assertColorEqual(func(0.75), Color('oklab(0.35322 0.11243 0.06292)'))
        self.assertColorEqual(func(1), Color('color(--oklab 0 0 0 / 1)'))
        self.assertColorEqual(func(-0.1), Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(func(1.1), Color('color(--oklab 0 0 0 / 1)'))

    def test_interpolate_out_space(self):
        """Test interpolation."""

        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab")(1),
            Color("lab(29.568% 68.287 -112.03)")
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab")(0.75),
            Color("lab(35.749% 71.417 -66.55)")
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab")(0.5),
            Color("lab(41.929% 74.546 -21.069)")
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab")(0.25),
            Color("lab(48.11% 77.676 24.411)")
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab")(0),
            Color("lab(54.291% 80.805 69.891)")
        )

    def test_interpolate_alpha(self):
        """Test mixing alpha."""

        self.assertColorEqual(
            Color.interpolate(['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space="srgb")(0.5),
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_interpolate_premultiplied_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color.interpolate(
                ['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space="srgb", premultiplied=True
            )(0.5),
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_interpolate_premultiplied_alpha_none(self):
        """Test premultiplied alpha when alphas are none."""

        self.assertColorEqual(
            Color.interpolate(
                ['color(srgb 0 0 0 / none)', 'color(srgb 0 1 0 / none)'], space="srgb", premultiplied=True
            )(0.5),
            Color('rgb(0 127.5 0 / 0)')
        )

    def test_interpolate_premultiplied_no_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color.interpolate(['color(srgb 1 0 0)', 'color(srgb 0 0 1)'], space="srgb", premultiplied=True)(0.5),
            Color.interpolate(['color(srgb 1 0 0)', 'color(srgb 0 0 1)'], space="srgb")(0.5)
        )

    def test_interpolate_nan(self):
        """Test mixing with NaN."""

        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [0.75, 0, 0])
        self.assertColorEqual(Color.interpolate([c1, c2], space="srgb")(0.5), Color("srgb", [0.75, 0.5, 0.5]))
        c1 = Color("srgb", [0.25, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(Color.interpolate([c1, c2], space="srgb")(0.5), Color("srgb", [0.25, 0.5, 0.5]))
        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(Color.interpolate([c1, c2], space="srgb")(0.5), Color("srgb", [0, 0.5, 0.5]))

    def test_interpolate_adjust(self):
        """Test mix adjust method."""

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("red")], space="srgb")(0.5),
            Color("srgb", [0.25, 0.5, 0.5])
        )

    def test_interpolate_hue_adjust(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("hue", invert=True)], hue="shorter", space="lch")(0.25),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("hue", invert=True)], hue="longer", space="lch")(0.25),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("hue", invert=True)], hue="increasing", space="lch")(0.25),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("hue", invert=True)], hue="decreasing", space="lch")(0.25),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            Color.interpolate([c1, c2.mask("hue", invert=True)], hue="specified", space="lch")(0.25),
            Color("lch(32.393 61.244 432.89)")
        )

    def test_interpolate_progress(self):
        """Test custom progress."""

        results = [
            Color('color(--lab 54.291 80.805 69.891 / 1)'),
            Color('color(--lab 51.98 79.635 52.888 / 1)'),
            Color('color(--lab 46.494 76.857 12.521 / 1)'),
            Color('color(--lab 38.917 73.021 -43.239 / 1)'),
            Color('color(--lab 29.568 68.287 -112.03 / 1)')
        ]
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab", progress=ease_in)(1),
            results[4]
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab", progress=ease_in)(0.75),
            results[3]
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab", progress=ease_in)(0.5),
            results[2]
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab", progress=ease_in)(0.25),
            results[1]
        )
        self.assertColorEqual(
            Color.interpolate(['red', 'blue'], out_space="lab", space="lab", progress=ease_in)(0),
            results[0]
        )

    def test_steps_hint_at_last_stop(self):
        """Sample the last stop exactly even when 49 * (1 / 49) falls short of 1."""

        colors = Color.steps(['red', hint(1), 'blue'], space='srgb', steps=50)
        self.assertColorEqual(colors[-2], Color('red'))
        self.assertColorEqual(colors[-1], Color('blue'))

    def test_steps_at_interior_hard_stop(self):
        """Sample the stop at 3 / 5, not just beyond it at 3 * (1 / 5)."""

        gradient = Color.interpolate(['red', stop('red', 0.6), stop('blue', 0.6), 'blue'], space='srgb')
        colors = gradient.steps(6)
        self.assertColorEqual(colors[2], Color('red'))
        self.assertColorEqual(colors[3], gradient(0.6))
        self.assertColorEqual(colors[3], Color('blue'))

    def test_hard_stop_tolerance(self):
        """A position within rounding error of a hard stop is on the stop, anything further is before it."""

        red, blue = Color('red'), Color('blue')
        for position in (0, 0.3, 1):
            colors = ['red', stop('red', position), stop('blue', position), 'blue']
            gradient = Color.interpolate(colors, space='srgb', extrapolate=True)
            for offset, expected in ((-1e-9, red), (-1e-15, blue), (0, blue), (1e-15, blue), (1e-9, blue)):
                with self.subTest(position=position, offset=offset):
                    self.assertColorEqual(gradient(position + offset), expected)

    def test_hard_stop_at_ends(self):
        """A hard stop with no colors beyond it still has two sides."""

        red, blue = Color('red'), Color('blue')
        start = [stop('red', 0.3), stop('blue', 0.3), 'blue']
        end = ['red', stop('red', 0.3), stop('blue', 0.3)]
        for colors in (start, end):
            with self.subTest(colors=colors):
                self.assertColorEqual(Color.interpolate(colors, space='srgb')(0.3), blue)
                self.assertColorEqual(Color.interpolate(colors, space='srgb', domain=[1, 0])(0.7), red)

    def test_hard_stop_reversed_domain(self):
        """A boundary belongs to the side with the larger input, even if the domain descends."""

        i = Color.discrete(['blue', 'green', 'red'], space='srgb', domain=[30, 0])
        for point, expected in (
            (20 + 1e-9, 'blue'),
            (20, 'blue'),
            (20 - 1e-9, 'green'),
            (10, 'green'),
            (10 - 1e-9, 'red')
        ):
            with self.subTest(point=point):
                self.assertColorEqual(i(point), Color(expected))

    def test_hard_stop_through_domain_and_padding(self):
        """Rounding while applying a domain or padding should not cross a hard stop."""

        for position, kwargs, point, expected in (
            (0.07, {'domain': [0, 10]}, 0.7, 'blue'),
            (0.535, {'domain': [0, 1, 3]}, 1.14, 'blue'),
            (0.332, {'padding': 0.1}, 0.29, 'blue'),
            (0.03, {'domain': [10, 0]}, 9.7, 'red')
        ):
            with self.subTest(kwargs=kwargs):
                colors = ['red', stop('red', position), stop('blue', position), 'blue']
                gradient = Color.interpolate(colors, space='srgb', **kwargs)
                self.assertColorEqual(gradient(point), Color(expected))

    def test_hard_stop_refined_and_discrete(self):
        """Refined steps and discrete bands should not cross a hard stop due to rounding."""

        blue = Color('blue')
        position = 5 / 12
        colors = ['red', stop('red', position), stop('blue', position), 'blue']
        refined = Color.steps(colors, space='srgb', steps=7, max_delta_e=1e-9, max_steps=13)
        self.assertColorEqual(refined[5], blue)

        discrete = Color.discrete(['red', 'red', 'red', 'blue'], space='srgb', steps=4, domain=[0, 0.4])
        self.assertColorEqual(discrete(0.3), blue)

    def test_steps_at_implicit_stops(self):
        """Sample evenly spaced stops exactly when hints create hard transitions."""

        colors = [Color('srgb', [i / 12, 0, 0]) for i in range(13)]
        for h in (0, 1):
            with self.subTest(hint=h):
                args = [colors[0]]
                for color in colors[1:]:
                    args.extend([hint(h), color])
                for result, expected in zip(Color.steps(args, space='srgb', steps=13), colors):
                    self.assertColorEqual(result, expected)

    def test_steps(self):
        """Test steps."""

        colors = Color.steps(['red', 'blue'], space="srgb", steps=5)
        self.assertColorEqual(colors[4], Color("srgb", [0, 0, 1]))
        self.assertColorEqual(colors[3], Color("srgb", [0.25, 0, 0.75]))
        self.assertColorEqual(colors[2], Color("srgb", [0.5, 0, 0.5]))
        self.assertColorEqual(colors[1], Color("srgb", [0.75, 0, 0.25]))
        self.assertColorEqual(colors[0], Color("srgb", [1, 0, 0]))

    def test_steps_input_piecewise(self):
        """Test steps with piecewise."""

        self.assertColorEqual(
            Color.steps(['red', stop('blue', 0.5)], space="srgb", steps=5)[2], Color("srgb", [0, 0, 1])
        )

    def test_steps_input_bspline(self):
        """Test steps with B-spline."""

        self.assertColorEqual(
            Color.steps(['red', stop('blue', 0.5)], space="srgb", steps=5, method='bspline')[2],
            Color("srgb", [0, 0, 1])
        )

    def test_steps_multi(self):
        """Test steps with multiple color ranges."""

        colors = Color('white').steps(['white', 'red', 'black'], steps=3)
        self.assertColorEqual(colors[0], Color('color(--oklab 1 0 0 / 1)'))
        self.assertColorEqual(colors[1], Color('oklab(0.62796 0.22486 0.12585)'))
        self.assertColorEqual(colors[2], Color('color(--oklab 0 0 0 / 1)'))

    def test_steps_multi_max_delta_e(self):
        """Test steps with multiple color ranges and max_delta_e."""

        colors = Color.steps(['red', 'green', 'blue'], space="srgb", max_delta_e=10)
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1]) <= 10)

        colors = Color.steps(['red', 'green', 'blue'], space="srgb", max_delta_e=3)
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1]) <= 3)

    def test_steps_custom_delta_e(self):
        """Test a custom delta E input."""

        colors = Color.steps(['red', 'green', 'blue'], space="srgb", max_delta_e=10, delta_e='2000')
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1], method='2000') <= 10)

        colors = Color.steps(['red', 'green', 'blue'], space="srgb", max_delta_e=3, delta_e='2000')
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1], method='2000') <= 3)

    def test_steps_asymmetric_delta_e(self):
        """Use the first color of each pair as the reference when refining steps."""

        for method in ('94', 'cmc'):
            with self.subTest(method=method):
                colors = Color.steps(['gray', 'red'], space='lab', max_delta_e=25, delta_e=method)
                for left, right in pairwise(colors):
                    self.assertLessEqual(left.delta_e(right, method=method), 25)

    def test_steps_custom_delta_compare(self):
        """Test a custom delta E input."""

        colors1 = len(Color.steps(['orange', 'red'], space="srgb", max_delta_e=0.2, delta_e='76'))
        colors2 = len(Color.steps(['orange', 'red'], space="srgb", max_delta_e=0.2, delta_e='ok'))

        self.assertNotEqual(colors1, colors2)

    def test_steps_empty_list(self):
        """Test steps with empty list."""

        with self.assertRaises(ValueError):
            Color.steps([], steps=3)

    def test_steps_space(self):
        """Test steps different space."""

        colors = Color.steps(['red', 'blue'], space="lab", steps=5)
        self.assertColorEqual(colors[4], Color("lab(29.568 68.287 -112.03)"))
        self.assertColorEqual(colors[3], Color("lab(35.749 71.417 -66.55)"))
        self.assertColorEqual(colors[2], Color("lab(41.929 74.546 -21.069)"))
        self.assertColorEqual(colors[1], Color("lab(48.11 77.676 24.411)"))
        self.assertColorEqual(colors[0], Color("lab(54.291 80.805 69.891)"))

    def test_steps_out_space(self):
        """Test steps with output in different space."""

        colors = Color.steps(['red', 'blue'], space="srgb", steps=5, out_space="lab")
        self.assertColorEqual(
            colors[4],
            Color("lab(29.568% 68.287 -112.03)")
        )
        self.assertColorEqual(
            colors[3],
            Color("lab(24.638% 57.331 -83.546)")
        )
        self.assertColorEqual(
            colors[2],
            Color("lab(29.563% 55.954 -36.19)")
        )
        self.assertColorEqual(
            colors[1],
            Color("lab(41.111% 66.202 23.413)")
        )
        self.assertColorEqual(
            colors[0],
            Color("lab(54.291% 80.805 69.891)")
        )

    def test_steps_alpha(self):
        """Test mixing alpha."""

        self.assertColorEqual(
            Color.steps(['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space="srgb", steps=1)[0],
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_steps_premultiplied_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color.steps(
                ['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space="srgb", steps=1, premultiplied=True
            )[0],
            Color('rgb(191.25 0 63.75 / 0.5)')
        )

    def test_steps_premultiplied_no_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color.steps(['color(srgb 1 0 0)', 'color(srgb 0 0 1)'], space="srgb", steps=1, premultiplied=True)[0],
            Color.steps(['color(srgb 1 0 0)', 'color(srgb 0 0 1)'], space="srgb", steps=1)[0]
        )

    def test_steps_nan(self):
        """Test steps with NaN."""

        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [0.75, 0, 0])
        self.assertColorEqual(Color.steps([c1, c2], space="srgb", steps=1)[0], Color("srgb", [0.75, 0.5, 0.5]))
        c1 = Color("srgb", [0.25, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(Color.steps([c1, c2], space="srgb", steps=1)[0], Color("srgb", [0.25, 0.5, 0.5]))
        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(Color.steps([c1, c2], space="srgb", steps=1)[0], Color("srgb", [0, 0.5, 0.5]))

    def test_steps_adjust(self):
        """Test steps with adjust method."""

        c1 = Color("color(srgb 0.25 1 1)")
        c2 = Color("color(srgb 0.75 0 0)")
        self.assertColorEqual(
            Color.steps([c1, c2.mask("red")], space="srgb", steps=1)[0],
            Color("srgb", [0.25, 0.5, 0.5])
        )

    def test_steps_hue_adjust(self):
        """Test steps with hue adjusting."""

        self.assertColorEqual(
            Color.steps(
                ['rebeccapurple', Color('lch(85% 100 805)').mask("hue", invert=True)],
                space="lch",
                steps=5,
                hue="shorter"
            )[1],
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            Color.steps(
                ['rebeccapurple', Color('lch(85% 100 805)').mask("hue", invert=True)],
                space="lch",
                steps=5,
                hue="longer"
            )[1],
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            Color.steps(
                ['rebeccapurple', Color('lch(85% 100 805)').mask("hue", invert=True)],
                space="lch",
                steps=5,
                hue="increasing"
            )[1],
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            Color.steps(
                ['rebeccapurple', Color('lch(85% 100 805)').mask("hue", invert=True)],
                space="lch",
                steps=5,
                hue="decreasing"
            )[1],
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            Color.steps(
                ['rebeccapurple', Color('lch(85% 100 805)').mask("hue", invert=True)],
                space="lch",
                steps=5,
                hue="specified"
            )[1],
            Color("lch(32.393 61.244 432.89)")
        )

    def test_steps_progress(self):
        """Test custom progress."""

        results = [
            Color('color(--lab 54.291 80.805 69.891 / 1)'),
            Color('color(--lab 51.98 79.635 52.888 / 1)'),
            Color('color(--lab 46.494 76.857 12.521 / 1)'),
            Color('color(--lab 38.917 73.021 -43.239 / 1)'),
            Color('color(--lab 29.568 68.287 -112.03 / 1)')
        ]
        colors = Color.steps(['red', 'blue'], steps=5, out_space="lab", space="lab", progress=ease_in)
        self.assertColorEqual(
            colors[4],
            results[4]
        )
        self.assertColorEqual(
            colors[3],
            results[3]
        )
        self.assertColorEqual(
            colors[2],
            results[2]
        )
        self.assertColorEqual(
            colors[1],
            results[1]
        )
        self.assertColorEqual(
            colors[0],
            results[0]
        )

    def test_steps_max_delta_e(self):
        """Test steps with a max delta e."""

        colors = Color.steps(['red', 'blue'], space="srgb", max_delta_e=10)
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1]) <= 10)

        colors = Color.steps(['red', 'blue'], space="srgb", max_delta_e=3)
        for index, color in enumerate(colors, 0):
            if not index:
                continue
            self.assertTrue(color.delta_e(colors[index - 1]) <= 3)

    def test_max_delta_min_step_less_than_two(self):
        """Test that when a minimum step less than 2 is given that `max_delta_e` won't break."""

        colors = Color.steps(['lightblue', 'blue'], space="srgb", steps=1, max_delta_e=10)
        self.assertTrue(len(colors) > 2)

    def test_negative_max_delta_e(self):
        """Test that a negative max delta E is ignored."""

        colors = Color.steps(['black', 'white'], space="srgb", steps=1, max_delta_e=-1)
        self.assertEqual(len(colors), 1)
        midpoint = Color('srgb', [0.5, 0.5, 0.5])
        self.assertColorEqual(colors[0], midpoint)

        scale = Color.discrete(['black', 'white'], space="srgb", steps=1, max_delta_e=-1)
        self.assertColorEqual(scale(0.25), midpoint)
        self.assertColorEqual(scale(0.75), midpoint)

    def test_steps_max_delta_e_steps(self):
        """Test steps with a max delta e."""

        colors = Color.steps(['red', 'blue'], space="srgb", max_delta_e=10)
        self.assertTrue(len(colors) > 5)
        colors = Color.steps(['red', 'blue'], space="srgb", max_delta_e=10, max_steps=5)
        self.assertTrue(len(colors) == 5)

    def test_steps_max_delta_e_without_limit(self):
        """Allow delta E refinement without a step limit."""

        colors = Color.steps(['red', 'blue'], space="srgb", max_delta_e=10, max_steps=None)
        self.assertGreater(len(colors), 2)
        for left, right in pairwise(colors):
            self.assertLessEqual(left.delta_e(right), 10)

    def test_steps_max_delta_e_methods(self):
        """Test that all delta E methods add the same steps as when comparing the actual colors."""

        cases = [(method, {}) for method in Color.DE_MAP]
        cases.extend([
            ('76', {'space': 'lab'}),
            ('94', {'space': 'lab', 'kl': 2}),
            ('2000', {'space': 'lab'}),
            ('cmc', {'space': 'lab', 'l': 1}),
            ('hyab', {'space': 'oklab'}),
            ('cam02', {'space': 'cam02-lcd'}),
            ('cam16', {'space': 'cam16-scd'})
        ])
        for method, args in cases:
            with self.subTest(method=method, args=args):
                # HCT cannot be converted ahead of time without altering the distance of extreme colors
                space = Color.DE_MAP[method].get_space(**args)
                self.assertTrue(space is None if method == 'hct' else space in Color.CS_MAP)
                i = Color.interpolate(['orange', 'blue'], space='oklch')
                limit = i(0).delta_e(i(1), method=method, **args) / 8
                count = 2
                while True:
                    expected = [i(r / (count - 1)) for r in range(count)]
                    if max(a.delta_e(b, method=method, **args) for a, b in pairwise(expected)) <= limit:
                        break
                    count = count * 2 - 1
                colors = i.steps(max_delta_e=limit, delta_e=method, delta_e_args=args)
                self.assertGreater(count, 2)
                self.assertEqual(colors, expected)

    def test_steps_max_delta_e_custom(self):
        """Test that methods which do not specify a space are given the actual colors."""

        spaces = set()

        class CustomDE(DeltaE):
            NAME = 'custom'

            def distance(self, color, sample, **kwargs):
                spaces.update((color.space(), sample.space()))
                return abs(color['red'] - sample['red'])

        class Custom(Color):
            pass

        Custom.register(CustomDE())
        self.assertEqual(len(Custom.steps(['black', 'white'], space='srgb', max_delta_e=0.25, delta_e='custom')), 5)
        self.assertEqual(spaces, {'srgb'})

    def test_steps_max_delta_e_bad(self):
        """Test bad methods and bad spaces."""

        with self.assertRaises(ValueError):
            Color.steps(['red', 'blue'], max_delta_e=1, delta_e='bad')

        with self.assertRaises(ValueError):
            Color.steps(['red', 'blue'], max_delta_e=1, delta_e='2000', delta_e_args={'space': 'srgb'})

        with self.assertRaises(KeyError):
            Color.steps(['red', 'blue'], max_delta_e=1, delta_e='2000', delta_e_args={'space': 'bad'})

    def test_too_few_colors_linear(self):
        """Test too few colors during linear interpolation."""

        self.assertColorEqual(
            Color.interpolate(['green', lambda t: t * 3], out_space='srgb')(0.5),
            Color('green')
        )

    def test_continuos_hue_shorter_cases(self):
        """Cover shorter hue cases."""

        # c2 - c1 > 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 350)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch", method='continuous'),
            Color("lch(75% 50 15)")
        )

        # c2 - c1 < -180
        c1 = Color('lch(30% 30 350)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch", method='continuous'),
            Color("lch(30% 30 375)")
        )

    def test_continuos_mix_hue_adjust(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="shorter", space="lch", method='continuous'),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="longer", space="lch", method='continuous'),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="increasing", space="lch", method='continuous'),
            Color("lch(32.393 61.244 342.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="decreasing", space="lch", method='continuous'),
            Color("lch(32.393 61.244 252.89)")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="specified", space="lch", method='continuous'),
            Color("lch(32.393 61.244 432.89)")
        )

    def test_continuos_hue_longer_cases(self):
        """Cover longer hue cases."""

        # 0 < (c2 - c1) < 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch", method='continuous'),
            Color("lch(75% 50 -130)")
        )

        # -180 < (c2 - c1) < 0
        c1 = Color('lch(30% 30 60)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch", method='continuous'),
            Color("lch(30% 30 230)")
        )

    def test_continuos_hue_increasing_cases(self):
        """Cover increasing hue cases."""

        # c2 < c1
        c1 = Color('lch(75% 50 60)')
        c2 = Color('lch(30% 30 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="increasing", space="lch", method='continuous'),
            Color("lch(75% 50 230)")
        )

    def test_continuos_hue_decreasing_cases(self):
        """Cover decreasing hue cases."""

        # c1 < c2
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="decreasing", space="lch", method='continuous'),
            Color("lch(75% 50 -130)")
        )

    def test_continuos_mix_hue_adjust_bad(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        with self.assertRaises(ValueError):
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="bad", space="lch", method='continuous')

    def test_continuos_mix_hue_nan(self):
        """Test mix hue with `NaN`."""

        self.assertColorEqual(
            Color('hsl', [NaN, 0, 0.25]).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl", method='continuous'),
            Color("hsl(0, 0%, 57.5%)")
        )

        self.assertColorEqual(
            Color('hsl', [NaN, 0, 0.25]).mix(Color('hsl', [120, 0.5, 0.9]), 0.50, space="hsl", method='continuous'),
            Color("hsl(120, 25%, 57.5%)")
        )

        self.assertColorEqual(
            Color('hsl', [120, 0.5, 0.25]).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl", method='continuous'),
            Color("hsl(120, 25%, 57.5%)")
        )

        self.assertColorEqual(
            Color(
                'hsl', [NaN, 0, 0.25]
            ).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl", method='continuous', hue='longer'),
            Color("hsl(0, 0%, 57.5%)")
        )

        self.assertColorEqual(
            Color(
                'hsl', [NaN, 0, 0.25]
            ).mix(Color('hsl', [120, 0.5, 0.9]), 0.50, space="hsl", method='continuous', hue='longer'),
            Color("hsl(-60 25 57.5)")
        )

        self.assertColorEqual(
            Color(
                'hsl', [120, 0.5, 0.25]
            ).mix(Color('hsl', [NaN, 0, 0.9]), 0.50, space="hsl", method='continuous', hue='longer'),
            Color("hsl(300 25 57.5)")
        )

    def test_continuous_shorter_hue_after_wrap(self):
        """Test the shorter hue arc across an undefined hue after wrapping."""

        for end_hue, midpoint_hue in ((105, 390), (300, 348.75)):
            with self.subTest(end_hue=end_hue):
                colors = [
                    Color('hsl', [355, 0.8, 0.5]),
                    Color('hsl', [5, 0.8, 0.5]),
                    Color('hsl', [NaN, 0, 0.5]),
                    Color('hsl', [end_hue, 0.8, 0.5])
                ]
                i = Color.interpolate(colors, space='hsl', method='continuous', hue='shorter')
                self.assertColorEqual(i(0.5), Color('hsl', [midpoint_hue, 0.4, 0.5]))

    def test_continuous_shorter_hue_after_first_normalization(self):
        """Test the shorter hue arc after normalizing the first hue."""

        colors = [
            Color('hsl', [400, 0.8, 0.5]),
            Color('hsl', [NaN, 0, 0.5]),
            Color('hsl', [140, 0.8, 0.5])
        ]
        i = Color.interpolate(colors, space='hsl', method='continuous', hue='shorter')
        self.assertColorEqual(i(0.5), Color('hsl', [90, 0, 0.5]))

    def test_spline_shorter_hue_after_wrap(self):
        """Test spline hue normalization across an undefined hue after wrapping."""

        colors = [
            Color('hsl', [355, 0.8, 0.5]),
            Color('hsl', [5, 0.8, 0.5]),
            Color('hsl', [NaN, 0, 0.5]),
            Color('hsl', [105, 0.8, 0.5])
        ]
        for method, saturation in [('bspline', 0.8 / 3), ('natural', 0), ('catrom', 0), ('monotone', 0)]:
            with self.subTest(method=method):
                i = Color.interpolate(colors, space='hsl', method=method, hue='shorter')
                self.assertColorEqual(i(2 / 3), Color('hsl', [415, saturation, 0.5]))

    def test_longer_hue_trailing_undefined(self):
        """Test that trailing undefined hues are spread evenly over a single turn with the longer hue arc."""

        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for count in (1, 2, 3, 5):
                with self.subTest(method=method, count=count):
                    colors = [Color('hsl', [30, 0.8, 0.5])] + [Color('hsl', [NaN, 0, 0.5])] * count
                    i = Color.interpolate(colors, space='hsl', method=method, hue='longer')
                    # B-spline does not pass through its end points
                    ends = 1 if method == 'bspline' else 0
                    for x in range(ends, count + 1 - ends):
                        self.assertAlmostEqual(i(x / count)['hue'], 30 + 360 * x / count)

    def test_trailing_undefined_hue_fixups(self):
        """Test that trailing undefined hues use the last defined hue with all other hue fix-ups."""

        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for hue in ('shorter', 'increasing', 'decreasing'):
                for count in (2, 3, 5):
                    with self.subTest(method=method, hue=hue, count=count):
                        colors = [Color('hsl', [30, 0.8, 0.5])] + [Color('hsl', [NaN, 0, 0.5])] * count
                        i = Color.interpolate(colors, space='hsl', method=method, hue=hue)
                        for x in range(count + 1):
                            self.assertAlmostEqual(i(x / count)['hue'], 30)

    def test_longer_hue_leading_undefined(self):
        """Test that leading undefined hues are spread evenly over a single turn with the longer hue arc."""

        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for count in (1, 2, 3, 5):
                with self.subTest(method=method, count=count):
                    colors = [Color('hsl', [NaN, 0, 0.5])] * count + [Color('hsl', [30, 0.8, 0.5])]
                    i = Color.interpolate(colors, space='hsl', method=method, hue='longer')
                    # B-spline does not pass through its end points
                    ends = 1 if method == 'bspline' else 0
                    for x in range(ends, count + 1 - ends):
                        self.assertAlmostEqual(i(x / count)['hue'], -330 + 360 * x / count)

    def test_leading_undefined_hue_fixups(self):
        """Test that leading undefined hues use the first defined hue with all other hue fix-ups."""

        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for hue in ('shorter', 'increasing', 'decreasing'):
                for count in (1, 2, 3, 5):
                    with self.subTest(method=method, hue=hue, count=count):
                        colors = [Color('hsl', [NaN, 0, 0.5])] * count + [Color('hsl', [30, 0.8, 0.5])]
                        i = Color.interpolate(colors, space='hsl', method=method, hue=hue)
                        for x in range(count + 1):
                            self.assertAlmostEqual(i(x / count)['hue'], 30)

    def test_middle_undefined_hue_fixups(self):
        """Test that undefined hues between two defined hues are spread evenly over the arc of the hue fix-up."""

        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for hue, arc in (('shorter', 70), ('longer', -290), ('increasing', 70), ('decreasing', -290)):
                for count in (1, 2, 3, 5):
                    with self.subTest(method=method, hue=hue, count=count):
                        colors = [
                            Color('hsl', [30, 0.8, 0.5]),
                            *([Color('hsl', [NaN, 0, 0.5])] * count),
                            Color('hsl', [100, 0.8, 0.5])
                        ]
                        i = Color.interpolate(colors, space='hsl', method=method, hue=hue)
                        # B-spline does not pass through its end points
                        ends = 1 if method == 'bspline' else 0
                        for x in range(ends, count + 2 - ends):
                            self.assertAlmostEqual(i(x / (count + 1))['hue'], 30 + arc * x / (count + 1))

    def test_undefined_hue_reversed(self):
        """Test that reversing the colors mirrors the size of the hue steps across undefined hues."""

        cases = (
            [30, NaN, NaN],
            [30, NaN, NaN, NaN],
            [30, NaN, NaN, 100],
            [NaN, NaN, 30, NaN, NaN, NaN]
        )
        for method in ('continuous', 'bspline', 'natural', 'monotone', 'catrom'):
            for hue in ('shorter', 'longer'):
                for hues in cases:
                    with self.subTest(method=method, hue=hue, hues=hues):
                        colors = [Color('hsl', [h, 0.8, 0.5]) for h in hues]
                        a = Color.interpolate(colors, space='hsl', method=method, hue=hue)
                        b = Color.interpolate(colors[::-1], space='hsl', method=method, hue=hue)
                        # With `longer`, undefined hues at either end always increase the hue, regardless of
                        # the order of the colors, so only compare the size of the steps.
                        points = [x / 20 for x in range(21)]
                        h1 = [a(p)['hue'] for p in points]
                        h2 = [b(1 - p)['hue'] for p in points]
                        for x in range(20):
                            self.assertAlmostEqual(abs(h1[x + 1] - h1[x]), abs(h2[x + 1] - h2[x]))

    def test_continuous_undefined_middle(self):
        """Test continuous with undefined middle."""

        colors = [
            Color('oklab', [0, 0, 0]),
            Color('oklab', [NaN, -0.03246, -0.31153]),
            Color('oklab', [1, 0, 0])
        ]
        i = Color.interpolate(colors, space='oklab', method='continuous')
        self.assertColorEqual(
            i(0),
            Color("oklab(0 0 0)")
        )
        self.assertColorEqual(
            i(0.25),
            Color("oklab(0.25 -0.01623 -0.15576)")
        )
        self.assertColorEqual(
            i(0.5),
            Color("oklab(0.5 -0.03246 -0.31153)")
        )
        self.assertColorEqual(
            i(0.75),
            Color("oklab(0.75 -0.01623 -0.15576)")
        )
        self.assertColorEqual(
            i(1),
            Color("oklab(1 0 0)")
        )

    def test_continuous_undefined_left(self):
        """Test continuous with undefined left."""

        colors = [
            Color('oklab', [NaN, 0.22486, 0.12585]),
            Color('oklab', [NaN, -0.1403, 0.10768]),
            Color('oklab', [0.45201, -0.03246, -0.31153])
        ]
        i = Color.interpolate(colors, space='oklab', method='continuous')
        self.assertColorEqual(
            i(0),
            Color("oklab(0.45201 0.22486 0.12585)")
        )
        self.assertColorEqual(
            i(0.25),
            Color("oklab(0.45201 0.04228 0.11677)")
        )
        self.assertColorEqual(
            i(0.5),
            Color("oklab(0.45201 -0.1403 0.10768)")
        )
        self.assertColorEqual(
            i(0.75),
            Color("oklab(0.45201 -0.08638 -0.10192)")
        )
        self.assertColorEqual(
            i(1),
            Color("oklab(0.45201 -0.03246 -0.31153)")
        )

    def test_continuous_undefined_right(self):
        """Test continuous with undefined right."""

        colors = [
            Color('oklab', [0.45201, 0.22486, 0.12585]),
            Color('oklab', [NaN, -0.1403, 0.10768]),
            Color('oklab', [NaN, -0.03246, -0.31153])
        ]
        i = Color.interpolate(colors, space='oklab', method='continuous')
        self.assertColorEqual(
            i(0),
            Color("oklab(0.45201 0.22486 0.12585)")
        )
        self.assertColorEqual(
            i(0.25),
            Color("oklab(0.45201 0.04228 0.11677)")
        )
        self.assertColorEqual(
            i(0.5),
            Color("oklab(0.45201 -0.1403 0.10768)")
        )
        self.assertColorEqual(
            i(0.75),
            Color("oklab(0.45201 -0.08638 -0.10192)")
        )
        self.assertColorEqual(
            i(1),
            Color("oklab(0.45201 -0.03246 -0.31153)")
        )

    def test_continuous_undefined_uneven_middle(self):
        """Fill a missing channel at its stop position."""

        colors = ['black', stop('color(srgb none 0.5 0)', 0.25), 'red']
        i = Color.interpolate(colors, space='srgb', method='continuous')
        self.assertAlmostEqual(i(0.25)['red'], 0.25)
        self.assertAlmostEqual(i(0.5)['red'], 0.5)

    def test_continuous_undefined_uneven_run(self):
        """Fill multiple missing channels between stops outside the unit interval."""

        missing = 'color(srgb none 0 0)'
        colors = [stop('red', -3), stop('black', -2), stop(missing, -1), stop(missing, 1), stop('red', 2)]
        i = Color.interpolate(colors, space='srgb', method='continuous')
        self.assertAlmostEqual(i(-1)['red'], 0.25)
        self.assertAlmostEqual(i(1)['red'], 0.75)

    def test_continuous_undefined_longer_hue_uneven_leading(self):
        """Distribute a leading hue turn according to stop positions."""

        missing = Color('hsl', [NaN, 0.8, 0.5])
        colors = [missing, stop(missing, 0.25), Color('hsl', [30, 0.8, 0.5])]
        i = Color.interpolate(colors, space='hsl', method='continuous', hue='longer')
        self.assertAlmostEqual(i(0.25)['hue'], -240)

    def test_continuous_undefined_longer_hue_uneven_trailing(self):
        """Distribute a trailing hue turn according to stop positions."""

        missing = Color('hsl', [NaN, 0.8, 0.5])
        colors = [Color('hsl', [30, 0.8, 0.5]), stop(missing, 0.25), missing]
        i = Color.interpolate(colors, space='hsl', method='continuous', hue='longer')
        self.assertAlmostEqual(i(0.25)['hue'], 120)

    def test_bspline_undefined_uneven_stop(self):
        """A spline uses the stop-relative fill as its control value."""

        actual, expected = (
            Color.interpolate(['black', stop(middle, 0.25), 'red'], space='srgb', method='bspline')
            for middle in ('color(srgb none 0.5 0)', 'color(srgb 0.25 0.5 0)')
        )
        for point in (0.125, 0.25, 0.5):
            self.assertColorEqual(actual(point), expected(point))

    def test_too_few_colors_bspline(self):
        """Test too few colors during B-spline interpolation."""

        self.assertColorEqual(
            Color.interpolate(['green', lambda t: t * 3], method='bspline', out_space='srgb')(0.5),
            Color('green')
        )

    def test_bad_method(self):
        """Test bad interpolation method."""

        with self.assertRaises(ValueError):
            Color.interpolate(['green', lambda t: t * 3], method='bad')

    def test_bad_easing(self):
        """Test bad color easing linear."""

        with self.assertRaises(ValueError):
            Color.interpolate([lambda t: t * 3, 'green'])

    def test_bad_color_input_bspline(self):
        """Test bad color easing B-spline."""

        with self.assertRaises(ValueError):
            Color.interpolate([lambda t: t * 3, 'green'], method='bspline')

    def test_bspline_all_none(self):
        """Test multiple B-spline inputs with the same channel all none."""

        self.assertColorEqual(
            Color.interpolate(
                ['Color(srgb 1 none 0.5)', 'Color(srgb 0.1 none 0.7)', 'Color(srgb 0.2 none 0.9)'],
                space='srgb',
                method='bspline'
            )(0.5),
            Color('rgb(68 none 178.5)')
        )

    def test_bspline_most_none(self):
        """Test multiple B-spline inputs with the same channel with most none."""

        self.assertColorEqual(
            Color.interpolate(
                ['Color(srgb 1 none 0.5)', 'Color(srgb 0.1 none 0.7)', 'Color(srgb 0.2 0.8 0.9)'],
                space='srgb',
                method='bspline'
            )(0.5),
            Color('rgb(68 204 178.5)')
        )

    def test_bspline_none_after(self):
        """Test multiple B-spline inputs with the same channel with most none but not none at the start."""

        self.assertColorEqual(
            Color.interpolate(
                ['Color(srgb 1 0.8 0.5)', 'Color(srgb 0.1 none 0.7)', 'Color(srgb 0.2 none 0.9)'],
                space='srgb',
                method='bspline'
            )(0.5),
            Color('rgb(68 204 178.5)')
        )

    def test_bspline_cylindrical(self):
        """Test B-spline with a cylindrical space."""

        self.assertColorEqual(
            Color.interpolate(
                ['hsl(250 50% 30%)', 'hsl(none 0% 10%)', 'hsl(120 75% 75%)'],
                space='hsl',
                method='bspline'
            )(0.75),
            Color('hsl(151.15 39.063 43.854)')
        )

    def test_bspline_undefined_alpha(self):
        """Test some cases related to undefined alpha and B-spline."""

        self.assertColorEqual(
            Color.interpolate(
                ['color(srgb 1 0 0 / none)', 'color(srgb 0 1 0 / 0.5)', 'color(srgb 0 0 1 / 1)'],
                space='srgb',
                method='bspline'
            )(0.75),
            Color('rgb(0 80.342 174.66 / 0.76042)')
        )

        self.assertColorEqual(
            Color.interpolate(
                ['color(srgb 1 0 0 / 1)', 'color(srgb 0 1 0 / 0.5)', 'color(srgb 0 0 1 / none)'],
                space='srgb',
                method='bspline'
            )(0.75),
            Color('rgb(0 122.19 132.81 / 0.5)')
        )

        self.assertColorEqual(
            Color.interpolate(
                ['color(srgb 1 0 0 / 1)', 'color(srgb 0 1 0 / none)', 'color(srgb 0 0 1 / 0.5)'],
                space='srgb',
                method='bspline'
            )(0.75),
            Color('rgb(0 147.86 107.14 / 0.61979)')
        )

    def test_undefined_alpha_premultiply_once(self):
        """Test that an undefined alpha gives the same result as specifying the alpha it resolves to."""

        cases = [
            (['none'], ['0.5']),
            (['none', 'none'], ['0.5', '0.5']),
            (['none', '0.8'], ['0.65', '0.8']),
            (['0.25', 'none'], ['0.25', '0.25'])
        ]
        for method in ('continuous', 'bspline', 'natural', 'monotone'):
            for undefined, defined in cases:
                i1, i2 = (
                    Color.interpolate(
                        [
                            'rgb(255 0 0 / 0.5)',
                            'rgb(0 255 0 / 0.5)',
                            *[f'rgb(0 0 255 / {a})' for a in alphas]
                        ],
                        space='srgb',
                        method=method
                    )
                    for alphas in (undefined, defined)
                )
                for r in range(11):
                    with self.subTest(method=method, alphas=undefined, point=r / 10):
                        self.assertColorEqual(i1(r / 10), i2(r / 10))

    def test_extrapolate_bspline(self):
        """
        Test that extrapolation of B-spline is linear after the first and last control point.

        Values have been vetted by plotting a complete curve that extrapolates past the endpoints.
        """

        i = Color.interpolate(
            ["oklab(0.7 0.15 0.1)", "oklab(0.7 -0.05 0.1)", "oklab(0.7 -0.09 0.02)", "oklab(0.7 -0.03 -0.12)"],
            method='bspline',
            extrapolate=True
        )
        self.assertColorEqual(i(-0.5), Color('oklab(0.7 0.26917 0.14667)'))
        self.assertColorEqual(i(1.5), Color('oklab(0.7 -0.02458 -0.23375)'))

    def test_extrapolate_linear(self):
        """
        Test that extrapolation of linear makes sense.

        Values have been vetted by plotting a complete curve that extrapolates past the endpoints.
        """

        i = Color.interpolate(
            ["oklab(0.7 0.15 0.1)", "oklab(0.7 -0.05 0.1)", "oklab(0.7 -0.09 0.02)", "oklab(0.7 -0.03 -0.12)"],
            method='linear',
            extrapolate=True
        )
        self.assertColorEqual(i(-0.5), Color('color(--oklab 0.7 0.25 0.1 / 1)'))
        self.assertColorEqual(i(1.5), Color('color(--oklab 0.7 0 -0.19 / 1)'))

    def test_discrete(self):
        """Test discrete interpolation."""

        i = Color.discrete(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=[-32, 32, 60, 85, 95],
            space='srgb'
        )
        self.assertColorEqual(i(-20), Color('blue'))
        self.assertColorEqual(i(60), Color('yellow'))
        self.assertColorEqual(i(86.999), Color('orange'))
        # A point on a boundary belongs to the range which starts there
        self.assertColorEqual(i(87), Color('red'))
        self.assertColorEqual(i(100), Color('red'))

    def test_discrete_steps(self):
        """Test specifying discrete steps."""

        i = Color.discrete(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=[-32, 32, 60, 85, 95],
            steps=3,
            space='srgb'
        )
        self.assertColorEqual(i(-20), Color('blue'))
        self.assertColorEqual(i(60), Color('yellow'))
        self.assertColorEqual(i(87), Color('red'))
        self.assertColorEqual(i(100), Color('red'))

    def test_discrete_spectral_space(self):
        """Test that methods that force their own interpolation space only use the specified space for output."""

        colors = ['#002185', 'rgb(252 210 0 / 0.5)', 'white']
        for method in ('spectral', 'spectral-continuous'):
            for space in (None, 'srgb', 'oklab', 'oklch'):
                for premultiplied in (True, False):
                    args = {'space': space, 'method': method, 'steps': 4, 'premultiplied': premultiplied}
                    i = Color.discrete(colors, **args)
                    for n, expected in enumerate(Color.steps(colors, **args)):
                        actual = i((n + 0.5) / 4)
                        self.assertEqual(actual.space(), expected.space())
                        self.assertColorEqual(actual, expected)

    def test_discretize_out_space(self):
        """Test that an interpolation with a different output space can be discretized."""

        colors = ['oklch(0.7 0.1 350)', 'oklch(none 0.2 20 / 0.5)', 'oklch(0.4 none 120)']
        for hue in ('shorter', 'longer'):
            for premultiplied in (True, False):
                args = {'space': 'oklch', 'out_space': 'srgb', 'hue': hue, 'premultiplied': premultiplied}
                i = Color.interpolate(colors, **args)
                d = i.discretize(5)

                # The original should be left as it was
                self.assertEqual(i(0.5).space(), 'srgb')

                for n, expected in enumerate(Color.steps(colors, steps=5, **args)):
                    actual = d((n + 0.5) / 5)
                    self.assertEqual(actual.space(), 'srgb')
                    self.assertColorEqual(actual, expected)

                # Output can still be changed afterwards.
                # Hue fix-ups can give steps a hue beyond 360, but discrete colors have their hues wrapped.
                d.out_space('oklch')
                args['out_space'] = 'oklch'
                for n, expected in enumerate(Color.steps(colors, steps=5, **args)):
                    expected['hue'] %= 360
                    self.assertColorEqual(d((n + 0.5) / 5), expected)

    def test_discrete_extrapolate(self):
        """Test that the first and last discrete steps are constant when extrapolating."""

        colors = ['red', 'orange', 'yellow', 'green', 'blue']
        for padding in (None, 0.25, [-0.25, 0], [1, 1]):
            args = {'space': 'srgb', 'steps': 5, 'padding': padding, 'extrapolate': True}
            i = Color.discrete(colors, **args)
            steps = Color.steps(colors, **args)
            for n, expected in enumerate(steps):
                for offset in (0.1, 0.5, 0.9):
                    self.assertColorEqual(i((n + offset) / 5), expected)

            # There is no change to continue past the ends
            for point, expected in ((-1, steps[0]), (0, steps[0]), (1, steps[-1]), (2, steps[-1])):
                self.assertColorEqual(i(point), expected)

    def test_discretize_extrapolate_padding(self):
        """Test that extrapolation still controls whether padding clamps after discretizing."""

        colors = ['red', 'orange', 'yellow', 'green', 'blue']
        for extrapolate, first, last in ((False, 'orange', 'green'), (True, 'red', 'blue')):
            i = Color.discrete(colors, space='srgb', extrapolate=extrapolate)
            i.padding(0.3)
            self.assertColorEqual(i(-1), Color(first))
            self.assertColorEqual(i(2), Color(last))

    def test_discrete_easing_not_counted(self):
        """Easing functions between colors are not colors and should not create additional steps."""

        points = [i / 10 for i in range(11)]
        expected = [Color.discrete(['red', 'blue'], space='srgb')(p) for p in points]
        actual = [Color.discrete(['red', ease_in, 'blue'], space='srgb')(p) for p in points]
        for e, a in zip(expected, actual):
            self.assertColorEqual(a, e)

        expected = [Color.discrete(['red', 'blue', 'green'], space='srgb')(p) for p in points]
        actual = [Color.discrete(['red', ease_in, 'blue', ease_in, 'green'], space='srgb')(p) for p in points]
        for e, a in zip(expected, actual):
            self.assertColorEqual(a, e)

    def test_discrete_stops_counted(self):
        """Colors wrapped in stops are still colors and should create a step."""

        points = [i / 10 for i in range(11)]
        actual = [Color.discrete(['red', stop('blue', 0.5), 'green'], space='srgb')(p) for p in points]

        # Three colors, one of which is wrapped in a stop, means three ranges
        self.assertEqual(len({c.to_string() for c in actual}), 3)

    def test_discrete_zero(self):
        """Cannot create discrete steps of zero."""

        with self.assertRaises(ValueError):
            Color.discrete(
                ['blue', 'green', 'yellow', 'orange', 'red'],
                domain=[-32, 32, 60, 85, 95],
                steps=0,
                space='srgb'
            )

    def test_discrete_one(self):
        """Discrete steps of one."""

        i = Color.discrete(
            ['blue', 'green', 'yellow', 'orange', 'red'],
            domain=[-32, 32, 60, 85, 95],
            steps=1,
            space='srgb'
        )

        self.assertColorEqual(i(-20), Color('yellow'))
        self.assertColorEqual(i(60), Color('yellow'))
        self.assertColorEqual(i(100), Color('yellow'))

    def test_padding(self):
        """Test padding."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=0.25)
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['rgb(253 212 158)',
             'rgb(253 187 132)',
             'rgb(252 141 89)',
             'rgb(239 101 72)',
             'rgb(215 48 31)']
        )

    def test_padding_output_space(self):
        """Test padding output space."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=0.25, out_space='oklab')
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['oklab(0.89246 0.02285 0.08001)',
             'oklab(0.84091 0.05126 0.09064)',
             'oklab(0.7538 0.10664 0.10608)',
             'oklab(0.67477 0.14723 0.09751)',
             'oklab(0.57443 0.17728 0.10314)']
        )

    def test_padding_sequence_one(self):
        """Test padding sequence of one."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=[0.25])
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['rgb(253 212 158)',
             'rgb(253 187 132)',
             'rgb(252 141 89)',
             'rgb(239 101 72)',
             'rgb(215 48 31)']
        )

    def test_padding_sequence_two(self):
        """Test padding sequence of two."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=[0.25, 0.15])
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['rgb(253 212 158)',
             'rgb(252.8 177.8 123.4)',
             'rgb(246.8 125 82.2)',
             'rgb(224.6 69.2 47.4)',
             'rgb(186.2 9.6 6.2)']
        )

    def test_no_padding(self):
        """Test that 0 applies no padding."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=0)
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['rgb(255 247 236)',
             'rgb(253 212 158)',
             'rgb(252 141 89)',
             'rgb(215 48 31)',
             'rgb(127 0 0)']
        )

    def test_padding_sequence_empty(self):
        """An empty list will be treated as no padding set at all."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        i = Color.discrete(scale, space='srgb', padding=[])
        steps = 5
        colors = [i(r / (steps - 1)).to_string() for r in range(steps)]
        self.assertEqual(
            colors,
            ['rgb(255 247 236)',
             'rgb(253 212 158)',
             'rgb(252 141 89)',
             'rgb(215 48 31)',
             'rgb(127 0 0)']
        )

    def test_padding_sequence_too_many(self):
        """Test padding with too many inputs."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        with self.assertRaises(ValueError):
            Color.discrete(scale, space='srgb', padding=[0.25, 0.15, 0.3])

    def test_padding_bad_output(self):
        """Test that a bad output for padding fails."""

        scale = ['#fff7ec', '#fee8c8', '#fdd49e', '#fdbb84', '#fc8d59', '#ef6548', '#d7301f', '#b30000', '#7f0000']
        with self.assertRaises(ValueError):
            Color.discrete(scale, space='srgb', padding=[0.25, 0.15], out_space='bad')

    def test_weighted_mix(self):
        """Test interpolation via mixing."""

        self.assertColorEqual(
            Color('red').mix('blue', 1),
            Color.weighted_mix(['red', 'blue'], [0, 1])
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.75),
            Color.weighted_mix(['red', 'blue'], [0.25, 0.75])
        )
        self.assertColorEqual(
            Color('red').mix('blue'),
            Color.weighted_mix(['red', 'blue'])
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.25),
            Color.weighted_mix(['red', 'blue'], [0.75, 0.25])
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.0),
            Color.weighted_mix(['red', 'blue'], [1, 0])
        )

    def test_empty_weight_iterator(self):
        """An empty iterator gives every color full weight, just like an empty list."""

        colors = ['red', 'blue']
        self.assertColorEqual(Color.average(colors, iter([])), Color.average(colors, []))
        for method in ('linear', 'spectral'):
            self.assertColorEqual(
                Color.weighted_mix(colors, iter([]), method=method),
                Color.weighted_mix(colors, [], method=method)
            )

    def test_extra_weights(self):
        """Only consume one weight per color."""

        weights = iter([1, 3, 5])
        colors = ['red', 'blue']
        self.assertColorEqual(Color.weighted_mix(colors, weights), Color.weighted_mix(colors, [1, 3]))
        self.assertEqual(next(weights), 5)

    def test_weighted_mix_space(self):
        """Test color mix in different space."""

        self.assertColorEqual(
            Color('red').mix('blue', 1, space="srgb"),
            Color.weighted_mix(['red', 'blue'], [0, 1], space='srgb')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.75, space="srgb"),
            Color.weighted_mix(['red', 'blue'], [0.25, 0.75], space='srgb')
        )
        self.assertColorEqual(
            Color('red').mix('blue', space="srgb"),
            Color.weighted_mix(['red', 'blue'], space='srgb')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.25, space="srgb"),
            Color.weighted_mix(['red', 'blue'], [0.75, 0.25], space='srgb')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.0, space="srgb"),
            Color.weighted_mix(['red', 'blue'], [1, 0], space='srgb')
        )

    def test_weighted_mix_out_space(self):
        """Test interpolation."""

        self.assertColorEqual(
            Color('red').mix('blue', 1, space="srgb", out_space='lab'),
            Color.weighted_mix(['red', 'blue'], [0, 1], space='srgb', out_space='lab')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.75, space="srgb", out_space='lab'),
            Color.weighted_mix(['red', 'blue'], [0.25, 0.75], space='srgb', out_space='lab')
        )
        self.assertColorEqual(
            Color('red').mix('blue', space="srgb", out_space='lab'),
            Color.weighted_mix(['red', 'blue'], space='srgb', out_space='lab')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.25, space="srgb", out_space='lab'),
            Color.weighted_mix(['red', 'blue'], [0.75, 0.25], space='srgb', out_space='lab')
        )
        self.assertColorEqual(
            Color('red').mix('blue', 0.0, space="srgb", out_space='lab'),
            Color.weighted_mix(['red', 'blue'], [1, 0], space='srgb', out_space='lab')
        )

    def test_weighted_mix_alpha(self):
        """Test mixing alpha."""

        self.assertColorEqual(
            Color('color(srgb 1 0 0 / 0.75)').mix('color(srgb 0 0 1 / 0.25)', space="srgb", premultiplied=False),
            Color.weighted_mix(
                ['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space='srgb', premultiplied=False
            )
        )

    def test_weighted_mix_premultiplied_alpha(self):
        """Test premultiplied alpha."""

        self.assertColorEqual(
            Color('color(srgb 1 0 0 / 0.75)').mix('color(srgb 0 0 1 / 0.25)', space="srgb"),
            Color.weighted_mix(
                ['color(srgb 1 0 0 / 0.75)', 'color(srgb 0 0 1 / 0.25)'], space='srgb'
            )
        )

    def test_weighted_mix_premultiplied_cylindrical(self):
        """Test premultiplication in a cylindrical space."""

        self.assertColorEqual(
            Color('color(--hsl 20 30% 75% / 0.5)').mix(
                'color(--hsl 20 60% 10% / 0.75)', space="hsl"
            ),
            Color.weighted_mix(['color(--hsl 20 30% 75% / 0.5)', 'color(--hsl 20 60% 10% / 0.75)'], space='hsl')
        )

    def test_weighted_mix_nan(self):
        """Test mixing with NaN."""

        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [0.75, 0, 0])
        self.assertColorEqual(
            c1.mix(c2, space="srgb"),
            Color.weighted_mix([c1, c2], space='srgb')
        )
        c1 = Color("srgb", [0.25, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(
            c1.mix(c2, space="srgb"),
            Color.weighted_mix([c1, c2], space='srgb')
        )
        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(
            c1.mix(c2, space="srgb"),
            Color.weighted_mix([c1, c2], space='srgb')
        )
        c1 = Color("srgb", [NaN, 1, 1])
        c2 = Color("srgb", [NaN, 0, 0])
        self.assertColorEqual(
            c1.mix(c2, 0.25, space="srgb"),
            Color.weighted_mix([c1, c2], [0.75, 0.25], space='srgb')
        )

        c1 = Color("hsl", [NaN, 0, 1])
        c2 = Color("hsl", [NaN, 0, 0])
        self.assertColorEqual(
            c1.mix(c2, 0.25, space="hsl"),
            Color.weighted_mix([c1, c2], [0.75, 0.25], space='hsl')
        )

    def test_weighted_mix_hue_adjust(self):
        """Test hue adjusting."""

        c1 = Color('rebeccapurple')
        c2 = Color('lch(85% 100 805)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="shorter", space="lch"),
            Color.weighted_mix([c1, c2.mask("hue", invert=True)], [0.75, 0.25], hue="shorter", space="lch")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="longer", space="lch"),
            Color.weighted_mix([c1, c2.mask("hue", invert=True)], [0.75, 0.25], hue="longer", space="lch")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="increasing", space="lch"),
            Color.weighted_mix([c1, c2.mask("hue", invert=True)], [0.75, 0.25], hue="increasing", space="lch")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="decreasing", space="lch"),
            Color.weighted_mix([c1, c2.mask("hue", invert=True)], [0.75, 0.25], hue="decreasing", space="lch")
        )
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.25, hue="specified", space="lch"),
            Color.weighted_mix([c1, c2.mask("hue", invert=True)], [0.75, 0.25], hue="specified", space="lch")
        )

    def test_weighted_hue_shorter_cases(self):
        """Cover shorter hue cases."""

        # c2 - c1 > 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 350)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="shorter", space='lch')
        )

        # c2 - c1 < -180
        c1 = Color('lch(30% 30 350)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="shorter", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="shorter", space='lch')
        )

    def test_weighted_hue_longer_cases(self):
        """Cover longer hue cases."""

        # 0 < (c2 - c1) < 180
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="longer", space='lch')
        )

        # -180 < (c2 - c1) < 0
        c1 = Color('lch(30% 30 60)')
        c2 = Color('lch(75% 50 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="longer", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="longer", space='lch')
        )

    def test_weighgted_hue_increasing_cases(self):
        """Cover increasing hue cases."""

        # c2 < c1
        c1 = Color('lch(75% 50 60)')
        c2 = Color('lch(30% 30 40)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="increasing", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="increasing", space='lch')
        )

    def test_weighted_hue_decreasing_cases(self):
        """Cover decreasing hue cases."""

        # c1 < c2
        c1 = Color('lch(75% 50 40)')
        c2 = Color('lch(30% 30 60)')
        self.assertColorEqual(
            c1.mix(c2.mask("hue", invert=True), 0.50, hue="decreasing", space="lch"),
            Color.weighted_mix([c1, c2.mask('hue', invert=True)], hue="decreasing", space='lch')
        )

    def test_weighted_multi_mix(self):
        """Test weighted mixing with multiple colors."""

        c1 = Color('red')
        c2 = Color('orange')
        c3 = Color('green')
        c4 = Color('gray')

        self.assertColorEqual(Color.weighted_mix([c1, c2, c3, c4]), Color('oklab(0.63507 0.03529 0.09873)'))
        self.assertColorEqual(Color.weighted_mix([c1, c2, c3, c4], space='oklch'), Color('oklch(0.63507 0.15139 80.8)'))

    def test_bad_weighted_interpolator(self):
        """Test bad interpolator."""

        with self.assertRaises(ValueError):
            Color.weighted_mix(['red', 'blue'], method='bad')

    def test_bad_weighted_hue(self):
        """Test bad interpolator."""

        with self.assertRaises(ValueError):
            Color.weighted_mix(['red', 'blue'], space='oklch', hue='bad')

    def test_average_achromatic(self):
        """Test that we force achromatic hues to undefined."""

        self.assertEqual(
            Color.average(['hsl(30 0 100)', 'color(srgb 0 0 1)'], space='hsl').to_string(),
            'hsl(240 50 75)'
        )

    def test_average_hue_wraps_to_zero(self):
        """Test that a circular mean of zero is 0 and not rounded up to the maximum hue."""

        for colors in (
            ['hsl(350 100% 50%)', 'hsl(10 100% 50%)'],
            ['hsl(10 100% 50%)', 'hsl(350 100% 50%)'],
            ['hsl(0 100% 50%)', 'hsl(360 100% 50%)'],
            ['hsl(355 100% 50%)', 'hsl(5 100% 50%)']
        ):
            self.assertEqual(Color.average(colors, space='hsl')['hue'], 0.0)

        self.assertEqual(
            Color.average(['oklch(0.5 0.1 350)', 'oklch(0.5 0.1 10)'], space='oklch')['hue'],
            0.0
        )

    def test_average_no_colors(self):
        """Test averaging no colors."""

        with self.assertRaises(ValueError):
            Color.average([])

    def test_average_one_colors(self):
        """Test averaging one color."""

        self.assertColorEqual(Color.average(['red']), Color('color(srgb-linear 1 0 0)'))

    def test_average_premultiplied(self):
        """Test averaging with premultiplication."""

        colors = [Color('darkgreen'), Color('color(srgb 0 0.50196 0 / 1)'), Color('color(srgb 0 0 1)')]
        results = []
        for i in range(5):
            colors[1].set('alpha', i / 4)
            results.append(Color.average(colors, space='srgb').to_string(color=True))
        self.assertEqual(
            results,
            ['color(srgb 0 0.19608 0.5 / 0.66667)',
             'color(srgb 0 0.23007 0.44444 / 0.75)',
             'color(srgb 0 0.25725 0.4 / 0.83333)',
             'color(srgb 0 0.2795 0.36364 / 0.91667)',
             'color(srgb 0 0.29804 0.33333)']
        )

    def test_average_no_premultiplied(self):
        """Test averaging without premultiplication."""

        colors = [Color('darkgreen'), Color('color(srgb 0 0.50196 0 / 1)'), Color('color(srgb 0 0 1)')]
        results = []
        for i in range(5):
            colors[1].set('alpha', i / 4)
            results.append(Color.average(colors, space='srgb', premultiplied=False).to_string(color=True))
        self.assertEqual(
            results,
            ['color(srgb 0 0.19608 0.5 / 0.66667)',
             'color(srgb 0 0.29804 0.33333 / 0.75)',
             'color(srgb 0 0.29804 0.33333 / 0.83333)',
             'color(srgb 0 0.29804 0.33333 / 0.91667)',
             'color(srgb 0 0.29804 0.33333)']
        )

    def test_average_cylindrical_premultiplied(self):
        """Test cylindrical averaging without premultiplication."""

        colors = [Color('darkgreen'), Color('color(srgb 0 0.50196 0 / 1)'), Color('color(srgb 0 0 1)')]
        results = []
        for i in range(5):
            colors[1].set('alpha', i / 4)
            results.append(Color.average(colors, space='hsl').to_string(color=True))
        self.assertEqual(
            results,
            ['color(--hsl 180 1 0.34804 / 0.66667)',
             'color(--hsl 169.11 1 0.33725 / 0.75)',
             'color(--hsl 160.89 1 0.32863 / 0.83333)',
             'color(--hsl 154.72 1 0.32157 / 0.91667)',
             'color(--hsl 150 1 0.31569)']
        )

    def test_average_cylindrical_no_premultiplied(self):
        """Test cylindrical averaging without premultiplication."""

        colors = [Color('darkgreen'), Color('color(srgb 0 0.50196 0 / 1)'), Color('color(srgb 0 0 1)')]
        results = []
        for i in range(5):
            colors[1].set('alpha', i / 4)
            results.append(Color.average(colors, space='hsl', premultiplied=False).to_string(color=True))
        self.assertEqual(
            results,
            ['color(--hsl 180 1 0.34804 / 0.66667)',
             'color(--hsl 150 1 0.31569 / 0.75)',
             'color(--hsl 150 1 0.31569 / 0.83333)',
             'color(--hsl 150 1 0.31569 / 0.91667)',
             'color(--hsl 150 1 0.31569)']
        )

    def test_average_ignore_undefined(self):
        """Test averaging ignores undefined."""

        colors = [Color('darkgreen'), Color('color(srgb 0 none 0 / 1)'), Color('color(srgb 0 0 1)')]
        results = []
        for i in range(5):
            colors[1].set('alpha', i / 4)
            results.append(Color.average(colors, space='srgb').to_string(color=True))
        # The green channel is only influenced by colors that define it, so the alpha
        # of the color with an undefined green must not affect the green result.
        self.assertEqual(
            results,
            ['color(srgb 0 0.19608 0.5 / 0.66667)',
             'color(srgb 0 0.19608 0.44444 / 0.75)',
             'color(srgb 0 0.19608 0.4 / 0.83333)',
             'color(srgb 0 0.19608 0.36364 / 0.91667)',
             'color(srgb 0 0.19608 0.33333)']
        )

    def test_average_with_undefined_alpha_result(self):
        """Test average when the resulting alpha is undefined."""

        colors = [
            Color('color(srgb 1 1 0 / none)'),
            Color('color(srgb 0 0.50196 0 / none)'),
            Color('color(srgb 0 0 1 / none)')
        ]
        self.assertEqual(
            Color.average(colors, space='srgb').to_string(color=True, none=True),
            'color(srgb 0.33333 0.50065 0.33333 / none)'
        )

    def test_average_ignore_undefined_alpha_premultiplied(self):
        """Test averaging ignores undefined."""

        colors = [Color('darkgreen'), Color('color(srgb 0 0.50196 0 / none)'), Color('color(srgb 0 0 1)')]
        self.assertEqual(Color.average(colors, space='srgb').to_string(color=True), 'color(srgb 0 0.29804 0.33333)')

    def test_average_out_space(self):
        """Test average with out space."""

        colors = ['red', 'green', 'purple']
        self.assertColorEqual(Color.average(colors, out_space='oklab'), Color('oklab(0.53768 0.11585 0.04724)'))

    def test_evenly_distributed(self):
        """Test evenly distributed colors."""

        colors = ['red', 'green', 'blue']
        self.assertEqual(
            Color.average(colors, space='hsl').to_string(color=True, none=True),
            'color(--hsl none 0 0.41699)'
        )

    def test_hwb_handling(self):
        """Test HWB handling."""

        colors = ['red', 'green', 'blue']
        self.assertEqual(
            Color.average(colors, space='hwb').to_string(color=True, none=True),
            'color(--hwb none 0.83399 0.16601)'
        )

        self.assertEqual(
            Color.average(['orange', 'purple', 'darkgreen'], space='hwb').to_string(color=True),
            'color(--hwb 38.824 0 0.36863)'
        )

    def test_average_all_undefined_hue(self):
        """Test all hues undefined."""

        a = Color.average(['white', 'gray', 'black'], space='hsl')
        self.assertColorEqual(a, Color('hsl(none 0% 50.065%)'))
        self.assertTrue(math.isnan(a[0]))

    def test_average_all_undefined_non_hue(self):
        """Test all non hue undefined."""

        a = Color.average(['color(srgb 1 none 0)', 'color(srgb 0.1 none 0.3)', 'color(srgb 0.7 none 0)'], space='srgb')
        self.assertColorEqual(a, Color('rgb(153 none 25.5)'))
        self.assertTrue(math.isnan(a[1]))

    def test_average_weighted_colors(self):
        """Test weighted colors."""

        a = Color.average(['red', 'green', 'yellow', 'blue'], space='srgb')
        self.assertColorEqual(a, Color('color(srgb 0.5 0.37549 0.25 / 1)'))
        a = Color.average(['red', 'green', 'yellow', 'blue'], [1, 1, 1, 0], space='srgb')
        self.assertColorEqual(a, Color('rgb(170 127.67 0)'))
        a = Color.average(['red', 'green', 'yellow', 'blue'], [1, 4, 2, 3], space='srgb')
        self.assertColorEqual(a, Color('rgb(76.5 102.2 76.5)'))

    def test_average_weighted_polar_colors(self):
        """Test weighted colors."""

        a = Color.average(['red', 'orange', 'white'], space='hsl')
        self.assertColorEqual(a, Color('hsl(19.412 66.667% 66.667%)'))
        a = Color.average(['red', 'orange', 'white'], [1, 1, 4], space='hsl')
        self.assertColorEqual(a, Color('hsl(19.412 33.333% 83.333%)'))

    def test_average_weighted_colors_mismatch(self):
        """Test weighted colors."""

        a = Color.average(['red', 'green', 'yellow', 'blue'], [1, 4, 2], space='srgb')
        self.assertColorEqual(a, Color('rgb(69.545 92.909 92.727)'))
        a = Color.average(['red', 'green', 'yellow', 'blue'], [1, 4, 2, 3, 5, 6], space='srgb')
        self.assertColorEqual(a, Color('rgb(76.5 102.2 76.5)'))

    def test_average_weighted_negative(self):
        """Test weighted with negative weights."""

        a = Color.average(['red', 'green', 'yellow', 'blue'], [1, 1, 1, -1], space='srgb')
        self.assertColorEqual(a, Color('rgb(170 127.67 0)'))

    def test_average_all_transparent(self):
        """Test result when all colors are transparent."""

        a = Color.average(['#ff000000', '#00ff0000', '#ffff0000', '#0000ff00'], space='srgb')
        self.assertColorEqual(a, Color('color(srgb none none none / 0)'), none=True)
        a = Color.average(['#ff000000', '#00ff0000', '#ffff0000', '#0000ff00'], space='hsl')
        self.assertColorEqual(a, Color('hsl(none none none / 0)'), none=True)

    def test_average_all_zero_weight(self):
        """Test result when all colors have a weight of zero."""

        a = Color.average(['#ff0000', '#00ff00', '#ffff00', '#0000ff'], [0.0] * 4, space='srgb')
        self.assertColorEqual(a, Color('color(srgb none none none / none)'), none=True)
        a = Color.average(['#ff0000', '#00ff00', '#ffff00', '#0000ff'], [0.0] * 4, space='hsl')
        self.assertColorEqual(a, Color('hsl(none none none / none)'), none=True)

    def test_average_none_no_weight(self):
        """Test colors with no weight are ignored, even if they are the only ones that define a channel."""

        for space, c1, c2 in (
            ('oklab', 'oklab(0.7 0.15 0.08)', 'oklab(0.7 none 0.08)'),
            ('oklab', 'oklab(0.7 0.15 0.08)', 'oklab(0.7 -0.12 0.08 / none)'),
            ('oklch', 'oklch(0.7 0.13 240)', 'oklch(0.7 0.13 none)'),
            ('oklch', 'oklch(0.7 0.13 240)', 'oklch(0.7 0.13 40 / none)')
        ):
            for premultiplied in (True, False):
                with self.subTest(space=space, c2=c2, premultiplied=premultiplied):
                    expected = Color.average([c2], space=space, premultiplied=premultiplied)
                    self.assertColorEqual(
                        Color.average([c1, c2], [0, 1], space=space, premultiplied=premultiplied),
                        expected,
                        none=True
                    )
                    self.assertColorEqual(
                        Color.average([c2, c1], [1, 0], space=space, premultiplied=premultiplied),
                        expected,
                        none=True
                    )

    def test_average_none_transparent(self):
        """Test fully transparent colors only contribute to alpha, even if only they define a channel."""

        for premultiplied in (True, False):
            with self.subTest(premultiplied=premultiplied):
                self.assertColorEqual(
                    Color.average(
                        ['oklab(0.7 0.15 0.08 / 0)', 'oklab(0.7 none 0.08)'],
                        space='oklab',
                        premultiplied=premultiplied
                    ),
                    Color('oklab(0.7 none 0.08 / 0.5)'),
                    none=True
                )

    def test_average_carryforward(self):
        """Test carry forwarding."""

        c = [
            Color.average(['darkgreen', f'color(srgb 0 none 0 / {i / 11})', 'color(srgb 0 0 1)'], carryforward=True)
            for i in range(12)
        ]

        self.assertColorEqual(c[0], Color('color(srgb-linear 0 0.06372 0.5 / 0.66667)'))
        self.assertColorEqual(c[3], Color('color(srgb-linear 0 0.06372 0.44 / 0.75758)'))
        self.assertColorEqual(c[6], Color('color(srgb-linear 0 0.06372 0.39286 / 0.84848)'))
        self.assertColorEqual(c[9], Color('color(srgb-linear 0 0.06372 0.35484 / 0.93939)'))
        self.assertColorEqual(c[11], Color('color(srgb-linear 0 0.06372 0.33333)'))

    def test_class_defaults_carryforward_powerless(self):
        """Test that `interpolate()`, `average()` and `weighted_mix()` all respect the class defaults."""

        class Custom(Color):
            CARRYFORWARD = True
            POWERLESS = True

        colors = ['color(srgb 0.5 none 0.8)', 'white']
        hsl = ['hsl(120 0% 50%)', 'hsl(240 100% 50%)']

        # Base class does not carry forward or treat hues as powerless
        green = Color.average(colors, space='display-p3').get('green')
        self.assertNotEqual(green, 1.0)
        self.assertEqual(Color.weighted_mix(colors, [1, 1], space='display-p3').get('green'), green)
        self.assertEqual(Color.weighted_mix(hsl, [1, 1], space='hsl')['hue'], 180)

        # The custom class uses its own defaults everywhere
        self.assertColorEqual(
            Custom.average(colors, space='display-p3'),
            Color.average(colors, space='display-p3', carryforward=True)
        )
        self.assertColorEqual(
            Custom.weighted_mix(colors, [1, 1], space='display-p3'),
            Color.weighted_mix(colors, [1, 1], space='display-p3', carryforward=True)
        )
        self.assertColorEqual(
            Custom.interpolate(colors, space='display-p3')(0.5),
            Color.interpolate(colors, space='display-p3', carryforward=True)(0.5)
        )
        self.assertEqual(Custom.weighted_mix(hsl, [1, 1], space='hsl')['hue'], 240)

        # Explicit arguments still override the class defaults
        self.assertEqual(Custom.average(colors, space='display-p3', carryforward=False).get('green'), green)
        self.assertEqual(
            Custom.weighted_mix(colors, [1, 1], space='display-p3', carryforward=False).get('green'),
            green
        )
        self.assertEqual(Custom.weighted_mix(hsl, [1, 1], space='hsl', powerless=False)['hue'], 180)

    def test_spectral_blue_yellow(self):
        """Test yellow and blue mixing."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        expected = [
            Color('color(xyz-d65 0.04777 0.02781 0.22476 / 1)'),
            Color('color(xyz-d65 0.02756 0.03263 0.09819 / 1)'),
            Color('color(xyz-d65 0.0374 0.0633 0.07249 / 1)'),
            Color('color(xyz-d65 0.07079 0.12643 0.07441 / 1)'),
            Color('color(xyz-d65 0.12999 0.22221 0.08091 / 1)'),
            Color('color(xyz-d65 0.21786 0.34132 0.08735 / 1)'),
            Color('color(xyz-d65 0.33624 0.46805 0.09217 / 1)'),
            Color('color(xyz-d65 0.48389 0.5847 0.09487 / 1)'),
            Color('color(xyz-d65 0.6319 0.6679 0.09564 / 1)')
        ]
        for a, b in zip(Color.steps([c1, c2], method='spectral', steps=9), expected):
            self.assertColorEqual(a, b)

    def test_spectral_mix_nan(self):
        """Test mixing with NaN."""

        red = Color('red')
        green = Color('green')
        blue = Color('blue')
        green.convert('xyz-d65', in_place=True).set('y', NaN)

        self.assertColorEqual(
            Color.interpolate([red, green, blue], method='spectral')(0.25),
            Color('color(xyz-d65 0.03491 0.03578 0.00389)')
        )

        self.assertColorEqual(
            Color.interpolate([red, green, blue], method='spectral')(0.75),
            Color('color(xyz-d65 0.02683 0.03525 0.04665)')
        )

        red.convert('xyz-d65', in_place=True).set('y', NaN)
        blue.convert('xyz-d65', in_place=True).set('y', NaN)

        self.assertColorEqual(
            Color.interpolate([red, green], method='spectral')(0.5),
            Color('color(xyz-d65 0.13652 -0.05531 0.0189)')
        )

    def test_spectral_mix_black(self):
        """Mix with black."""

        self.assertColorEqual(
            Color('black').mix('red', method='spectral'), Color('color(xyz-d65 0.08226 0.04783 0.0175)')
        )
        self.assertColorEqual(
            Color('red').mix('black', method='spectral'), Color('color(xyz-d65 0.08226 0.04783 0.0175)')
        )

    def test_spectral_different_color_space(self):
        """Spectral will only mix in XYZ."""

        self.assertColorEqual(
            Color('red').mix('blue', method='spectral', space='lab'),
            Color('lab(16.604 22.383 -0.75718)')
        )

    def test_spectral_easing(self):
        """Test easing functions."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)],
                progress=lambda t: 0,
                method='spectral'
            )(1),
            Color('color(xyz-d65 0.41239 0.21264 0.01933 / 1)')
        )

    def test_spectral_easing_all(self):
        """Test easing all channels."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)],
                progress={
                    'all': lambda t: 0,
                },
                method='spectral'
            )(1),
            Color('color(xyz-d65 0.41239 0.21264 0.01933 / 1)')
        )

    def test_spectral_easing_channel(self):
        """Test easing specific channels does not work."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0.5)],
                progress={
                    'x': lambda t: 0,
                },
                method='spectral'
            )(1),
            Color('color(xyz-d65 0.18048 0.07219 0.95053 / 0.5)')
        )

    def test_spectral_easing_alpha(self):
        """Test easing alpha does work."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0.5)],
                progress={
                    'alpha': lambda t: 0,
                },
                method='spectral'
            )(1),
            Color('color(xyz-d65 0.09024 0.0361 0.47527 / 1)')
        )

    def test_spectral_blue_yellow_continuous(self):
        """Test yellow and blue mixing."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        expected = [
            Color('color(xyz-d65 0.04777 0.02781 0.22476 / 1)'),
            Color('color(xyz-d65 0.02756 0.03263 0.09819 / 1)'),
            Color('color(xyz-d65 0.0374 0.0633 0.07249 / 1)'),
            Color('color(xyz-d65 0.07079 0.12643 0.07441 / 1)'),
            Color('color(xyz-d65 0.12999 0.22221 0.08091 / 1)'),
            Color('color(xyz-d65 0.21786 0.34132 0.08735 / 1)'),
            Color('color(xyz-d65 0.33624 0.46805 0.09217 / 1)'),
            Color('color(xyz-d65 0.48389 0.5847 0.09487 / 1)'),
            Color('color(xyz-d65 0.6319 0.6679 0.09564 / 1)')
        ]
        for a, b in zip(Color.steps([c1, c2], method='spectral-continuous', steps=9), expected):
            self.assertColorEqual(a, b)

    def test_spectral_mix_nan_continuous(self):
        """Test mixing with NaN in continuous mode."""

        red = Color('red')
        green = Color('green')
        blue = Color('blue')
        green.convert('xyz-d65', in_place=True).set('y', NaN)

        self.assertColorEqual(
            Color.interpolate([red, green, blue], method='spectral-continuous')(0.25),
            Color('color(xyz-d65 0.05868 0.04379 0.01124)')
        )

        self.assertColorEqual(
            Color.interpolate([red, green, blue], method='spectral-continuous')(0.75),
            Color('color(xyz-d65 0.02858 0.055 0.02978)')
        )

    def test_spectral_different_color_space_continuous(self):
        """Spectral continuous will only mix in XYZ."""

        self.assertColorEqual(
            Color('red').mix('blue', method='spectral-continuous', space='lab'),
            Color('lab(16.604 22.383 -0.75718)')
        )

    def test_spectral_easing_continuous(self):
        """Test easing functions."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)],
                progress=lambda t: 0,
                method='spectral-continuous'
            )(1),
            Color('color(xyz-d65 0.41239 0.21264 0.01933 / 1)')
        )

    def test_spectral_easing_all_continuous(self):
        """Test easing all channels."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0)],
                progress={
                    'all': lambda t: 0,
                },
                method='spectral-continuous'
            )(1),
            Color('color(xyz-d65 0.41239 0.21264 0.01933 / 1)')
        )

    def test_spectral_easing_channel_continuous(self):
        """Test easing specific channels does not work."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0.5)],
                progress={
                    'x': lambda t: 0,
                },
                method='spectral-continuous'
            )(1),
            Color('color(xyz-d65 0.18048 0.07219 0.95053 / 0.5)')
        )

    def test_spectral_easing_alpha_continuous(self):
        """Test easing alpha does work."""

        self.assertColorEqual(
            Color.interpolate(
                ['red', Color('blue').set('alpha', 0.5)],
                progress={
                    'alpha': lambda t: 0,
                },
                method='spectral-continuous'
            )(1),
            Color('color(xyz-d65 0.09024 0.0361 0.47527 / 1)')
        )

    def test_spectral_blue_yellow_weighted(self):
        """Test yellow and blue mixing weighted."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        self.assertColorEqual(
            c1.mix(c2, 0.5, method='spectral'),
            Color.weighted_mix([c1, c2], [0.5, 0.5], method='spectral')
        )

    def test_spectral_weighted_out_of_gamut_scale(self):
        """Test that relative weights give the same result regardless of scale, even with a residual."""

        # Colors outside the sRGB gamut have a residual that is not represented by the spectral curves
        colors = ['color(display-p3 0 1 0)', 'color(display-p3 1 0 0.3)']
        expected = Color.weighted_mix(colors, [1, 1], method='spectral')
        for scale in (0.5, 2, 10):
            self.assertColorEqual(
                Color.weighted_mix(colors, [scale, scale], method='spectral'),
                expected
            )

        colors.append('color(rec2020 0.2 0.9 0.1)')
        expected = Color.weighted_mix(colors, [1, 2, 3], method='spectral')
        for scale in (0.25, 3, 10):
            self.assertColorEqual(
                Color.weighted_mix(colors, [scale, scale * 2, scale * 3], method='spectral'),
                expected
            )

    def test_spectral_weighted_out_of_gamut_matches_mix(self):
        """Test that weighted mixing of out of gamut colors matches interpolation."""

        colors = ['color(display-p3 0 1 0)', 'color(display-p3 1 0 0.3)']
        for t in (0.25, 0.5, 0.75):
            self.assertColorEqual(
                Color.weighted_mix(colors, [1 - t, t], method='spectral'),
                Color.interpolate(colors, method='spectral')(t)
            )

    def test_spectral_no_alpha(self):
        """Test with no alpha."""

        c1 = Color('#002185').set('alpha', NaN)
        c2 = Color('#FCD200').set('alpha', NaN)
        self.assertColorEqual(
            c1.mix(c2, 0.5, method='spectral'),
            Color.weighted_mix([c1, c2], [0.5, 0.5], method='spectral')
        )

    def test_spectral_too_many_weights(self):
        """Test with too many weights."""

        c1 = Color('#002185').set('alpha', NaN)
        c2 = Color('#FCD200').set('alpha', NaN)
        self.assertColorEqual(
            c1.mix(c2, 0.5, method='spectral'),
            Color.weighted_mix([c1, c2], [0.5, 0.5, 0.5], method='spectral')
        )

    def test_spectral_no_weights(self):
        """Test with no weights."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        self.assertColorEqual(
            c1.mix(c2, 0.5, method='spectral'),
            Color.weighted_mix([c1, c2], [], method='spectral')
        )

    def test_spectral_less_weights(self):
        """Test with less weights."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        self.assertColorEqual(
            c1.mix(c2, 0.5, method='spectral'),
            Color.weighted_mix([c1, c2], [1], method='spectral')
        )

    def test_spectral_negative_weights(self):
        """Test with negative weights."""

        c1 = Color('#002185')
        c2 = Color('#FCD200')
        self.assertColorEqual(
            c1.mix(c2, 0, method='spectral'),
            Color.weighted_mix([c1, c2], [1, -1], method='spectral')
        )

    def test_spectral_zero_weights(self):
        """Test with negative weights."""

        self.assertColorEqual(
            Color.weighted_mix(['#002185', '#FCD200'], [0, 0], method='spectral'),
            Color('xyz-d65', [NaN, NaN, NaN], NaN)
        )

    def test_spectral_no_colors(self):
        """Test with no colors."""

        with self.assertRaises(ValueError):
            Color.weighted_mix([], method='spectral')

    def test_carryforward_sets(self):
        """Test analogous sets."""

        result = Color.interpolate(
            ['color(srgb none none none)', 'oklch(70% 0.1 240)'],
            space='oklch',
            carryforward=True
        )(0.5)
        self.assertColorEqual(result, Color('oklch(0.7 0.1 240)'))

        result = Color.interpolate(
            ['oklab(40% none none)', 'oklch(70% 0.1 240)'],
            space='oklch',
            carryforward=True
        )(0.5)
        self.assertColorEqual(result, Color('oklch(0.55 0.1 240)'))

        result = Color.interpolate(
            ['oklch(40% none none)', 'oklab(70% 0.1 -1.5)'],
            space='oklab',
            carryforward=True
        )(0.5)
        self.assertColorEqual(result, Color('oklab(0.55 0.1 -1.5)'))

        result = Color.interpolate(
            ['hsl(none none 40%)', 'oklab(70% 0.1 -1.5)'],
            space='oklab',
            carryforward=True
        )(0.5)
        self.assertColorEqual(result, Color('oklab(0.60514 0.1 -1.5)'))

    def test_interpolation_none_premultiply(self):
        """Test that premultiplication is applied with the colors own alpha when inheriting another colors value."""

        self.assertColorEqual(
            Color.interpolate(["rgb(none 0 0 / 0.5)", "rgb(255 0 0)"], space='srgb')(0.5),
            Color('srgb', [1, 0, 0], 0.75)
        )

        self.assertColorEqual(
            Color.interpolate(["lab(10 20 30 / 25%)", "lab(50 none none / 0.5)"], space='lab')(1),
            Color('lab', [50, 20, 30], 0.5)
        )

        self.assertColorEqual(
            Color.interpolate(["oklch(0.1 0.2 30deg / 25%)", "oklch(0.5 none none / 0.5)"], space='oklch')(1),
            Color('oklch', [0.5, 0.2, 30], 0.5)
        )

        self.assertColorEqual(
            Color.interpolate(["hsl(30deg 40% 80% / 25%)", "hsl(90deg none none / 0.5)"], space='hsl')(1),
            Color('hsl(90 40 80 / 0.5)')
        )

        self.assertColorEqual(
            Color.interpolate(["lab(50 none 30 / 0.25)", "lab(60 none 40 / 0.5)"], space='lab')(0.5),
            Color('lab', [56.6667, NaN, 36.6667], 0.375)
        )

    def test_weighted_mix_none_premultiply(self):
        """Test undefined channels only consider the colors that define them and use the color's own alpha."""

        colors = ['color(srgb none 0 0 / 0.5)', 'color(srgb 1 0 0)']
        for premultiplied in (True, False):
            self.assertColorEqual(
                Color.weighted_mix(colors, [0.2, 0.8], space='srgb', premultiplied=premultiplied),
                Color('srgb', [1, 0, 0], 0.9)
            )
            self.assertColorEqual(
                Color.weighted_mix(colors, [0.8, 0.2], space='srgb', premultiplied=premultiplied),
                Color('srgb', [1, 0, 0], 0.6)
            )

            # Should agree with interpolation
            self.assertColorEqual(
                Color.weighted_mix(colors, [0.5, 0.5], space='srgb', premultiplied=premultiplied),
                Color.interpolate(colors, space='srgb', premultiplied=premultiplied)(0.5)
            )

    def test_weighted_mix_none_multiple_colors(self):
        """Test undefined channels across more than two colors."""

        colors = ['color(srgb 0.2 0 0 / 0.5)', 'color(srgb none 0 0)', 'color(srgb 0.8 0 0 / 0.25)']
        self.assertColorEqual(Color.weighted_mix(colors, space='srgb'), Color('srgb', [0.4, 0, 0], 0.58333))
        self.assertColorEqual(
            Color.weighted_mix(colors, space='srgb', premultiplied=False),
            Color('srgb', [0.5, 0, 0], 0.58333)
        )

    def test_weighted_mix_none_multiple_channels(self):
        """Test multiple undefined channels each use only the colors that define them."""

        colors = [
            'color(srgb 0.2 none 0.4)',
            'color(srgb none 0.6 none / 0.5)',
            'color(srgb 0.8 1 none)'
        ]
        self.assertColorEqual(
            Color.weighted_mix(colors, [1, 1, 2], space='srgb'),
            Color('srgb', [0.6, 0.92, 0.4], 0.875)
        )
        self.assertColorEqual(
            Color.weighted_mix(colors, [1, 1, 2], space='srgb', premultiplied=False),
            Color('srgb', [0.6, 0.86667, 0.4], 0.875)
        )

    def test_weighted_mix_undefined_alpha(self):
        """Test colors with an undefined alpha inherit the resulting alpha when premultiplying."""

        self.assertColorEqual(
            Color.weighted_mix(['color(srgb 0.2 0 0 / none)', 'color(srgb 0.8 0 0 / 0.5)'], [0.2, 0.8], space='srgb'),
            Color('srgb', [0.68, 0, 0], 0.5)
        )
        self.assertColorEqual(
            Color.weighted_mix(
                ['color(srgb 0.2 0 0 / 0.5)', 'color(srgb 0.9 0 0 / none)', 'color(srgb 0.8 0 0 / 0.25)'],
                space='srgb'
            ),
            Color('srgb', [0.56667, 0, 0], 0.375)
        )
        self.assertColorEqual(
            Color.weighted_mix(['color(srgb 0.2 0 0 / none)', 'color(srgb 0.8 0 0 / none)'], space='srgb'),
            Color('srgb', [0.5, 0, 0], NaN)
        )

    def test_weighted_mix_none_no_weight(self):
        """Test undefined channels inherit from the colors that define them, even if those colors have no weight."""

        cases = (
            # Zero weight
            ('oklab', 'oklab(0.7 0.15 0.08)', 'oklab(0.7 none 0.08)'),
            ('oklch', 'oklch(0.7 0.13 240)', 'oklch(0.7 0.13 none)'),
            ('oklab', 'oklab(0.7 0.15 0.08)', 'oklab(0.7 -0.12 0.08 / none)'),
            # Fully transparent
            ('oklab', 'oklab(0.7 0.15 0.08 / 0)', 'oklab(0.7 none 0.08)'),
            ('oklch', 'oklch(0.7 0.13 240 / 0)', 'oklch(0.7 none none)')
        )
        for space, c1, c2 in cases:
            for colors in ((c1, c2), (c2, c1)):
                for p in (0, 0.25, 0.5, 1):
                    for premultiplied in (True, False):
                        for hue in ('shorter', 'longer'):
                            kwargs = {'space': space, 'premultiplied': premultiplied, 'hue': hue}
                            with self.subTest(colors=colors, p=p, **kwargs):
                                self.assertColorEqual(
                                    Color.weighted_mix(colors, [1 - p, p], **kwargs).normalize(),
                                    Color(colors[0]).mix(colors[1], p, **kwargs).normalize(),
                                    none=True
                                )

    def test_weighted_mix_none_no_weight_multiple_colors(self):
        """Test inheriting from colors with no weight when mixing more than two colors."""

        # Colors with no weight are not considered if a color with weight defines the channel
        self.assertColorEqual(
            Color.weighted_mix(['oklab(0.6 0.1 0)', 'oklab(0.6 none 0)', 'oklab(0.6 0.2 0)'], [0, 1, 1]),
            Color('oklab(0.6 0.2 0)')
        )
        # If only colors with no weight define the channel, they contribute evenly
        self.assertColorEqual(
            Color.weighted_mix(['oklab(0.6 0.1 0)', 'oklab(0.6 none 0)', 'oklab(0.6 0.2 0)'], [0, 1, 0]),
            Color('oklab(0.6 0.15 0)')
        )
        self.assertColorEqual(
            Color.weighted_mix(
                ['oklch(0.6 0.1 0)', 'oklch(0.6 0.1 60)', 'oklch(0.6 0.1 none)'],
                [0, 0, 1],
                space='oklch'
            ),
            Color('oklch(0.6 0.1 30)')
        )

        # Hues are mixed in pairs, so an undefined hue inherits from the color it is paired with, regardless of weight,
        # and contributes that hue with its own weight.
        for colors in (
            ['oklch(0.6 0.1 0)', 'oklch(0.6 0.1 none)', 'oklch(0.6 0.1 240)'],
            ['oklch(0.6 0.1 none)', 'oklch(0.6 0.1 0)', 'oklch(0.6 0.1 240)']
        ):
            weights = [0 if c == 'oklch(0.6 0.1 0)' else 1 for c in colors]
            with self.subTest(colors=colors):
                self.assertColorEqual(
                    Color.weighted_mix(colors, weights, space='oklch'),
                    Color('oklch(0.6 0.1 300)')
                )

        # If nothing has weight, the color is undefined
        color = Color.weighted_mix(
            ['oklch(0.6 0.1 0)', 'oklch(0.6 0.1 60)'],
            [0, 0],
            space='oklch',
            out_space='oklch'
        )
        self.assertTrue(all(math.isnan(c) for c in color))

    def test_average_undefined_alpha(self):
        """Test average with colors that have an undefined alpha."""

        # Hues are weighted with the alpha the color inherits
        self.assertColorEqual(
            Color.average(['hsl(0 50% 50% / 0.5)', 'hsl(90 50% 50% / none)'], space='hsl'),
            Color('hsl(45 50% 50% / 0.5)')
        )
        self.assertColorEqual(
            Color.average(['hsl(0 50% 50% / 0.5)', 'hsl(90 50% 50% / none)'], space='hsl', premultiplied=False),
            Color('hsl(45 50% 50% / 0.5)')
        )

        # Non-premultiplied averaging ignores fully transparent colors, even those inheriting alpha
        self.assertColorEqual(
            Color.average(['color(srgb 1 0 0 / 0)', 'color(srgb 0 1 0 / none)'], space='srgb', premultiplied=False),
            Color('srgb', [NaN, NaN, NaN], 0),
            none=True
        )

    def test_average_hue_zero_weight(self):
        """Test hue is undefined if only fully transparent colors define it."""

        self.assertColorEqual(
            Color.average(['hsl(120 50% 50% / 0)', 'hsl(none 50% 50%)'], space='hsl'),
            Color('hsl(none 0 50 / 0.5)'),
            none=True
        )

    def test_average_hue_weight_underflow(self):
        """Test hue is undefined if the only color that defines it has a weight so small that it underflows to zero."""

        self.assertColorEqual(
            Color.average(['hsl(120 50% 50% / 1e-200)', 'hsl(none 50% 50%)'], [1e-200, 1], space='hsl'),
            Color('hsl(none 0 50)'),
            none=True
        )

    def test_spectral_weighted_mix_undefined_alpha(self):
        """Test that spectral weighted mix inherits alpha for undefined alpha, matching interpolation."""

        colors = ['color(srgb 0.2 0.4 0.6 / none)', 'color(srgb 0.8 0.3 0.1 / 0.5)']
        for method in ('spectral', 'spectral-continuous'):
            for weights in ([0.5, 0.5], [0.2, 0.8]):
                for premultiplied in (True, False):
                    result = Color.weighted_mix(
                        colors,
                        weights,
                        method=method,
                        premultiplied=premultiplied
                    )
                    expected = Color.interpolate(
                        colors,
                        space='xyz-d65',
                        method=method,
                        premultiplied=premultiplied
                    )(weights[1] / sum(weights))
                    self.assertColorEqual(result, expected)
                    self.assertEqual(result.alpha(), 0.5)

    def test_spectral_weighted_mix_undefined_channel(self):
        """Test that spectral weighted mix inherits undefined channels, matching interpolation."""

        colors = ['color(xyz-d65 none 0.4 0.3 / 0.5)', 'color(xyz-d65 0.3 0.3 0.2)']
        for method in ('spectral', 'spectral-continuous'):
            for premultiplied in (True, False):
                self.assertColorEqual(
                    Color.weighted_mix(colors, [0.2, 0.8], method=method, premultiplied=premultiplied),
                    Color.interpolate(
                        colors,
                        space='xyz-d65',
                        method=method,
                        premultiplied=premultiplied
                    )(0.8)
                )

    def test_spectral_weighted_mix_undefined_multiple_colors(self):
        """Test undefined values with more than two colors act as if they were filled with what they inherit."""

        colors = [
            'color(xyz-d65 0.2 0.3 0.4 / 0.5)',
            'color(xyz-d65 none 0.3 none / none)',
            'color(xyz-d65 0.6 0.3 0.1 / 0.25)'
        ]

        # Premultiplied: `x` and `z` are inherited from the colors defining them weighted by weight and alpha
        # while the alpha is inherited from the resulting alpha: (0.5 + 0.25) / 2 = 0.375.
        # X: (0.2 * 0.5 + 0.6 * 0.25) / (0.5 + 0.25) = 1/3
        # Z: (0.4 * 0.5 + 0.1 * 0.25) / (0.5 + 0.25) = 0.3
        for premultiplied, x, z in ((True, 1 / 3, 0.3), (False, 0.4, 0.25)):
            result = Color.weighted_mix(colors, method='spectral', premultiplied=premultiplied)
            expected = Color.weighted_mix(
                [
                    'color(xyz-d65 0.2 0.3 0.4 / 0.5)',
                    f'color(xyz-d65 {x} 0.3 {z} / 0.375)',
                    'color(xyz-d65 0.6 0.3 0.1 / 0.25)'
                ],
                method='spectral',
                premultiplied=premultiplied
            )
            self.assertColorEqual(result, expected)
            self.assertEqual(result.alpha(), 0.375)

    def test_spectral_weighted_mix_undefined_no_weight(self):
        """Test undefined values inherit from the colors that define them, even if those colors have no weight."""

        cases = (
            # Zero weight
            ('color(xyz-d65 0.4 0.35 0.2)', 'color(xyz-d65 none 0.3 0.6)'),
            ('color(xyz-d65 0.4 0.35 0.2)', 'color(xyz-d65 0.2 0.3 0.6 / none)'),
            # Fully transparent
            ('color(xyz-d65 0.4 0.35 0.2 / 0)', 'color(xyz-d65 none 0.3 0.6)')
        )
        for c1, c2 in cases:
            for colors in ((c1, c2), (c2, c1)):
                for p in (0, 0.25, 0.5, 1):
                    for premultiplied in (True, False):
                        for method in ('spectral', 'spectral-continuous'):
                            kwargs = {'method': method, 'premultiplied': premultiplied}
                            with self.subTest(colors=colors, p=p, **kwargs):
                                self.assertColorEqual(
                                    Color.weighted_mix(colors, [1 - p, p], **kwargs),
                                    Color(colors[0]).mix(colors[1], p, **kwargs),
                                    none=True
                                )

    def test_spectral_weighted_mix_undefined_no_weight_multiple_colors(self):
        """Test undefined values inherit evenly if only multiple colors with no weight define them."""

        self.assertColorEqual(
            Color.weighted_mix(
                [
                    'color(xyz-d65 0.2 0.3 0.4 / 0.2)',
                    'color(xyz-d65 0.4 0.3 0.2 / 0.6)',
                    'color(xyz-d65 none 0.3 0.3 / none)'
                ],
                [0, 0, 1],
                method='spectral'
            ),
            Color('color(xyz-d65 0.3 0.3 0.3 / 0.4)')
        )

    def test_spectral_weighted_mix_no_alpha_defined(self):
        """Test spectral weighted mix when no colors define alpha."""

        result = Color.weighted_mix(
            ['color(xyz-d65 0.2 0.3 0.4 / none)', 'color(xyz-d65 0.6 0.3 0.1 / none)'],
            method='spectral'
        )
        self.assertTrue(math.isnan(result.alpha()))
        self.assertColorEqual(
            result.set('alpha', 1),
            Color.weighted_mix(['color(xyz-d65 0.2 0.3 0.4)', 'color(xyz-d65 0.6 0.3 0.1)'], method='spectral')
        )

    def test_spectral_km_round_trip(self):
        """Test that very small reflectance values survive the round trip through Kubelka-Munk."""

        for r in (1.0, 0.5, 1e-3, 1e-8, 1e-12, spectral.EPSILON):
            with self.subTest(r=r):
                self.assertTrue(math.isclose(spectral.km_to_r(spectral.km_to_ks(r)), r, rel_tol=1e-12))

    def test_spectral_mix_xyz(self):
        """Test that mixing XYZ coordinates directly, as external tools do, matches interpolation."""

        for c1, c2 in (('orange', 'blue'), ('color(rec2020 0 1 0)', 'black')):
            a, b = Color(c1).convert('xyz-d65'), Color(c2).convert('xyz-d65')
            for method in ('spectral', 'spectral-continuous'):
                i = Color.interpolate([a, b], method=method)
                for t in (0, 0.3, 0.5, 1):
                    with self.subTest(c1=c1, c2=c2, method=method, t=t):
                        self.assertColorEqual(
                            Color('xyz-d65', spectral.spectral_mix(a[:-1], b[:-1], t)),
                            i(t).convert('xyz-d65')
                        )

    def test_spectral_no_luminance_continuous(self):
        """Test that mixing colors with no luminance does not jump due to a loss of precision."""

        colors = ['color(xyz-d65 0.4 0 0.2 / 0.5)', 'color(xyz-d65 0.2 0 0.6 / 0)']
        for p in (0.499, 0.5, 0.501):
            with self.subTest(p=p):
                result = Color(colors[0]).mix(colors[1], p, method='spectral')
                self.assertColorEqual(
                    result,
                    Color('xyz-d65', [-0.13566, -0.27133, -0.04522], 0.5 * (1 - p))
                )
                self.assertColorEqual(result, Color.weighted_mix(colors, [1 - p, p], method='spectral'))

    def test_spectral_weighted_mix_black(self):
        """Test that spectral weighted mix does not ignore black or other colors with no luminance."""

        # Matches the results of pairwise mixing
        self.assertColorEqual(
            Color.weighted_mix(['black', 'red'], method='spectral'),
            Color('color(xyz-d65 0.08226 0.04783 0.0175)')
        )
        self.assertColorEqual(
            Color.weighted_mix(['red', 'black'], method='spectral'),
            Color('color(xyz-d65 0.08226 0.04783 0.0175)')
        )
        self.assertColorEqual(
            Color.weighted_mix(['black', 'red'], [0.2, 0.8], method='spectral'),
            Color.interpolate(['black', 'red'], space='xyz-d65', method='spectral')(0.8)
        )
        self.assertColorEqual(
            Color.weighted_mix(['black', 'white'], method='spectral'),
            Color.interpolate(['black', 'white'], space='xyz-d65', method='spectral')(0.5)
        )

        # Mixing only black stays black
        self.assertColorEqual(
            Color.weighted_mix(['black', 'black', 'black'], method='spectral'),
            Color('color(xyz-d65 0 0 0)')
        )

    def test_spectral_weighted_mix_no_luminance(self):
        """Test spectral weighted mix with colors that have a luminance that is zero or less."""

        for colors in (
            ['color(xyz-d65 0.6412 0 0.0605)', 'color(xyz-d65 0.6412 0 0.0605)'],
            ['color(xyz-d65 0.6 0 0.1)', 'color(xyz-d65 0.2 0 0.3)'],
            ['color(xyz-d65 0.1 -0.05 0.1)', 'color(xyz-d65 0.4 0.4 0.4)']
        ):
            self.assertColorEqual(
                Color.weighted_mix(colors, method='spectral'),
                Color.interpolate(colors, space='xyz-d65', method='spectral')(0.5)
            )

