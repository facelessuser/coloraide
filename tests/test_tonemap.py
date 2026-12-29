"""Test tone mapping."""
import itertools
import math
import pytest
from coloraide import Color
from coloraide import util as cutil
from coloraide.spaces.rec2100_pq import Rec2100PQ
from coloraide.tonemap import ToneMap
from . import util

METHODS = ['bt2390', 'reinhard']
APPLY = ['max', 'luminance', 'channels']


def nits(value):
    """Create a gray with the given luminance."""

    return Color('rec2020-linear', [value / 203] * 3)


class TestToneMap(util.ColorAssertsPyTest):
    """Test tone mapping."""

    @pytest.mark.parametrize('apply', APPLY)
    @pytest.mark.parametrize('method', METHODS)
    @pytest.mark.parametrize('source,target', [(1000, 203), (4000, 203), (10000, 100), (4000, 1000), (300, 203)])
    def test_curve(self, source, target, method, apply):
        """Black stays black, the peak becomes the target's, and the order of brightness never changes."""

        values = [source * i / 500 for i in range(501)]
        results = [nits(v).tonemap(source, target, method=method, apply=apply)['g'] * 203 for v in values]
        assert results[0] == 0
        assert math.isclose(results[-1], target, rel_tol=1e-6)
        assert all(a < b for a, b in itertools.pairwise(results))
        assert all(r <= v * (1 + 1e-9) for r, v in zip(results, values))

    @pytest.mark.parametrize('method', METHODS)
    def test_beyond_source(self, method):
        """Anything brighter than the source's peak ends up at the target's peak."""

        assert math.isclose(nits(5000).tonemap(1000, method=method)['g'], 1, rel_tol=1e-6)

    @pytest.mark.parametrize('method', METHODS)
    @pytest.mark.parametrize('source', [100, 203])
    def test_already_fits(self, source, method):
        """Nothing changes if the source is not brighter than the target."""

        self.assertColorEqual(Color('orange').tonemap(source, method=method), Color('orange'))

    def test_below_knee(self):
        """BT.2390 does not touch dark colors, not even undefined channels."""

        color = Color('oklch', [0.3, 0, math.nan])
        self.assertColorEqual(color.clone().tonemap(1000), color, none=True)

    def test_default_target(self):
        """The default target is SDR white."""

        color = Color('rec2020-linear', [5, 2.5, 0.5])
        self.assertColorEqual(color.clone().tonemap(1000), color.clone().tonemap(1000, 203))

    def test_default_white(self):
        """SDR white is 203 by default."""

        color = Color('rec2020-linear', [5, 2.5, 0.5])
        self.assertColorEqual(color.clone().tonemap(1000), color.clone().tonemap(1000, white=203))

    def test_white_is_target(self):
        """The default target follows SDR white."""

        color = Color('rec2020-linear', [5, 2.5, 0.5])
        self.assertColorEqual(color.clone().tonemap(1000, white=100), color.clone().tonemap(1000, 100, white=100))
        gray = Color('rec2020-linear', [10] * 3)
        self.assertColorEqual(gray.tonemap(1000, white=100), Color('rec2020-linear', [1] * 3))

    @pytest.mark.parametrize('options', [{}, {'blend': 0.25}, {'apply': 'luminance'}, {'apply': 'channels'}])
    @pytest.mark.parametrize('method', METHODS)
    @pytest.mark.parametrize('white', [80, 100, 300])
    def test_white(self, white, method, options):
        """The same light gives the same result, no matter where a color space places SDR white."""

        class PQ(Rec2100PQ):
            """PQ with a different SDR white."""

            NAME = 'pq'
            SERIALIZE = ('--pq',)

            def to_base(self, coords):
                """To base."""

                return [c / white for c in cutil.eotf_st2084(coords)]

            def from_base(self, coords):
                """From base."""

                return cutil.inverse_eotf_st2084([max(c * white, 0.0) for c in coords])

        class Custom(Color):
            """Custom."""

        Custom.register(PQ())

        for coords in ([0.75, 0.65, 0.5], [0.3, 0.85, 0.6], [0.2, 0.1, 0.15]):
            expected = Color('rec2100-pq', coords).tonemap(4000, 400, method=method, **options)
            result = Custom('pq', coords).tonemap(4000, 400, white=white, method=method, **options)
            for a, b in zip(result[:-1], expected[:-1]):
                assert math.isclose(a, b, abs_tol=1e-9)

    @pytest.mark.parametrize('apply', ['max', 'luminance'])
    @pytest.mark.parametrize('method', METHODS)
    def test_ratio(self, method, apply):
        """Scaling all channels the same does not alter chromaticity."""

        color = Color('rec2020-linear', [4, 2, 0.5])
        for a, b in zip(color.xy(), color.clone().tonemap(1000, method=method, apply=apply).xy()):
            self.assertCompare(a, b)

    @pytest.mark.parametrize('method', METHODS)
    def test_blend(self, method):
        """Blending goes from `max` to `channels`, fades colors, and doesn't alter the brightest channel."""

        color = Color('rec2020-linear', [4, 2, 0.5])
        results = [color.clone().tonemap(1000, method=method, blend=i / 4) for i in range(5)]
        self.assertColorEqual(results[0], color.clone().tonemap(1000, method=method, apply='max'))
        self.assertColorEqual(results[-1], color.clone().tonemap(1000, method=method, apply='channels'))
        self.assertColorEqual(results[0], color.clone().tonemap(1000, method=method))
        for a, b in itertools.pairwise(results):
            self.assertCompare(a['r'], b['r'])
            assert a['g'] < b['g'] and a['b'] < b['b']

    @pytest.mark.parametrize('apply', ['luminance', 'channels'])
    def test_blend_only_max(self, apply):
        """Blending only affects `max`."""

        color = Color('rec2020-linear', [4, 2, 0.5])
        self.assertColorEqual(
            color.clone().tonemap(1000, apply=apply, blend=0.5),
            color.clone().tonemap(1000, apply=apply)
        )

    @pytest.mark.parametrize('blend', [0, 0.25, 0.5, 1])
    @pytest.mark.parametrize('method', METHODS)
    def test_blend_gray(self, method, blend):
        """Blending does not alter grays, and never exceeds the target."""

        self.assertColorEqual(
            nits(500).tonemap(1000, method=method, blend=blend), nits(500).tonemap(1000, method=method)
        )
        color = Color('rec2020-linear', [4.9, 4, 0]).tonemap(1000, method=method, blend=blend)
        assert max(color[:-1]) <= 1 + 1e-9

    def test_before_fit(self):
        """A bright color can keep its hue if tone mapped before gamut mapping."""

        color = Color('rec2020-linear', [5, 2.5, 0.5])
        self.assertColorEqual(color.clone().fit('srgb').convert('srgb'), Color('white'), hex=True)
        fit = color.clone().tonemap(1000).fit('srgb')
        assert fit.in_gamut('srgb')
        assert abs(fit['r'] - fit['b']) > 0.1

    def test_negative(self):
        """Colors outside the working space don't cause issues."""

        for apply in APPLY:
            color = Color('rec2020-linear', [-0.2, 4, 0]).tonemap(1000, apply=apply)
            assert color['r'] < 0
            assert all(math.isfinite(c) for c in color)

    def test_in_place(self):
        """Space and alpha are preserved, and the color itself is updated."""

        color = Color('rec2100-pq', [0.75, 0.6, 0.5], 0.5)
        assert color.tonemap(1000) is color
        assert color.space() == 'rec2100-pq'
        assert color.alpha() == 0.5
        assert color['r'] < 0.75

    def test_space(self):
        """The working space matters when not using luminance."""

        color = Color('rec2020-linear', [4, 1, 0.2])
        self.assertColorNotEqual(color.clone().tonemap(1000), color.clone().tonemap(1000, space='srgb-linear'))
        self.assertColorEqual(
            color.clone().tonemap(1000, apply='luminance'),
            color.clone().tonemap(1000, apply='luminance', space='srgb-linear')
        )

    def test_bad_method(self):
        """Test bad method."""

        with pytest.raises(ValueError):
            Color('red').tonemap(1000, method='bad')

    def test_bad_apply(self):
        """Test bad apply."""

        with pytest.raises(ValueError):
            Color('red').tonemap(1000, apply='bad')

    def test_plugin(self):
        """Test registering, overriding the default, and removing a plugin."""

        class Half(ToneMap):
            """Cut light in half."""

            NAME = 'half'

            def tonemap(self, color, source, target, **kwargs):
                """Tone map."""

                color[:-1] = [c / 2 for c in color[:-1]]

        class Custom(Color):
            """Custom."""

            TONEMAP = 'half'

        Custom.register(Half())
        assert 'half' not in Color.TONEMAP_MAP
        self.assertColorEqual(Custom('srgb-linear', [1, 1, 1]).tonemap(1000), Custom('srgb-linear', [0.5] * 3))
        Custom.deregister('tonemap:half')
        with pytest.raises(ValueError):
            Custom('red').tonemap(1000)
