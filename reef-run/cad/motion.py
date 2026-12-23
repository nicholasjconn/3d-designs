"""Forward positions in the rotating sea frame. All angles in radians."""

from math import *

P = 65
A = 4.3
L = 22
R = 18
HEAD = 102
JX, JZ = 18, 11.8
TX, TY = 46, -6
px = P + TX * cos(radians(HEAD)) - TY * sin(radians(HEAD))
py = TX * sin(radians(HEAD)) + TY * cos(radians(HEAD))
camr = hypot(px, py)
phase = atan2(py, px)


def channel(a):
    return P + A * sin(6 * a)


def chain(t):
    x, y = P, 0
    result = []
    for arm in [L, R]:

        def solve(a):
            r, s = x - arm * cos(a), y - arm * sin(a)
            return hypot(r, s) - channel(t + atan2(s, r))

        m = pi / 2 + atan2(y, x)
        a, b = m - 0.95, m + 0.8
        assert solve(a) < 0 < solve(b)
        for _ in range(38):
            mid = (a + b) / 2
            if solve(mid) > 0:
                b = mid
            else:
                a = mid
        x -= arm * cos(mid)
        y -= arm * sin(mid)
        result.append((x, y, mid))
    return result


SCHOOL = [(74, 1.9), (104, -1.9), (137, 1.9)]


def rise(t):
    # Three smooth rises interspersed with closed-mouth dwell.
    return 4.55 * max(0, cos(3 * (t - radians(254)))) ** 2


FOOT, PAD = 2.25, 1.0
# Sample the dome where it can touch the cam. The steepest slope is
# 3 * 4.55 / camr, so contact stays within 0.41 mm of the axis.
CONTACT = [(asin(x / camr), sqrt(FOOT**2 - x**2) - FOOT)
           for x in (i / 100 for i in range(-65, 66))]


def lift(t):
    return max(rise(t + offset) + height for offset, height in CONTACT)


def bite(t):
    # The near edge of the flat pad touches the tilted skull first.
    height = lift(t)
    a, b = 0, 0.24
    for _ in range(30):
        m = (a + b) / 2
        if (TX - JX - PAD) * sin(m) + (5.4 - height) * cos(m) > 5.4:
            b = m
        else:
            a = m
    return (a + b) / 2


def frames(t):
    (x, y, a), (u, v, b) = chain(t)
    return [
        [P, 0, degrees(a), 0],
        [x, y, degrees(b), 0],
        [0, 0, 0, lift(t)],
        [0, 0, 0, degrees(bite(t))],
    ] + [[*polar_school(t, d), d, 0] for d, off in SCHOOL]


def polar_school(t, d):
    r = channel(t + radians(d))
    return r * cos(radians(d)), r * sin(radians(d))


GROUP_NAMES = ["body", "tail", "lift", "bite", "fish1", "fish2", "fish3"]


def poses(t):
    # Row-major rigid transforms, deck coordinates. Same motion drives CAD checks
    # and preview. Interpolated by the viewer between quarter-degree samples.
    data = {}
    for name, (x, y, d, h) in zip(GROUP_NAMES, frames(t)):
        c, s = cos(radians(d)), sin(radians(d))
        if name == "bite":
            # Rotate about the printed transverse hinge through the cheeks.
            u, v = cos(radians(HEAD)), sin(radians(HEAD))
            a, b = cos(radians(h)), sin(radians(h))
            p, q, z = P + JX * u, JX * v, 18.1 + JZ
            data[name] = [
                [1 + (a - 1) * u * u, (a - 1) * u * v, -b * u, 0],
                [(a - 1) * u * v, 1 + (a - 1) * v * v, -b * v, 0],
                [b * u, b * v, a, 0],
            ]
            for row, w in zip(data[name], (p, q, z)):
                row[3] = w - (row[0] * p + row[1] * q + row[2] * z)
        else:
            data[name] = [[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, h]]
    return data
