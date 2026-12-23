"""Test chromatic adaptation."""
from coloraide.everything import ColorAll as Color
from coloraide import cat
from coloraide import util as cutil
from . import util
import pytest


class TestCAT(util.ColorAssertsPyTest):
    """Test CAT."""

    @pytest.mark.parametrize(
        'method,cat1,cat2',
        [
            ('bradford', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('von-kries', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('xyz-scaling', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('cat02', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('cmccat97', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('sharp', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('cmccat2000', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50']),
            ('cat16', cat.WHITES['2deg']['D65'], cat.WHITES['2deg']['D50'])

        ]
    )
    def test_cat(self, method, cat1, cat2):
        """Test CAT methods."""

        c1 = Color('white').convert('xyz-d65')
        c2 = Color('xyz-d50', c1.chromatic_adaptation(cat1, cat2, c1[:-1], method=method))
        c3 = Color('xyz-d65', c2.chromatic_adaptation(cat2, cat1, c2[:-1], method=method))
        self.assertColorEqual(c1, c3)
        self.assertColorEqual(c2, Color('xyz-d50', cutil.xy_to_xyz(cat2)))

    @pytest.mark.parametrize('method', ['bradford', 'cat02', 'cmccat97', 'sharp', 'cmccat2000', 'cat16'])
    def test_equal_energy_response(self, method):
        """Test that sharpened matrices have a response of about `[1, 1, 1]` for equal energy white."""

        for row in Color.CAT_MAP[method].MATRIX:
            assert sum(row) == pytest.approx(1, abs=1e-3)

    def test_cmccat97_low_temperature(self):
        """Test that CMCCAT97 matches Bradford, even with a very warm white point."""

        w1 = (0.5267, 0.4133)
        w2 = cat.WHITES['2deg']['D65']
        xyz = [0.2, 0.3, 0.4]
        self.assertEqual(
            Color.chromatic_adaptation(w1, w2, xyz, method='cmccat97'),
            Color.chromatic_adaptation(w1, w2, xyz, method='bradford')
        )
