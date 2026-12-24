"""Testing for ray tracing."""
import sys
import math
import os
import plotly.graph_objects as go
import plotly.io as io
import argparse
import json

sys.path.insert(0, os.getcwd())

import tools.gamut_3d_diagram as plt3d
from coloraide.gamut import fit_raytrace as fit
from coloraide.everything import ColorAll as Color
from coloraide import algebra as alg
from coloraide.channels import ANGLE_DEG


def raytrace(args):
    """Test ray tracing directly."""

    # Cast rays and find intersection with the defined box.
    data = []
    bmin = [float(v) for v in args.bmin.strip()[1:-1].split(',')]
    bmax = [float(v) for v in args.bmax.strip()[1:-1].split(',')]

    for ray in args.ray:
        start, end = ([float(v.strip()) for v in c.split(',')] for c in [r.strip()[1:-1] for r in ray.split('->')])
        intersect = fit.raytrace_box(start, end, bmin=bmin, bmax=bmax)
        print('Ray:', ray)
        print('Intersect:', intersect)
        px, py, pz = zip(start, end) if not intersect else zip(start, intersect, end)
        data.append(
            go.Scatter3d(
                x=px,
                y=py,
                z=pz,
                marker={"color": 'red' if not intersect else 'green', "size": 4}
            )
        )

    # Render box.
    xmin, ymin, zmin = bmin
    xmax, ymax, zmax = bmax
    data.append(
        go.Mesh3d(
            # 8 vertices of a cube
            x=[xmin, xmin, xmax, xmax, xmin, xmin, xmax, xmax],
            y=[ymin, ymax, ymax, ymin, ymin, ymax, ymax, ymin],
            z=[zmin, zmin, zmin, zmin, zmax, zmax, zmax, zmax],
            i=[7, 0, 0, 0, 4, 4, 6, 1, 4, 0, 3, 6],
            j=[3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3],
            k=[0, 7, 2, 3, 6, 7, 1, 6, 5, 5, 7, 2],
            opacity=0.3,
            color='#eeddff',
            flatshading = True
        )
    )
    data[-1].update(hoverinfo='skip')

    title = args.title if args.title else ''
    return go.Figure(
        layout={
            'title': title,
            'width': args.width,
            'height': args.height
        },
        data=data
    )


def to_perceptual(points, space, pspace):
    """Convert RGB points to rectangular coordinates in the perceptual space."""

    results = []
    for p in points:
        temp = Color(space, p).convert(pspace, norm=False)
        l, c1, c2 = temp._space.indexes()
        if temp._space.is_polar():
            h = temp[c2]
            if temp._space.channels[c2] != ANGLE_DEG:
                h *= 360 / temp._space.channels[c2].high
            x, y = alg.polar_to_rect(temp[c1], h)
            results.append([x, y, temp[l]])
        else:
            results.append([temp[c1], temp[c2], temp[l]])
    return results


def is_off_path(coords, point, start, end, l, c, h, half_turn):
    """Check if the last correction shows that ray tracing has not settled on the chroma reduction path."""

    dh = (coords[h] - start[h] + half_turn) % (2 * half_turn) - half_turn
    return (
        abs(coords[l] - point[l]) +
        abs(coords[c] - point[c]) +
        abs(dh / half_turn * math.pi * coords[c])
    ) > fit.PATH_TOLERANCE * (abs(start[l] - end[l]) + abs(start[c] - end[c]))


