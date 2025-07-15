# Color Spaces

ColorAide aims to support all the color spaces and models currently offered in modern CSS, such as sRGB, Display P3,
CIELab, Oklab, etc. We also include a number of color spaces that are not available in CSS.

ColorAide registers a subset of the offered color spaces by [default](#default-color-spaces). But additional color
spaces can be registered by subclassing the `Color` object and then registering any [additional](#color-space-map)
required plugins, such as color spaces.

> [!tip] Everything but the Kitchen Sink
> It is not generally recommended to register all possible color spaces (and plugins in general). The suggested
> approach is to cherry pick additional color spaces as needed by simply subclassing `Color` and then registering the
> desired plugins, but if desired `coloraide.everything.ColorAll` already includes all plugins and can be imported to
> get access to every supported plugin.

## Default Color Spaces

While ColorAide supports a lot of color spaces, it is rare that a user would ever need every color space implemented by
ColorAide available at all times, so to keep the Color object lighter, and color matching logic quicker, the
`coloraide.Color` object does not register all color spaces by default.

&nbsp;                                   | &nbsp;                                           | Default Color\ Spaces           | &nbsp;                                       | &nbsp;
---------------------------------------- | ------------------------------------------------ | ------------------------------- | -------------------------------------------- | -----
[XYZ\ D65](./xyz_d65.md)                 | [XYZ\ D50](./xyz_d50.md)                         | [Linear sRGB](./srgb_linear.md) | [Linear Display\ P3](./display_p3_linear.md) | [Linear A98\ RGB](./a98_rgb_linear.md)
[Linear Rec.\ 2020](./rec2020_linear.md) | [Linear ProPhoto\ RGB](./prophoto_rgb_linear.md) | [sRGB](./srgb.md)               | [Display\ P3](./display_p3.md)               | [A98\ RGB](./a98_rgb.md)
[Rec.\ 2020](./rec2020.md)               | [ProPhoto\ RGB](./prophoto_rgb.md)               | [HSL](./hsl.md)                 | [HSV](./hsv.md)                              | [HWB](./hwb.md)
[Lab](./lab.md)                          | [LCh](./lch.md)                                  | [Lab\ D65](./lab_d65.md)        | [LCh\ D65](./lch_d65.md)                     | [Oklab](./oklab.md)
[OkLCh](./oklch.md)                      | [Jzazbz](./jzazbz.md)                            | [JzCzhz](./jzczhz.md)           | [ICtCp](./ictcp.md)                          | [Rec.\ 2100\ HLG](./rec2100_hlg.md)
[Rec.\ 2100\ PQ](./rec2100_pq.md)        | [Linear\ Rec.\ 2100](./rec2100_linear.md)        |                                 |                                              |

## Color Space Map

When registering a plugin, it is important that all required plugins in the conversion path are registered as well.
Below we've provided a diagram of all available color spaces and how they translate to one another.

Click any of the color spaces to jump to the related documentation.

/// html | div.data-search-exclude
```diagram
%%{init: {"flowchart": {"useMaxWidth": true}}}%%
flowchart LR

    xyz-d65 --- srgb-linear
        srgb-linear --- rec709
        srgb-linear --- rec709-oetf
            rec709-oetf --- ycbcr-709
        srgb-linear --- xyb
        srgb-linear --- srgb
            srgb --- hsl
            srgb --- hsv
               hsv --- hwb
            srgb --- cmy
                cmy --- cmyk
            srgb --- ryb
            srgb --- ryb-biased

            srgb --- cubehelix
            srgb --- hsi
            srgb --- orgb
            srgb --- prismatic
            srgb --- sycc

    xyz-d65 --- display-p3-linear --- display-p3

    xyz-d65 --- rec2020-linear
        rec2020-linear --- rec2020
        rec2020-linear --- rec2020-oetf
            rec2020-oetf --- ycbcr-2020
        rec2020-linear --- rec2100-linear
            rec2100-linear --- rec2100-pq
            rec2100-linear --- rec2100-hlg

    xyz-d65 --- a98-rgb-linear --- a98-rgb

    xyz-d65 --- xyz-d50 --- prophoto-rgb-linear --- prophoto-rgb

    xyz-d50 --- lab --- lch

    xyz-d65 --- lab-d65 --- lch-d65
        lab-d65 --- msh

    xyz-d65 --- oklab --- oklch
        oklab --- okhsl
        oklab --- okhsv
        oklab --- oklrab --- oklrch

    xyz-d65 --- jzazbz --- jzczhz

    xyz-d65 --- ictcp

    xyz-d65 --- luv --- lchuv
        luv --- hsluv
        luv --- hpluv

    xyz-d65 --- din99o --- lch99o

    xyz-d65 --- cam02-jmh
        cam02-jmh --- cam02-ucs
        cam02-jmh --- cam02-scd
        cam02-jmh --- cam02-lcd

    xyz-d65 --- cam16-jmh
        cam16-jmh --- cam16-ucs
        cam16-jmh --- cam16-scd
        cam16-jmh --- cam16-lcd

    xyz-d65 --- hellwig-jmh

    xyz-d65 --- hellwig-hk-jmh

    xyz-d65 --- hct

    xyz-d65 --- helmlab-metric

    xyz-d65 --- helmgen --- helmgenlch

    xyz-d65 --- sucs

    xyz-d65 --- scam-jmh

    xyz-d65 --- aces2065-1

    xyz-d65 --- acescg --- acescc
        acescg --- acescct

    xyz-d65 --- hunter-lab

    xyz-d65 --- ipt

    xyz-d65 --- igpgtg

    xyz-d65 --- rlab

    xyz-d65 --- ucs

    xyz-d65 --- xyy

    xyz-d65 --- zcam-jmh

    xyz-d65 --- munsell

    a98-rgb(A98 RGB)
    a98-rgb-linear(Linear A98 RGB)
    aces2065-1(ACES2065-1)
    acescc(ACEScc)
    acescct(ACEScct)
    acescg(ACEScg)
    cam02-jmh(CAM02 JMh)
    cam02-lcd(CAM02 LCD)
    cam02-scd(CAM02 SCD)
    cam02-ucs(CAM02 UCS)
    cam16-jmh(CAM16 JMh)
    cam16-lcd(CAM16 LCD)
    cam16-scd(CAM16 SCD)
    cam16-ucs(CAM16 UCS)
    cmy(CMY)
    cmyk(CMYK)
    cubehelix(Cubehelix)
    din99o(DIN99o)
    display-p3(Display P3)
    display-p3-linear(Linear Display P3)
    hct(HCT)
    hellwig-hk-jmh(Hellwig H-K JMh)
    hellwig-jmh(Hellwig JMh)
    helmgen(Helmgen)
    helmgenlch(Helmgenlch)
    helmlab-metric(Helmlab Metric)
    hpluv(HPLuv)
    hsi(HSI)
    hsl(HSL)
    hsluv(HSLuv)
    hsv(HSV)
    hunter-lab(Hunter Lab)
    hwb(HWB)
    ictcp(ICtCp)
    igpgtg(IgPgTg)
    ipt(IPT)
    jzazbz(Jzazbz)
    jzczhz(JzCzhz)
    lab(Lab)
    lab-d65(Lab D65)
    lch(LCh)
    lch-d65(LCh D65)
    lch99o(DIN99o LCh)
    lchuv(LChuv)
    luv(Luv)
    msh(Msh)
    okhsl(Okhsl)
    okhsv(Okhsv)
    oklab(Oklab)
    oklch(OkLCh)
    oklrab(Oklrab)
    oklrch(OkLrCh)
    orgb(oRGB)
    prismatic(Prismatic)
    prophoto-rgb(ProPhoto RGB)
    prophoto-rgb-linear(Linear ProPhoto RGB)
    rec2020(Rec. 2020)
    rec2020-linear(Linear Rec. 2020)
    rec2020-oetf(Rec. 2020 OETF)
    rec2100-hlg(Rec. 2100 HLG)
    rec2100-linear(Linear Rec. 2100)
    rec2100-pq(Rec. 2100 PQ)
    rec709(Rec. 709)
    rec709-oetf(Rec. 709 OETF)
    rlab(RLAB)
    ryb(RYB)
    ryb-biased(RYB Biased)
    srgb(sRGB)
    srgb-linear(Linear sRGB)
    scam-jmh(sCAM JMh)
    sucs(sUCS)
    ucs(CIE 1960 UCS)
    xyb(XYB)
    xyy(xyY)
    xyz-d50(XYZ D50)
    xyz-d65(XYZ D65)
    zcam-jmh(ZCAM JMh)
    munsell(Munsell)
    sycc(sYCC)
    ycbcr-709(Y'CbCr ITU-R BT.709)
    ycbcr-2020(Y'CbCr ITU-R BT.2020)

    click a98-rgb "./a98_rgb/" _self
    click a98-rgb-linear "./a98_rgb_linear/" _self
    click aces2065-1 "./aces2065_1/" _self
    click acescc "./acescc/" _self
    click acescct "./acescct/" _self
    click acescg "./acescg/" _self
    click cam02-jmh "./cam02/" _self
    click cam02-lcd "./cam02_lcd/" _self
    click cam02-scd "./cam02_scd/" _self
    click cam02-ucs "./cam02_ucs/" _self
    click cam16-jmh "./cam16/" _self
    click cam16-lcd "./cam16_lcd/" _self
    click cam16-scd "./cam16_scd/" _self
    click cam16-ucs "./cam16_ucs/" _self
    click cmy "./cmy/" _self
    click cmyk "./cmyk/" _self
    click cubehelix "./cubehelix/" _self
    click din99o "./din99o/" _self
    click display-p3 "./display_p3/" _self
    click display-p3-linear "./display_p3_linear/" _self
    click hct "./hct/" _self
    click hellwig-hk-jmh "./hellwig/" _self
    click hellwig-jmh "./hellwig/" _self
    click helmgen "./helmgen/" _self
    click helmgenlch "./helmgenlch/" _self
    click helmlab-metric "./helmlab_metric/" _self
    click hpluv "./hpluv/" _self
    click hsi "./hsi/" _self
    click hsl "./hsl/" _self
    click hsluv "./hsluv/" _self
    click hsv "./hsv/" _self
    click hunter-lab "./hunter_lab/" _self
    click hwb "./hwb/" _self
    click ictcp "./ictcp/" _self
    click igpgtg "./igpgtg/" _self
    click ipt "./ipt/" _self
    click jzazbz "./jzazbz/" _self
    click jzczhz "./jzczhz/" _self
    click lab "./lab/" _self
    click lab-d65 "./lab_d65/" _self
    click lch "./lch/" _self
    click lch-d65 "./lch_d65/" _self
    click lch99o "./lch99o/" _self
    click lchuv "./lchuv/" _self
    click luv "./luv/" _self
    click msh "./msh/" _self
    click okhsl "./okhsl/" _self
    click okhsv "./okhsv/" _self
    click oklab "./oklab/" _self
    click oklch "./oklch/" _self
    click oklrab "./oklrab" _self
    click oklrch "./oklrch" _self
    click orgb "./orgb/" _self
    click prismatic "./prismatic/" _self
    click prophoto-rgb "./prophoto_rgb/" _self
    click prophoto-rgb-linear "./prophoto_rgb_linear/" _self
    click rec2020 "./rec2020/" _self
    click rec2020-linear "./rec2020_linear/" _self
    click rec2020-oetf "./rec2020_oetf/" _self
    click rec2100-hlg "./rec2100_hlg/" _self
    click rec2100-linear "./rec2100_linear/" _self
    click rec2100-pq "./rec2100_pq/" _self
    click rec709 "./rec709/" _self
    click rec709-oetf "./rec709_oetf" _self
    click rlab "./rlab/" _self
    click ryb "./ryb/" _self
    click ryb-biased "./ryb/" _self
    click srgb "./srgb/" _self
    click srgb-linear "./srgb_linear/" _self
    click scam-jmh "./scam/" _self
    click sucs "./sucs" _self
    click ucs "./ucs/" _self
    click xyb "./xyb/" _self
    click xyy "./xyy/" _self
    click xyz-d50 "./xyz_d50/" _self
    click xyz-d65 "./xyz_d65/" _self
    click zcam-jmh "./zcam/" _self
    click munsell "./munsell/" _self
    click sycc "./sycc/" _self
    click ycbcr-709 "./ycbcr_709/" _self
    click ycbcr-2020 "./ycbcr-2020/" _self
```
///

## Supported Color Space IDs

As an easy reference, this table contains all the color space names and their associated IDs that are used to specify
a specific color space for conversion or otherwise.

Color Space                                     | ID
----------------------------------------------- | --------
[A98 RGB](./a98_rgb.md)                         | `a98-rgb`
[ACES 2065-1](./aces2065_1.md)                  | `aces2065-1`
[ACEScc](./acescc.md)                           | `acescc`
[ACEScct](./acescct.md)                         | `acescct`
[ACEScg](./acescg.md)                           | `acescg`
[CAM02 JMh](./cam02.md)                         | `cam02-jmh`
[CAM02 LCD](./cam02_lcd.md)                     | `cam02-lcd`
[CAM02 SCD](./cam02_scd.md)                     | `cam02-scd`
[CAM02 UCS](./cam02_ucs.md)                     | `cam02-ucs`
[CAM16 JMh](./cam16.md)                         | `cam16-jmh`
[CAM16 LCD](./cam16_lcd.md)                     | `cam16-lcd`
[CAM16 SCD](./cam16_scd.md)                     | `cam16-scd`
[CAM16 UCS](./cam16_ucs.md)                     | `cam16-ucs`
[CMY](./cmy.md)                                 | `cmy`
[CMYK](./cmyk.md)                               | `cmyk`
[Cubehelix](./cubehelix.md)                     | `cubehelix`
[DIN99o LCh](./lch99o.md)                       | `lch99o`
[DIN99o](./din99o.md)                           | `din99o`
[Display P3](./display_p3.md)                   | `display-p3`
[HCT](./hct.md)                                 | `hct`
[Hellwig H-K JMh](./hellwig.md)                 | `hellwig-hk-jmh`
[Hellwig JMh](./hellwig.md)                     | `hellwig-jmh`
[Helmgen](./helmgen.md)                         | `helmgen`
[Helmgenlch](./helmgenlch.md)                   | `helmgenlch`
[Helmlab](./helmlab_metric.md)                  | `helmlab-metric`
[HPLuv](./hpluv.md)                             | `hpluv`
[HSI](./hsi.md)                                 | `hsi`
[HSL](./hsl.md)                                 | `hsl`
[HSLuv](./hsluv.md)                             | `hsluv`
[HSV](./hsv.md)                                 | `hsv`
[Hunter Lab](./hunter_lab.md)                   | `hunter-lab`
[HWB](./hwb.md)                                 | `hwb`
[ICtCp](./ictcp.md)                             | `ictcp`
[IgPgTg](./igpgtg.md)                           | `igpgtg`
[IPT](./ipt.md)                                 | `ipt`
[Jzazbz](./jzazbz.md)                           | `jzazbz`
[JzCzhz](./jzczhz.md)                           | `jzczhz`
[Lab (D50)](./lab.md)                           | `lab`
[Lab (D65)](./lab_d65.md)                       | `lab-d65`
[LCh (D50)](./lch.md)                           | `lch`
[LCH (D65)](./lch_d65.md)                       | `lch-d65`
[Linear A98 RGB](./a98_rgb_linear.md)           | `a98-rgb-linear`
[Linear Display P3](./display_p3_linear.md)     | `display-p3-linear`
[Linear ProPhoto RGB](./prophoto_rgb_linear.md) | `prophoto-rgb-linear`
[Linear Rec. 2020](./rec2020_linear.md)         | `rec2020-linear`
[Linear Rec. 2100](./rec2100_linear.md)         | `rec2100-linear`
[Linear sRGB](./srgb_linear.md)                 | `srgb-linear`
[Luv LCh](./lchuv.md)                           | `lchuv`
[Luv](./luv.md)                                 | `luv`
[Msh](./msh.md)                                 | `msh`
[Munsell](./munsell.md)                         | `munsell`
[Okhsl](./okhsl.md)                             | `okhsl`
[Okhsv](./okhsv.md)                             | `okhsv`
[Oklab](./oklab.md)                             | `oklab`
[OkLCh](./oklch.md)                             | `oklch`
[Oklrab](./oklrab.md)                           | `oklrab`
[OkLrCh](./oklrch.md)                           | `oklrch`
[oRGB](./orgb.md)                               | `orgb`
[Prismatic](./prismatic.md)                     | `prismatic`
[ProPhoto RGB](./prophoto_rgb.md)               | `prophoto-rgb`
[Rec. 2020](./rec2020.md)                       | `rec2020`
[Rec. 2020 OETF](./rec2020_oetf.md)             | `rec2020-oetf`
[Rec. 2100 HLG](./rec2100_hlg.md)               | `rec2100-hlg`
[Rec. 2100 PQ](./rec2100_pq.md)                 | `rec2100-pq`
[Rec. 709](./rec709.md)                         | `rec709`
[Rec. 709 OETF](./rec709_oetf.md)               | `rec709-oetf`
[RLAB](./rlab.md)                               | `rlab`
[RYB](./ryb.md)                                 | `ryb`
[RYB Biased](./ryb.md)                          | `ryb-biased`
[sRGB](./srgb.md)                               | `srgb`
[sCAM JMh](./scam.md)                           | `scam-jmh`
[sUCS](./sucs.md)                               | `sucs`
[sYCC](./sycc.md)                               | `sycc`
[UCS](./ucs.md)                                 | `ucs`
[XYB](./xyb.md)                                 | `xyb`
[xyY](./xyy.md)                                 | `xyy`
[XYZ (D50)](./xyz_d50.md)                       | `xyz-d50`
[XYZ (D65)](./xyz_d65.md)                       | `xyz-d65`
[Y'CbCr ITU-R BT.2020](./ycbcr_2020)            | `ycbcr-2020`
[Y'CbCr ITU-R BT.709](./ycbcr_709)              | `ycbcr-709`
[ZCAM JMh](./zcam.md)                           | `zcam-jmh`
