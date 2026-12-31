"""
Handle spectral related things.

- Calculations colors from/to wavelengths.
"""
from __future__ import annotations
import math
from bisect import bisect_left
from functools import lru_cache
from itertools import pairwise
from . import algebra as alg
from . import util
from .types import Vector, VectorLike
from . import cat
from . import cmfs

WHITE = cat.WHITES['2deg']['E']

# Locus segments whose angles differ by less than this are considered flat (floating point noise)
FLAT_ANGLE = 1e-4


@lru_cache(maxsize=1)
def get_locus_angles(cmfs: cmfs.CMFs, white: VectorLike) -> tuple[Vector, float]:
    """Get the angles of the points and return list of angles and the offset we adjust the angles."""

    start = xy_to_angle(util.xyz_to_xyY(cmfs[cmfs.start])[:-1], white)
    return [
        xy_to_angle(util.xyz_to_xyY(cmfs[r])[:-1], white, start)
        for r in range(cmfs.start, cmfs.end + 1, cmfs.step)
    ], start


@lru_cache(maxsize=1)
def get_lowest_angles(cmfs: cmfs.CMFs, white: VectorLike) -> Vector:
    """
    Get the lowest angle reached by each point of the locus.

    Locus angles should always decrease, but there is noise in the flat, red end. The lowest angle never increases, so
    it can be searched. If an angle notably increases, a white point is likely outside the locus. No assumptions can be
    made about what comes after, so use negative infinity to ensure that point is never skipped.
    """

    locus = get_locus_angles(cmfs, white)[0]
    lowest = [locus[0]]
    for a, b in pairwise(locus):
        lowest.append(-math.inf if b - a >= FLAT_ANGLE else min(lowest[-1], b))
    return lowest


def compare_angle(f: float, cmfs: cmfs.CMFs, p: float, n: float, t: float, w: Vector, o: float) -> float:
    """Compare the calculated angle with the target."""

    return t - xy_to_angle(cmfs.xy(alg.lerp(p, n, f)), w, o)


def xy_to_angle(xy: VectorLike, white: VectorLike, offset: float = 0.0, invert: bool = False) -> float:
    """
    Translate xy to an angle with white being the origin.

    If offset is provided, make the angle relative to the offset angle.

    If invert is requested, we want to rotate the xy point 180 degrees.
    """

    norm = alg.subtract(xy, white, dims=alg.D1)
    if invert:
        norm = alg.multiply(norm, -1, dims=alg.D1_SC)
    if offset:
        angle = (alg.rect_to_polar(*norm)[1] - offset) % 360.0
    else:
        angle = alg.rect_to_polar(*norm)[1]
    if angle <= alg.ATOL:
        angle = 360.0
    return angle


def ray_line_intersect(
    a1: VectorLike,
    a2: VectorLike,
    b1: VectorLike,
    b2: VectorLike,
    abs_tol: float = alg.ATOL
) -> Vector | None:
    """Find the intersection of a 2D ray and line."""

    da = [a - b for a, b in zip(a2, a1)]
    db = [a - b for a, b in zip(b2, b1)]
    dp = [a - b for a, b in zip(a1, b1)]
    dap = [-da[1], da[0]]
    denom = alg.dot(dap, db, dims=alg.D1)
    # Parallel cases
    if abs(denom) < abs_tol:  # pragma: no cover
        return None
    t = alg.dot(dap, dp, dims=alg.D1) / denom
    # Check if intersection is within bounds
    if 0 <= t <= 1:
        # Intersect
        return alg.add(b1, alg.multiply(t, db, dims=alg.SC_D1), dims=alg.D1)
    return None  # pragma: no cover