def simulate_raytrace_gamut_mapping(args):
    """Simulate gamut mapping with ray tracing."""

    points = []
    path = []
    solution = []
    color = Color(args.gamut_color)

    gmap = json.loads(args.gmap)
    gmap['method'] = 'raytrace'
    rays = gmap.get('rays', 4)

    mode = args.gamut_perspective
    pspace = gmap.get('pspace', 'oklch')
    adaptive = gmap.get('adaptive', 0.0)
    adaptive_mode = gmap.get('adaptive_mode', fit.HUE_INDEPENDENT)

    space = args.gamut_rgb

    cs = color.CS_MAP[space]

    coerced = False
    if not isinstance(cs, fit.Prism) or isinstance(cs, fit.Luminant):
        coerced = True
        cs = fit.coerce_to_rgb(cs)

    mx = cs.CHANNELS[0].high

    linear = cs.linear()
    if linear and linear in color.CS_MAP:
        subtractive = cs.SUBTRACTIVE
        cs = color.CS_MAP[linear]
        if subtractive != cs.SUBTRACTIVE:
            mx = color.new(space, [cs.CHANNELS[0].low] * 3).convert(linear, in_place=True)[0]
        else:
            mx = color.new(space, [mx] * 3).convert(linear, in_place=True)[0]
        space = linear
    mn = cs.CHANNELS[0].low

    print('Target RGB Space:', space)
    print('Perceptual Space', pspace)

    # The fast path for Oklab/OkLCh does not check for a failure to converge
    recover = not (pspace in fit.CSS_FAST_PATH and not coerced and hasattr(cs, fit.TO_RGB))

    bmax = [mx] * 3
    bmin = [mn] * 3

    orig = color.space()
    mapcolor = color.convert(pspace, norm=False) if orig != pspace else color.clone().normalize(nans=False)
    polar = color.CS_MAP[pspace].is_polar()
    achroma = mapcolor.clone()
    first = mapcolor.clone()

    if polar:
        l, c, h = mapcolor._space.indexes()
        achroma[c] = 0.0
    else:
        l, a, b = mapcolor._space.indexes()
        achroma[a] = 0.0
        achroma[b] = 0.0

    if adaptive:
        max_light = color.new('xyz-d65', fit.WHITE).convert(pspace, in_place=True)[l]
        achroma[l] = fit.adaptive_lightness(
            color,
            pspace,
            args.gamut_rgb,
            (mapcolor[l], *((mapcolor[c], mapcolor[h]) if polar else alg.rect_to_polar(mapcolor[a], mapcolor[b]))),
            max_light,
            adaptive,
            adaptive_mode
        )

    anchor = cs.from_base(achroma.convert(space)[:-1]) if coerced else achroma.convert(space)[:-1]
    anchor = fit.project_onto(anchor, bmax, bmin)

    if anchor == bmax:
        color.update(space, cs.to_base(bmax) if coerced else bmax, mapcolor[-1])
        points.append(first.convert(space)[:-1])
        points.append(color.convert(space)[:-1])
        points.append(anchor)
    elif anchor == bmin:
        color.update(space, cs.to_base(bmin) if coerced else bmin, mapcolor[-1])
        points.append(first.convert(space)[:-1])
        points.append(color.convert(space)[:-1])
        points.append(anchor)
    else:
        print('Initial:', mapcolor)
        print('Anchor:', achroma.convert(pspace), '\n----')

        if polar:
            start = mapcolor[:-1]
            end = achroma[:-1]
        else:
            start = fit.to_polar(mapcolor[:-1], a, b)
            end = fit.to_polar(achroma[:-1], a, b)
            end[b] = start[b]

        low = mn + 1e-12
        high = mx + 1e-12

        mapcolor.convert(space, in_place=True)
        last = mapcolor[:-1]
        if any(mn > x or x > mx for x in last):
            for i in range(rays):
                if i:
                    mapcolor.convert(pspace, in_place=True, norm=False)
                    print('Uncorrected:', mapcolor)

                    coords = mapcolor[:-1]
                    if adaptive:
                        c1, c2 = (c, h) if polar else (a, b)
                        if not polar:
                            fit.to_polar(coords, c1, c2)
                        point = fit.project_onto(coords, start, end)

                        # Ray tracing is not converging, so directly solve for the intersection
                        half_turn = mapcolor._space.channels[c2].high * 0.5 if polar else 180.0
                        if recover and (
                            point == start or
                            (i == rays - 1 and is_off_path(coords, point, start, end, l, c1, c2, half_turn))
                        ):
                            print('Failed to converge on ray:', i + 1)
                            coords = fit.solve_path(
                                mapcolor, pspace, space, start, end, c1, c2, polar, mn, mx, cs if coerced else None
                            )
                            for step in range(101):
                                p = [alg.lerp(s, e, step / 100) for s, e in zip(start, end)]
                                if not polar:
                                    fit.to_rect(p, c1, c2)
                                path.append(color.new(pspace, p).convert(space)[:-1])
                            if coords:
                                last = cs.to_base(coords) if coerced else coords
                                solution.append(last)
                            print('Solved:', coords)
                            mapcolor.convert(space, in_place=True)[:-1] = last
                            break

                        mapcolor[:-1] = point if polar else fit.to_rect(point, c1, c2)

                    else:
                        coords[l] = start[l]
                        if polar:
                            coords[h] = start[h]
                        else:
                            fit.to_polar(coords, a, b)
                            coords[b] = start[b]
                            fit.to_rect(coords, a, b)
                        mapcolor[:-1] = coords

                    print('Corrected:', mapcolor)
                    mapcolor.convert(space, in_place=True)
                    print('Corrected RGB:', mapcolor, '\n----')

                coords = cs.from_base(mapcolor[:-1]) if coerced else mapcolor[:-1]
                print('-->', anchor, coords)
                intersection = fit.raytrace_box(anchor, coords, bmin=bmin, bmax=bmax)
                print('===', intersection)

                if not intersection:
                    mapcolor[:-1] = last
                    break

                if i and all(low < x < high for x in coords):
                    anchor = coords

                points.append(mapcolor[:-1])
                points.append(intersection)
                points.append(anchor)
                mapcolor[:-1] = last = cs.to_base(intersection) if coerced else intersection

        print('Final:', mapcolor.convert(pspace, norm=False))
        if coerced:
            mapcolor[:-1] = cs.to_base([max(mn, min(mx, x)) for x in cs.from_base(mapcolor[:-1])])
        else:
            mapcolor[:-1] = [max(mn, min(mx, x)) for x in mapcolor[:-1]]
        color.update(mapcolor)
        print('Clipped RGB:', color.convert(space))

    if mode == 'perceptual':
        points = to_perceptual(points, space, pspace)
        path = to_perceptual(path, space, pspace)
        solution = to_perceptual(solution, space, pspace)

    x, y, z = zip(*points) if points else ([], [], [])
    data = []
    i = 0
    while i < len(x):
        data.append(
            go.Scatter3d(
                x=x[i:i + 3],
                y=y[i:i + 3],
                z=z[i:i + 3],
                marker={"color": 'black', "size": 2},
                showlegend=False
            )
        )
        i += 3

    # Show the path that was solved, and the solution, if ray tracing did not converge
    if path:
        x, y, z = zip(*path)
        data.append(
            go.Scatter3d(x=x, y=y, z=z, mode='lines', line={"color": 'red', "width": 4}, showlegend=False)
        )
    if solution:
        x, y, z = zip(*solution)
        data.append(
            go.Scatter3d(x=x, y=y, z=z, mode='markers', marker={"color": 'red', "size": 5}, showlegend=False)
        )

    # Plot the color space
    fig = plt3d.plot_gamut_in_space(
        space if mode == 'rgb' else pspace,
        {args.gamut_rgb: {'opacity': 0.2, 'resolution': 10 if mode == 'rgb' else 100}},
        title=args.title,
        gmap=gmap,
        size=(args.width, args.height)
    )

    fig.add_traces(data)

    if args.gamut_interp:
        plt3d.plot_interpolation(
            fig,
            space if mode == 'rgb' else pspace,
            first.serialize() + ';' + achroma.serialize(),
            {"method": "linear", "hue": "shorter", "steps": 100, "space": pspace},
            gmap,
            False,
            False,
            (),
            opacity=0.5
        )

    return fig


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        prog='plot_raytrace.py', description='Plot ray tracing.'
    )
    # Flag arguments
    parser.add_argument(
        '--bmax',
        '-B',
        default='(1,1,1)',
        help="Max axis aligned box point in the form `(x, y, z)`, default is (1, 1, 1)."
    )
    parser.add_argument(
        '--bmin',
        '-b',
        default='(0,0,0)',
        help="Min axis aligned box point in the form `(x, y, z)`, default is (0, 0, 0)."
    )
    parser.add_argument(
        '--ray', '-r', action='append', help="Ray described in the form (x1,y1,z1)->(x2,y2,z2)."
    )
    parser.add_argument(
        '--gamut-rgb', default='srgb', help="RGB space to gamut map within."
    )
    parser.add_argument(
        '--gamut-color', help="Color to gamut map."
    )
    parser.add_argument(
        '--gamut-interp', action='store_true', help="Show interpolation of color along constant lightness and hue."
    )
    parser.add_argument(
        '--gamut-perspective', default='rgb', help="Display from which perspective: rgb - perceptual"
    )
    parser.add_argument(
        '--gmap',
        default='{}',
        help='Options to pass to the gamut mapping method (JSON string).'
    )
    parser.add_argument(
        '--title', '-t', help="Title."
    )
    parser.add_argument('--height', '-H', type=int, default=800, help="Diagram height.")
    parser.add_argument('--width', '-W', type=int, default=800, help="Diagram width.")
    parser.add_argument('--output', '-o', default='', help='Output file.')
    args = parser.parse_args()

    if args.gamut_color:
        fig = simulate_raytrace_gamut_mapping(args)
    else:
        fig = raytrace(args)


    # Show or save the data as an image, etc.
    if fig:
        if args.output:
            filetype = os.path.splitext(args.output)[1].lstrip('.').lower()
            if filetype == 'html':
                with open(args.output, 'w') as f:
                    f.write(io.to_html(fig))
            elif filetype == 'json':
                io.write_json(fig, args.output)
            else:
                with open(args.output, 'wb') as f:
                    f.write(fig.to_image(format=filetype, width=args.width, height=args.height))
        else:
            fig.show('browser')
