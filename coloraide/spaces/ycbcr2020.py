"""
YCbCr color space.

These spaces are display-referred: the non-linear R'G'B' signal is interpreted with the
ITU-R BT.1886 reference display EOTF (via `rec2020`), not the camera OETF defined in BT.2020.

Rec. 2020
- https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf

Reference display EOTF (BT.1886)
- https://www.itu.int/dms_pubrec/itu-r/rec/bt/r-rec-bt.1886-0-201103-i!!pdf-e.pdf
"""
from __future__ import annotations
from .ycbcr709 import YPbPr, YCbCr, Environment
from ..channels import Channel
from ..cat import WHITES

BT2020 = (0.2627, 0.0593)


class YPbPr2020(YPbPr):
    """YPbPr color class using Rec. 709."""

    BASE = 'rec2020'
    NAME = "ypbpr2020"
    SERIALIZE = ("--ypbpr2020",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(k=BT2020)
    GAMUT_CHECK = 'rec2020'


class YCbCr2020Bit10(YCbCr):
    """Y'CbCr color class using Rec. 2020 (10 bit)."""

    BASE = 'rec2020'
    NAME = "ycbcr2020-10bit"
    SERIALIZE = ("--ycbcr2020-10bit",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(k=BT2020, bit_depth=10, standard=True)
    CHANNELS = (
        Channel("y", ENV.y_range[0], ENV.y_range[1], nans=ENV.y_range[0], bound=True, limit=ENV.digital_round),
        Channel("cb", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round),
        Channel("cr", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round)
    )
    GAMUT_CHECK = 'rec2020'


class YCbCr2020Bit12(YCbCr):
    """Y'CbCr color class using Rec. 2020 (12 bit)."""

    BASE = 'rec2020'
    NAME = "ycbcr2020-12bit"
    SERIALIZE = ("--ycbcr2020-12bit",)
    WHITE = WHITES['2deg']['D65']
    ENV = Environment(k=BT2020, bit_depth=12, standard=True)
    CHANNELS = (
        Channel("y", ENV.y_range[0], ENV.y_range[1], nans=ENV.y_range[0], bound=True, limit=ENV.digital_round),
        Channel("cb", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round),
        Channel("cr", ENV.c_range[0], ENV.c_range[1], nans=ENV.c_offset, bound=True, limit=ENV.digital_round)
    )
    GAMUT_CHECK = 'rec2020'
