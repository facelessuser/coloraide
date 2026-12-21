"""
YCbCr color space.

These spaces are display-referred: the non-linear R'G'B' signal is interpreted with the
ITU-R BT.1886 reference display EOTF (via `rec709`), not the camera OETF defined in BT.709.

Rec. 709
- https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf

Reference display EOTF (BT.1886)
- https://www.itu.int/dms_pubrec/itu-r/rec/bt/r-rec-bt.1886-0-201103-i!!pdf-e.pdf

Matrix derivation and approach
- https://www.itu.int/rec/T-REC-H.Sup18-201710-I
"""
from __future__ import annotations
import math
from .. import util
from ..channels import Channel
from ..types import Vector
from ..spaces import Luminant, Prism, Labish, Space
from ..cat import WHITES
from .. import algebra as alg

BT709 = (0.2126, 0.0722)
# Tolerance for floating point noise around rounding ties, as a fraction of the normalized signal.
# It is scaled by each channel's code scale, so it covers the same noise at any bit depth
# (1e-9 of a code for 8 bit full range).
TIE_TOL = 1e-9 / 255


class Environment:
    """Environment."""

    def __init__(
        self,
        *,
        k: tuple[float, float] = BT709,
        standard: bool = False,
        bit_depth: int = 8
    ) -> None:
        """Initialize."""

        # Construct the transformation matrix
        kr, kb = k
        kg = 1 - kr - kb
        self.rgb_to_ycbcr = [
            [kr, kg, kb],
            [-kr / (2 * (1 - kb)), -kg / (2 * (1 - kb)), 0.5],
            [0.5, -kg / (2 * (1 - kr)), -kb / (2 * (1 - kr))]
        ]
        self.ycbcr_to_rgb = alg.inv(self.rgb_to_ycbcr)

        self.max_integer_size = (1 << bit_depth) - 1
        self.standard = standard

        # Standard form which removes negative values and adds headroom/footroom
        if standard:
            self.y_scale = 219 * (1 << (bit_depth - 8))  # type: float
            self.y_offset = 1 << (bit_depth - 4)  # type: float
            self.c_scale = 224 * (1 << (bit_depth - 8))  # type: float
            self.c_offset = 1 << (bit_depth - 1)  # type: float

        # Removes negative values but extends values to full range without adding headroom/footroom
        # The default form cannot be in unsigned integer form and must be shifted
        else:
            self.y_scale = self.max_integer_size
            self.y_offset = 0
            self.c_scale = self.max_integer_size
            self.c_offset = 1 << (bit_depth - 1)

        # Calculate minimum and maximum ranges for color channels
        self.y_range = [self.y_offset + 0 * self.y_scale, self.y_offset + 1 * self.y_scale]
        self.c_range = [self.c_offset + -0.5 * self.c_scale, self.c_offset + 0.5 * self.c_scale]
        self.c_middle = self.digital_round(self.c_range[0] + (self.c_range[1] - self.c_range[0]) / 2)

        # Tie tolerances in code values
        self.y_tie_tol = TIE_TOL * self.y_scale
        self.c_tie_tol = TIE_TOL * self.c_scale

    def digital_round(self, x: float) -> float:
        """
        Apply digital rounding and clamp to integer range.

        Rounding is applied such that half values are rounding towards positive or negative infinity
        depending on the number's sign. Rounding defined in ITU-R BT.2100.

        - https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2100-3-202502-I!!PDF-E.pdf

        Clamping is applied to keep the value within the target integer type. Clamping first
        allows infinite values to be handled. Since the clamped value is never negative,
        the BT.2100 rounding simplifies to `floor(x + 0.5)`.

        Undefined values (NaN) are passed through unaltered and are resolved later.
        """

        if math.isnan(x):
            return x
        return math.floor(alg.clamp(x, 0, self.max_integer_size) + 0.5)

    def encode_round(self, x: float, tie_tol: float) -> float:
        """
        Apply digital rounding when encoding without hiding values beyond the integer range.

        Uses the ITU-R BT.2100 rounding. Values within half a code of the integer range are
        snapped to the nearest valid code, as they are only beyond the range due to rounding
        (e.g. a full range chroma of 0.5 encodes to 255.5 in 8 bit). Values further out are
        left beyond the range so that they can be detected as out of gamut and gamut mapped.

        Values within `tie_tol` (in code values) below a half code are treated as the half code,
        so floating point noise does not flip how ties are rounded (e.g. a gamut mapped chroma of
        exactly -0.5).

        Undefined and infinite values are passed through unaltered.
        """

        if not math.isfinite(x):
            return x
        mx = self.max_integer_size
        if -0.5 - tie_tol <= x <= mx + 0.5 + tie_tol:
            return math.floor(alg.clamp(x, 0, mx) + 0.5 + tie_tol)
        return int(alg.sign(x) * math.floor(abs(x) + 0.5 + tie_tol))


