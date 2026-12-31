"""
Easing functions.

https://drafts.csswg.org/css-easing/#easing-functions
https://probablymarcus.com/blocks/2015/02/26/using-bezier-curves-as-easing-functions.html
https://en.wikipedia.org/wiki/Horner%27s_method
https://en.wikipedia.org/wiki/Newton%27s_method

Since we know that control points P0 and P3 are always (0, 0) and (1, 1) respectively,
we can simplify the Bezier algorithm to:

```
x(t) = x0(1 - t)3 + 3x1(1 - t)2t + 3x2(1 - t)t2 + x3t3
x'(t) = 3(1 - t)2(x1 - x0) + 6(1 - t)t(x2 - x1) + 3t2(x3 - x2)
```

Further, they can be simplified to (Horner's method).

```
x(t) = (((1 - 3x2 + 3x1)t + 3x2 - 6x1)t + 3x1)t
x'(t) = 3(1 - 3x2 + 3x1)t2 + 2(3x2 - 6x1)t + 3x1
```

This allows us to calculate coefficients:

```
cx = 3.0 * p1x;
bx = 3.0 * (p2x - p1x) - cx;
ax = 1.0 - cx - bx;
```

And end up with:

```
x(t) = axt3 + bxt2 + cxt
x'(t) = 3axt2 + 2bxt + cx
```

This greatly simplifies things and makes it faster.
"""
from __future__ import annotations
import functools
from . import algebra as alg
from collections.abc import Callable


def _bezier(a: float, b: float, c: float, y: float = 0.0) -> Callable[[float], float]:
    """
    Calculate the Bezier point.

    We know that P0 and P3 are always (0, 0) and (1, 1) respectively.
    Knowing this we can simplify the equation by precalculating them in.
    """

    return lambda x: a * x ** 3 + b * x ** 2 + c * x - y


def _solve_bezier(
    target: float,
    a: float,
    b: float,
    c: float
) -> float:
    """
    Solve curve to find a `t` that satisfies our desired `x` (target).

    The `target` is expected to be within the range of 0 - 1, this will yield a `t` within that same range.
    """

    # These Bezier curves are designed such that beyond the range 0 - 1 the response is linear,
    # so it is assumed that any values at or exceeding this range `x == t`
    if target <= 0.0 or target >= 1.0:
        return target

    roots = alg.solve_poly([a, b, c, -target])
    # Find value within range
    for r in roots:
        # Solution is well within range
        if 0 <= r <= 1:
            return r

    # Close to 0 and 1, rounding can push the root just out of range, or even cause it to be missed if the curve is
    # vertical at that end. `x` never decreases between 0 and 1, so the root can always be found with bisection.
    t, converged = alg.solve_bisect(0.0, 1.0, _bezier(a, b, c, target), maxiter=64, atol=alg.RTOL)
    if converged:
        return t

    # We should never hit this in normal situations
    raise ValueError(f'Could not find a solution for {a}t ** 3 + {b}t ** 2 + {c} = {target}')


def _extrapolate(t: float, p1: tuple[float, float], p2: tuple[float, float]) -> float:
    """
    Extrapolate using the tangent of the curve at the closest endpoint.

    The tangent passes through the endpoint and the closest control point that is not on that endpoint.
    If the tangent is vertical, there is no usable slope, so the output progress of the endpoint is returned.
    If both control points are on the endpoint, the curve is a straight line.

    This intentionally follows browsers and the web platform tests, not the text of the CSS specification.
    The specification uses the farther control point even when the closer one gives a vertical tangent, and
    does not account for both control points being on the endpoint.

    https://github.com/w3c/csswg-drafts/issues/4046
    """

    # Extrapolate from P3, P2 being the closest control point
    if t > 1:
        end = (1.0, 1.0)
        near, far = p2, p1

    # Extrapolate from P0, P1 being the closest control point
    else:
        end = (0.0, 0.0)
        near, far = p1, p2

    # Only a control point that is not on the endpoint can give a tangent
    point = near if near != end else far
    if point == end:
        slope = 1.0
    elif point[0] != end[0]:
        slope = (point[1] - end[1]) / (point[0] - end[0])
    else:
        return end[1]

    return end[1] + slope * (t - end[0])


def _calc_bezier(
    target: float,
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float]
) -> float:
    """
    Calculate the y value of the bezier curve with the given `x`.

    The value given is actually the target `x`. We need to find a
    `t` that satisfies the `x` so that we can find the `y`.
    """

    # Solve for `t` in relation to `x`
    t = _solve_bezier(target, a[0], b[0], c[0])

    # Extrapolate for `y` using the tangent at the closest endpoint
    if t > 1 or t < 0:
        return _extrapolate(t, p1, p2)

    # Use the found `t` to locate the `y`
    y = _bezier(a[1], b[1], c[1])(t)
    return y


def cubic_bezier(x1: float, y1: float, x2: float, y2: float) -> Callable[..., float]:
    """Return a cubic bezier easing function."""

    if x1 < 0 or x1 > 1 or x2 < 0 or x2 > 1:
        raise ValueError("Cubic Bezier requires 'x' values to be between 0 - 1")

    # Precalculate the coefficients for Horner's method
    cx = 3.0 * x1
    bx = 3.0 * (x2 - x1) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * y1
    by = 3.0 * (y2 - y1) - cy
    ay = 1.0 - cy - by

    return functools.partial(_calc_bezier, a=(ax, ay), b=(bx, by), c=(cx, cy), p1=(x1, y1), p2=(x2, y2))


def linear(t: float) -> float:
    """Linear."""

    return t


# CSS Easings Level 2
ease = cubic_bezier(0.25, 0.1, 0.25, 1.0)
ease_in = cubic_bezier(0.42, 0.0, 1.0, 1.0)
ease_out = cubic_bezier(0.0, 0.0, 0.58, 1.0)
ease_in_out = cubic_bezier(0.42, 0.0, 0.58, 1.0)
