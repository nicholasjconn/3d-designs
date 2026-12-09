"""Printable wall insert and lid gasket profiles for the lift-off feeder."""

import manifold3d as m
import numpy as np


GROOVE_DEPTH = 1.42
GASKET_PROUD = .60

FACE_GROOVE = [
    (25.45,-.08),(28.05,-.08),(28.05,0),(27.91,.15),(27.91,1.22),
    (27.87,1.34),(27.77,GROOVE_DEPTH),(25.20,GROOVE_DEPTH),
    (25.10,1.36),(25.06,1.25),(25.06,.96),(25.67,.34),(25.67,.20),(25.45,0),
]
FACE_GASKET = [
    (25.29,GROOVE_DEPTH),(27.57,GROOVE_DEPTH),(27.76,1.23),(27.70,1.05),
    (27.34,.75),(26.96,.43),(26.85,.14),(26.82,-.22),(26.92,-.49),
    (26.92,-GASKET_PROUD),(26.07,-GASKET_PROUD),(26.07,-.49),(26.09,-.22),
    (26.04,.16),(26.02,.40),(25.61,.81),(25.16,1.15),(25.16,1.23),
]


def wall_insert(bench, stem, wall_x):
    """Reproduce the earlier unequal-ear quarter-turn mount."""
    cylinder, along_x = bench['cylinder'], bench['along_x']
    turn, push = 90, 1.08
    first, last = wall_x + 4.30, wall_x + 8.90

    def tube(radius, start, end):
        return along_x(cylinder(radius, start, end))

    def sector(inner, outer, angle, width, start, end):
        theta = np.deg2rad(90 + np.linspace(angle - width / 2, angle + width / 2, 49))
        outer_arc = np.column_stack((outer * np.cos(theta), outer * np.sin(theta)))
        inner_arc = np.column_stack((inner * np.cos(theta), inner * np.sin(theta)))[::-1]
        return along_x(m.CrossSection([np.vstack((outer_arc, inner_arc))])
                       .extrude(end - start).translate([0, 0, start]))

    insert = stem + tube(9.09, wall_x - .06, last)
    socket = tube(9.59, wall_x - .14, last + push + .34)
    socket += tube(10.68, first + push - .045, last + push + .25)
    for angle, width in ((12, 78), (192, 60)):
        insert += sector(8.94, 10.47, angle, width, first, last)
        socket += sector(9.43, 10.68, angle - turn, width + 4.2,
                         wall_x - .15, first + push + .065)
        socket += sector(9.43, 10.68, angle, width + 3.0,
                         first - .040, first + push + .065)
    return insert - tube(2.18, wall_x - 12.12, last + .23), socket, turn, push