class YPbPr(Labish, Space):
    """YPbPr class."""

    ENV: Environment
    CHANNELS = (
        Channel("y", 0.0, 1.0, bound=True),
        Channel("cb", -0.5, 0.5, bound=True),
        Channel("cr", -0.5, 0.5, bound=True)
    )
    CHANNEL_ALIASES = {
        'luma': 'y'
    }

    def lightness_name(self) -> str:
        """Get lightness name."""

        return "y"

    def is_achromatic(self, coords: Vector) -> bool:
        """Check if color is achromatic."""

        return alg.rect_to_polar(coords[1], coords[2])[0] < util.ACHROMATIC_THRESHOLD_SM

    def to_base(self, coords: Vector) -> Vector:
        """To base from oRGB."""

        return alg.matmul(self.ENV.ycbcr_to_rgb, coords, dims=alg.D2_D1)

    def from_base(self, coords: Vector) -> Vector:
        """From base to oRGB."""

        return alg.matmul(self.ENV.rgb_to_ycbcr, coords, dims=alg.D2_D1)


class YCbCr(Luminant, Prism, Space):
    """Y'CbCr color class."""

    ENV: Environment

    CHANNEL_ALIASES = {
        'lightness': 'y'
    }

    def lightness_name(self) -> str:
        """Get lightness name."""

        return "y"

    def is_achromatic(self, coords: Vector) -> bool:
        """Check if color is achromatic."""

        return coords[1] == coords[2] == self.ENV.c_middle

    def to_base(self, coords: Vector) -> Vector:
        """To base from oRGB."""

        env = self.ENV
        co = env.c_offset
        cs = env.c_scale
        coords = [
            (coords[0] - env.y_offset) / env.y_scale,
            (coords[1] - co) / cs,
            (coords[2] - co) / cs,
        ]
        return alg.matmul(env.ycbcr_to_rgb, coords, dims=alg.D2_D1)

    def from_base(self, coords: Vector) -> Vector:
        """From base to oRGB."""

        env = self.ENV
        co = env.c_offset
        cs = env.c_scale
        coords = alg.matmul(env.rgb_to_ycbcr, coords, dims=alg.D2_D1)
        coords = [
            env.y_offset + coords[0] * env.y_scale,
            co + coords[1] * cs,
            co + coords[2] * cs,
        ]
        return [
            env.encode_round(coords[0], env.y_tie_tol),
            env.encode_round(coords[1], env.c_tie_tol),
            env.encode_round(coords[2], env.c_tie_tol)
        ]


class YPbPr709(YPbPr):
    """YPbPr color class using Rec. 709."""

    BASE = 'rec709'
    NAME = "ypbpr709"
    SERIALIZE = ("--ypbpr709",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(k=BT709)
    GAMUT_CHECK = 'rec709'


class YCbCr709Bit8(YCbCr):
    """YCbCr color class using Rec. 709 (8 bit)."""

    BASE = 'rec709'
    NAME = "ycbcr709-8bit"
    SERIALIZE = ("--ycbcr709-8bit",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(bit_depth=8, standard=True)
    K = BT709
    CHANNELS = (
        Channel("y", ENV.y_range[0], ENV.y_range[1], nans=ENV.y_range[0], bound=True, limit=ENV.digital_round),
        Channel("cb", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round),
        Channel("cr", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round)
    )
    GAMUT_CHECK = 'rec709'


class YCbCr709Bit10(YCbCr):
    """YCbCr color class using Rec. 709 (10 bit)."""

    BASE = 'rec709'
    NAME = "ycbcr709-10bit"
    SERIALIZE = ("--ycbcr709-10bit",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(bit_depth=10, standard=True)
    K = BT709
    CHANNELS = (
        Channel("y", ENV.y_range[0], ENV.y_range[1], nans=ENV.y_range[0], bound=True, limit=ENV.digital_round),
        Channel("cb", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round),
        Channel("cr", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round)
    )
    GAMUT_CHECK = 'rec709'

