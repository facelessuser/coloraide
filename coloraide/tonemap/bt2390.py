"""
Tone map using the EETF that was introduced in Report ITU-R BT.2390.

Darker colors are left alone, and everything above the knee is smoothly rolled off with a Hermite spline. This is done
in PQ. The black level is assumed to be zero for both the source and target, so there is no black level lift.

The EETF is no longer part of BT.2390, and can now be found in Annex 5 of Report ITU-R BT.2408.

https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2408-9-2026-PDF-E.pdf
"""
from __future__ import annotations
from . import ToneCurve
from .. import util


class BT2390(ToneCurve):
    """BT.2390 EETF."""

    NAME = 'bt2390'

    def curve(self, value: float, source: float, target: float) -> float:
        """Apply the curve."""

        pq, peak, limit = util.inverse_eotf_st2084([value, source, target])

        # Normalize such that the source's peak is 1
        e = pq / peak
        limit /= peak

        # Leave anything below the knee alone
        knee = max(1.5 * limit - 0.5, 0.0)
        if e <= knee:
            return value

        t = (e - knee) / (1 - knee)
        t2 = t ** 2
        t3 = t ** 3
        e = (
            (2 * t3 - 3 * t2 + 1) * knee +
            (t3 - 2 * t2 + t) * (1 - knee) +
            (-2 * t3 + 3 * t2) * limit
        )
        return util.eotf_st2084([e * peak])[0]