def find_wavelength(target: float, cmfs: cmfs.CMFs, white: VectorLike) -> tuple[float, Vector] | None:
    """Find the wavelength, and its xy point, where the spectral locus is at the target angle."""

    locus, offset = get_locus_angles(cmfs, white)

    # Nothing can match until the locus gets close to the target angle, so skip everything before that.
    limit = target + 2 * FLAT_ANGLE
    first = bisect_left(get_lowest_angles(cmfs, white), True, key=lambda angle: angle <= limit)

    for i in range(max(first, 1), len(locus) - 1):
        a_prev = locus[i - 1]
        a_next = locus[i]

        # Skip if:
        # 1. Target is not between the two wavelengths.
        # 2. An exception to (1) is if the range overlaps due to floating point noise.
        #    Then we test if the target is larger than the previous when this overlap occurs.
        # 3. The locus is flat (no real angle change) across the segment, such as the red end, where
        #    the angles only differ by floating point noise, and the target is not within that noise.
        #    There is no solution to be found and it would just waste time trying to solve.
        if (
            (abs(a_prev - a_next) < FLAT_ANGLE and abs(target - a_prev) > FLAT_ANGLE) or
            not (a_prev >= target and (target > a_next or (a_next > target and a_next > a_prev)))
        ):
            continue

        # Linear interpolation of a non-linear curve will yield some offset from our current angle.
        # While the angle is likely to be "good enough", we can do better.
        # Go with the best approximation we can find.
        start = cmfs.start + i - 1
        f, converged = alg.solve_illinois(
            0,
            1,
            f=compare_angle,
            args=(cmfs, start, start + 1, target, white, offset)
        )

        # Noise in the flat, red end can prevent convergence, but a later segment may still have a solution.
        if converged:
            w = alg.lerp(start, start + 1, f)
            return w, cmfs.xy(w)

    return None


def closest_wavelength(
    xy: VectorLike,
    white: VectorLike = WHITE,
    reverse: bool = False,
    closest: bool = True
) -> tuple[float, Vector, Vector]:
    """
    Get the closest dominant wavelength.

    Both intersections are returned, even if the other is on the line of purple.
    The first point is always in the dominant direction. If the dominant cannot
    be found, the complementary will be used and indicated with a negative sign.

    If `reverse` is set, then the complementary wavelength is returned instead,
    with the points arranged favoring the complementary wavelength. If it cannot
    be found, the dominant wavelength is returned with a negative sign.

    If `closet` is set, wavelengths are rounded to the closest.
    """

    # Achromatic, no wavelength
    if all(abs(a - b) < alg.ATOL for a, b in zip(xy, white)):
        return math.nan, [math.nan, math.nan], [math.nan, math.nan]

    # Look for the intersection of the line drawn through the white point and the
    # current color with the spectral locus in the direction we care about.
    cmfs_ = cmfs.CIE_1931_2DEG
    white = tuple(white)
    offset = get_locus_angles(cmfs_, white)[1]
    found = find_wavelength(xy_to_angle(xy, white, offset, invert=reverse), cmfs_, white)
    if found is not None:
        w, intersect = found
        return alg.round_half_up(w) if closest else w, intersect, intersect

    # It must be on the line of purples, so use the wavelength in the opposite direction instead
    found = find_wavelength(xy_to_angle(xy, white, offset, invert=not reverse), cmfs_, white)

    # Unlikely catastrophic failure
    if found is None:  # pragma: no cover
        return math.nan, [math.nan, math.nan], [math.nan, math.nan]

    w, intersect = found
    purple = ray_line_intersect(white, xy, cmfs_.xy(cmfs_.start), cmfs_.xy(cmfs_.end))
    # Shouldn't happen, but just in case
    if purple is None:  # pragma: no cover
        purple = [math.nan, math.nan]
    return -alg.round_half_up(w) if closest else -w, purple, intersect


def wavelength_to_color(wavelength: float) -> Vector:
    """Return the XYZ value for the specified wavelength."""

    cmfs_ = cmfs.CIE_1931_2DEG
    if wavelength < cmfs_.start or wavelength > cmfs_.end:
        raise ValueError(f'{wavelength}nm exceeds the range of {cmfs_.start}nm - {cmfs_.end}nm')

    # Wavelength is within the CMFs
    return cmfs_[wavelength]
