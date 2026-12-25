"""
Calculate Evenlab matrices with 64 bit precision.

https://meetevenlab.vercel.app/details.html

The conversion code Evenlab publishes uses matrices rounded to 10 decimal places. Rounding
leaves some rows not summing to 1, so white is only achromatic to about 10 digits.

The same page also gives the short definition the matrices are derived from:

```
l = X + 0.3651 Y - 0.1559 Z
y = Y
s = 0.01537 X + 0.3778 Y + Z
(each divided by its value at white)

a0 = 3.935 (f(l) - f(y)) - 0.6056 (f(y) - f(s))
b0 = 0.2014 (f(l) - f(y)) + 1.881 (f(y) - f(s))
```

We treat these short values as exact and derive everything else from them. Dividing each row by
its response to white forces white to `[1, 1, 1]`, and inverses are calculated, not transcribed.
Nothing is re-fitted: rounding our results to 10 places gives back the published matrices.
"""
import sys
import os

sys.path.insert(0, os.getcwd())

import tools.calc_xyz_transform as xyzt
from coloraide import algebra as alg

# Linear sRGB to XYZ using the same D65 white point as the rest of ColorAide
RGB_TO_XYZ = xyzt.get_matrix(xyzt.white_d65, 'srgb')[0]

# Published definition: XYZ to un-normalized `lys`
M0 = [
    [1.0, 0.3651, -0.1559],
    [0.0, 1.0, 0.0],
    [0.01537, 0.3778, 1.0]
]

# Published definition: `[f(l) - f(y), f(y) - f(s)]` to `[a0, b0]`
DIFF_TO_AB = [
    [3.935, -0.6056],
    [0.2014, 1.881]
]

# Normalize each row by its response to white. These are what ColorAide uses.
XYZ_TO_LYS = alg.divide(M0, alg.outer(alg.matmul(M0, xyzt.white_d65), alg.ones(3)))
LYS_TO_XYZ = alg.inv(XYZ_TO_LYS)

# Combine with the RGB transform. This is the form Evenlab publishes, used to verify our results.
SRGBL_TO_LYS = alg.matmul(XYZ_TO_LYS, RGB_TO_XYZ)
LYS_TO_SRGBL = alg.inv(SRGBL_TO_LYS)

# Inverse: `[a0, b0]` to `[f(l) - f(y), f(y) - f(s)]`
AB_TO_DIFF = alg.inv(DIFF_TO_AB)

# Matrices as published, only used to verify our results
PUBLISHED_SRGBL_TO_LYS = [
    [0.4250511451, 0.5237604429, 0.0511884120],
    [0.2126390059, 0.7151686788, 0.0721923154],
    [0.0715536254, 0.2665478040, 0.6618985705]
]
PUBLISHED_LYS_TO_SRGBL = [
    [3.7132950976, -2.7231328360, 0.0098377385],
    [-1.1086074284, 2.2705141366, -0.1619067083],
    [0.0450176967, -0.6199598375, 1.5749421408]
]
PUBLISHED_AB_TO_DIFF = [
    [0.2500098741, 0.0804922806],
    [-0.0267687340, 0.5230137452]
]


def matches(calculated, published):
    """Check that the calculated matrix rounds to the published matrix."""

    return all(round(c, 10) == p for r1, r2 in zip(calculated, published) for c, p in zip(r1, r2))


if __name__ == "__main__":
    print('===== XYZ D65 -> lys =====')
    alg.pprint(XYZ_TO_LYS)
    print('===== lys -> XYZ D65 =====')
    alg.pprint(LYS_TO_XYZ)

    for name, matrix, published in (
        ('sRGB Linear -> lys', SRGBL_TO_LYS, PUBLISHED_SRGBL_TO_LYS),
        ('lys -> sRGB Linear', LYS_TO_SRGBL, PUBLISHED_LYS_TO_SRGBL),
        ('[a0, b0] -> [f(l) - f(y), f(y) - f(s)]', AB_TO_DIFF, PUBLISHED_AB_TO_DIFF)
    ):
        print(f'===== {name} =====')
        alg.pprint(matrix)
        print('row sums - 1:', [sum(r) - 1 for r in matrix] if len(matrix) == 3 else 'n/a')
        print('rounds to published values:', matches(matrix, published))
