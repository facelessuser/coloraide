"""Everything and the kitchen sink."""
from __future__ import annotations
from .color import Color as Base
from .spaces.din99o import DIN99o
from .spaces.lch99o import LCh99o
from .spaces.luv import Luv
from .spaces.lchuv import LChuv
from .spaces.hsluv import HSLuv
from .spaces.hpluv import HPLuv
from .spaces.okhsl import Okhsl
from .spaces.okhsv import Okhsv
from .spaces.oklrab import Oklrab
from .spaces.oklrch import OkLrCh
from .spaces.hsi import HSI
from .spaces.ipt import IPT
from .spaces.igpgtg import IgPgTg
from .spaces.cmy import CMY
from .spaces.cmyk import CMYK
from .spaces.xyy import xyY
from .spaces.xyb import XYB
from .spaces.hunter_lab import HunterLab
from .spaces.prismatic import Prismatic
from .spaces.rlab import RLAB
from .spaces.orgb import oRGB
from .spaces.aces2065_1 import ACES20651
from .spaces.acescg import ACEScg
from .spaces.acescc import ACEScc
from .spaces.acescct import ACEScct
from .spaces.cam02 import CAM02JMh
from .spaces.cam02_ucs import CAM02UCS, CAM02LCD, CAM02SCD
from .spaces.cam16 import CAM16JMh
from .spaces.cam16_ucs import CAM16UCS, CAM16LCD, CAM16SCD
from .spaces.hellwig import HellwigJMh, HellwigHKJMh
from .spaces.zcam import ZCAMJMh
from .spaces.scam import sCAMJMh
from .spaces.sucs import sUCS
from .spaces.hct import HCT
from .spaces.munsell import Munsell
from .spaces.ucs import UCS
from .spaces.rec709 import Rec709
from .spaces.rec709_oetf import Rec709OETF
from .spaces.ryb import RYB, RYBBiased
from .spaces.cubehelix import Cubehelix
from .spaces.rec2020_oetf import Rec2020OETF
from .spaces.msh import Msh
from .spaces.helmgen import Helmgen
from .spaces.helmgenlch import Helmgenlch
from .spaces.helmlab_metric import HelmlabMetric
from .spaces.evenlab import Evenlab
from .spaces.evenlch import Evenlch
from .spaces.evenlab_uniform import EvenlabUniform
from .distance.delta_e_99o import DE99o
from .distance.delta_e_cam16 import DECAM16
from .distance.delta_e_cam02 import DECAM02
from .distance.delta_e_hct import DEHCT
from .distance.delta_e_helmlab import DEHelmlab
from .distance.delta_e_evenlab import DEEvenlab
from .gamut.fit_hct_chroma import HCTChroma
from .gamut.fit_oklch_cubic import OkLChCubic
from .interpolate.catmull_rom import CatmullRom
from .interpolate.spectral import Spectral, SpectralContinuous
from .contrast.lstar import LstarContrast
from .cat import VonKries, XYZScaling, CAT02, CMCCAT97, Sharp, CMCCAT2000, CAT16
from .color import ColorMatch
from .interpolate import stop, hint
from .algebra import NaN

__all__ = ('ColorAll', 'ColorMatch', 'stop', 'hint', 'NaN')


class ColorAll(Base):
    """Color with all plugins."""


ColorAll.register(
    [
        # Spaces
        Rec709(),
        Rec709OETF(),
        DIN99o(),
        LCh99o(),
        Luv(),
        LChuv(),
        Okhsl(),
        Okhsv(),
        Oklrab(),
        OkLrCh(),
        HSLuv(),
        HPLuv(),
        HSI(),
        IPT(),
        IgPgTg(),
        CMY(),
        CMYK(),
        xyY(),
        XYB(),
        HunterLab(),
        Prismatic(),
        RLAB(),
        oRGB(),
        ACES20651(),
        ACEScg(),
        ACEScc(),
        ACEScct(),
        CAM02JMh(),
        CAM02UCS(),
        CAM02LCD(),
        CAM02SCD(),
        CAM16JMh(),
        CAM16UCS(),
        CAM16SCD(),
        CAM16LCD(),
        HellwigJMh(),
        HellwigHKJMh(),
        HCT(),
        Munsell(),
        UCS(),
        RYB(),
        RYBBiased(),
        Cubehelix(),
        ZCAMJMh(),
        Rec2020OETF(),
        Msh(),
        sCAMJMh(),
        sUCS(),
        Helmgen(),
        HelmlabMetric(),
        Helmgenlch(),
        Evenlab(),
        Evenlch(),
        EvenlabUniform(),

        # Delta E
        DE99o(),
        DECAM16(),
        DECAM02(),
        DEHCT(),
        DEHelmlab(),
        DEEvenlab(),

        # Gamut Mapping
        HCTChroma(),
        OkLChCubic(),

        # CAT
        VonKries(),
        XYZScaling(),
        CAT02(),
        CMCCAT97(),
        Sharp(),
        CMCCAT2000(),
        CAT16(),

        # Interpolation
        CatmullRom(),
        Spectral(),
        SpectralContinuous(),

        # Contrast
        LstarContrast()
    ]
)
