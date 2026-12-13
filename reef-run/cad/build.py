"""Reef Run. Millimeters. Z up. CCW from above moves the school forward."""

from math import *
import numpy as np
from manifold3d import Manifold as M, CrossSection as C, FillRule, OpType, Mesh
from crank import crank
from fastener import thumbscrew, socket_tool, SEAT, TOP
from release import outputs
from pathlib import Path
import sys

D = 138.28
from motion import *

parts = []
masters = {}


def add(name, motion, *solids, flip=False, rotation=(0, 0, 0)):
    parts.append((name, motion, list(solids), (180, 0, 0) if flip else rotation))


def disk(r, x=0, y=0, n=96):
    return C.circle(r, n).translate((x, y))


def slab(c, a, b):
    return c.extrude(b - a).translate((0, 0, a))


def cyl(r, a, b, x=0, y=0, n=96):
    return slab(disk(r, x, y, n), a, b)


def polar(r, t):
    return r * cos(t), r * sin(t)


def poly(p):
    return C([p], FillRule.EvenOdd)


def put(m, x, y, t=0, z=0):
    return m.rotate((0, 0, t)).translate((x, y, z))


def sumall(ms):
    return M.batch_boolean(ms, OpType.Add)


def peg(r, a, b, x=0, y=0, extra=0.23):
    # Short tapered lead and three yielding ribs. Nominal socket r + .16.
    sh = cyl(r, a, b - 0.65) + M.cylinder(0.65, r, r - 0.5, 64).translate(
        (0, 0, b - 0.65)
    )
    for i in range(3):
        sh += cyl(0.5, a, b - 1, *polar(r + extra - 0.5, i * 2 * pi / 3), 24)
    return sh.translate((x, y, 0))


def gear(n, offset=0):
    rb = n * cos(radians(20))
    inv = lambda a: tan(a) - a
    half = (pi / 2 - 0.12) / n

    def angle(r):
        return half + inv(radians(20)) - inv(acos(rb / r))

    root = n - 2.55
    pts = []
    for i in range(n):
        t = 2 * pi * (i + offset) / n
        rr = np.linspace(max(root, rb), n + 2, 10)
        for sign in (-1, 1):
            q = [polar(r, t + sign * angle(r)) for r in rr]
            if root < rb:
                q.insert(0, polar(root, t + sign * angle(rb)))
            pts += q if sign < 0 else q[::-1]
    return poly(pts)


inside = disk(95, n=320) + disk(49, D, n=200)
# The pads put the threads outside the gear pockets. Join each pad
# back to the main housing along a wide land, without a cantilevered neck.
anchors = [(x, s*y) for s in (1, -1) for x,y in [(-87,61),(56,91),(178,52)]]
footprint = C.batch_hull([disk(103,n=320),disk(57,D,n=200)])
register = C.batch_hull([disk(99,n=320),disk(53,D,n=200)])
for x,y in anchors:
    cx = D if x > D else 0
    angle = atan2(y,x-cx)
    dx,dy = polar(16,angle)
    footprint += C.batch_hull([disk(14,x,y),disk(16,x-dx,y-dy)])
    register -= disk(9.5,x,y)
# All thrust surfaces and the cam groove keep their original heights.
cam = poly([polar(channel(t), t) for t in np.arange(720) * pi / 360])
groove = cam.offset(3.18) - cam.offset(-3.18)
base = slab(footprint, 0, SEAT) + slab(register, SEAT, 15)
base -= slab(inside, 3.2, 16)
base += slab(disk(73.58, n=240) - disk(56, n=240) - groove, 3.2, 8.1)
for x, r in [(0, 85), (0, 36), (D, 39), (D, 12), (0, 18)]:
    base += slab(disk(r, x, n=240) - disk(r - 1.8, x, n=240), 3.2, 8.6)
base += cyl(12, 3.2, 18.8) + cyl(6, 3.2, 17, D)
base += peg(4.2, 18.8, 26.8)
# Clear the full sweep of the shark. Bring the water out to the same
# circular edge, leaving the gear shoulder under the guard.
water_radius = 88.0
opening = disk(water_radius + .7, n=360)
cover = slab(footprint - opening - disk(40.75,D),15.2,TOP)
cover += slab(footprint - register.offset(.4),SEAT,15.2)
thread = socket_tool()
for x,y in anchors:
    base -= thread.translate((x,y,0))
    cover -= cyl(8.45,SEAT-1,18,x,y)



# Cam strip for the vertical mouth lifter. The three rises are part of the base.
def wave_ring():
    verts = []
    faces = []
    n = 720
    for i in range(n):
        a = 2 * pi * i / n
        h = 3.65 + rise(a - phase)
        for r, z in [
            (camr - 2.7, 3),
            (camr + 2.7, 3),
            (camr + 2.7, h),
            (camr - 2.7, h),
        ]:
            verts.append((*polar(r, a), z))
        for k in range(4):
            u = 4 * i + k
            v = 4 * i + (k + 1) % 4
            faces.extend(
                [(u, (v + 4) % (4 * n), (u + 4) % (4 * n)), (u, v, (v + 4) % (4 * n))]
            )
    m = M(Mesh(np.array(verts, np.float32), np.array(faces, np.uint32)[:, ::-1].copy()))
    assert m.volume() > 0
    return m


base += wave_ring()
add("Lagoon", "fixed", ("navy", base))


# Flush inlays face the bed. The chase direction is marked on the dial.
def ribbon(cx, cy, r, w, a, b):
    ts = np.linspace(radians(a), radians(b), 128)
    return poly(
        [
            (cx + rr * cos(t), cy + rr * sin(t))
            for rr, angles in [(r - w / 2, ts), (r + w / 2, ts[::-1])]
            for t in angles
        ]
    )


# Straight triangular heads. Both base corners are the same distance
# from the stroke center, and the tip follows the clockwise tangent.
def clockwise_arrow():
    r, t = 47.7, radians(32)
    x, y = polar(r, t)
    tip = (x + 8.5 * sin(t), y - 8.5 * cos(t))
    head = poly([polar(r - 4.1, t), tip, polar(r + 4.1, t)])
    return ribbon(0, 0, r, 1.8, 31, 148) + head


arrows = C()
for ang in (0, 180):
    arrows += clockwise_arrow().rotate(ang).translate((D, 0))


# Five lobes rounded at the tips and valleys.
def starfish(x, y, size):
    return (
        poly(
            [
                polar(size * (0.72 + 0.28 * cos(5 * t)), t)
                for t in np.arange(180) * pi / 90
            ]
        )
        .rotate(15)
        .translate((x, y))
    )


# Print a spotted orange sea star flush with each ivory knob. All
# five rays follow the finger grips, regardless of tightening angle.
screw = thumbscrew()
mark = starfish(0, 0, 10.7).rotate(3)
for ray in range(5):
    for r, dot in [(4.2, 1.02), (7.35, .78)]:
        mark -= disk(dot, *polar(r, radians(18+72*ray)), n=32)
badge = slab(mark, TOP+6.6, TOP+7.3)
for i, (x,y) in enumerate(anchors,1):
    name = "Lock-" + str(i)
    masters[name] = screw.translate((x,y,0))
    add(name, "fixed", ("ivory", (screw - badge).translate((x,y,0))),
        ("orange", (screw ^ badge).translate((x,y,0))), flip=True)

# Center each star and its two strokes in the gap between neighboring
# grips. Leave the full swept footprint of every head free of artwork.
tide = C()
for angle, span in [(101.7, 33), (180, 24), (258.3, 33)]:
    tide += starfish(*polar(95.7, radians(angle)), 5.15)
    tide += ribbon(0, 0, 95.7, 1.25, angle-span, angle-5)
    tide += ribbon(0, 0, 95.7, 1.25, angle+5, angle+span)
for sign in [-1, 1]:
    tide += starfish(88, sign * 49, 9)
    for x, y, r in [(75, 61, 2.9), (83, 63, 1.9), (91, 60, 1.25), (93, 37, 2.2)]:
        tide += disk(r, x, y * sign, 36)
inset = slab(tide, 16.7, 17.4)
direction = slab(arrows, 16.7, 17.4)
masters["Guard"] = cover
add(
    "Guard",
    "fixed",
    ("ivory", cover - inset - direction),
    ("aqua", cover ^ inset),
    ("orange", cover ^ direction),
    flip=True,
)
big, small = gear(92), gear(46, 0.5).translate((D, 0))
deck = slab(big, 8.6, 14.6) + cyl(water_radius, 14.6, 18.1, n=360)
deck -= cyl(12.35, 8, 19) + cyl(3.46, 8, 19, P)
# Two relieved follower slots. The aft pin follows a curved path in the deck frame.
paths = [chain(radians(t)) for t in np.arange(0, 60, 0.25)]
slots = [
    C.batch_hull([disk(3.72, *path[i][:2], n=48) for path in paths]) for i in (0, 1)
]
for slot in slots:
    deck -= slab(slot, 8, 19)
deck -= cyl(2.59, 8, 19, px, py)


def paint(s, patches):
    pieces = []
    for col, mask in patches:
        pieces.append((col, s ^ mask))
        s -= mask
    return s, pieces


# A continuous crank and pinion, with a separate captive spinner.
# Keep a single material through the gear and raised lever.
wheel, grip = crank(small.translate((-D, 0)))
wheel = wheel.translate((D, 0, 8.6))
grip = grip.translate((D, 0, 8.6))


def crab():
    # Draw the crab upright with the handle at six o'clock. Keep the
    # whole pattern on the flat disk, outside the raised arm.
    def limb(*points):
        line = C()
        for a, b in zip(points, points[1:]):
            line += C.batch_hull([disk(.94, *a, n=32), disk(.94, *b, n=32)])
        return line

    shell = disk(1).scale((10.7, 6.75)).translate((0, 22.4))
    claw = disk(5.05, 17.5, 27.35) - poly([(17.9, 26.5), (15.8, 34), (24.5, 31.7)])
    side = claw + limb((9, 23.3), (13.2, 21.7), (16.6, 24.6))
    side += limb((9, 21), (16.6, 18.7), (20.4, 15.8))
    side += limb((8, 19), (13.8, 16.1), (15.9, 12.8))
    side += limb((5, 17.8), (9.5, 14.2), (10.2, 11.1))
    side += disk(4.05, 5, 27.9)
    shell += side + side.mirror((1, 0))
    white = ribbon(0, 23.7, 4.3, 1.55, 218, 322)
    for sign in (-1, 1):
        white += disk(2.95, sign*5, 27.9)
        pupil = disk(1.55, sign*4.8, 27.65)
        shell -= pupil
        white -= pupil
        white += disk(.95, sign*6.8, 21.8, n=32)
        for x, y, r in [(26, 10, 2.85), (31, 3, 1.95), (28, -3, 1.22)]:
            white += disk(r, sign*x, y) - disk(r-.95, sign*x, y)
    return shell, white


# Flush, three layers deep. Use the same orange as the separate spinner.
def dial_mask(profile):
    return slab(profile.rotate(90).translate((D, 0)), 16.8, 17.5)


shell, foam_marks = crab()
masters["Crank"] = M.compose([wheel, grip])
dial, accents = paint(wheel, [("ivory", dial_mask(foam_marks)),
                               ("orange", dial_mask(shell))])
add("Crank", "drive", ("aqua", dial), ("orange", grip), *accents)


def loft(rows, n=48):
    """Cubic Hermite stations (center x,y,z, two radii) normal to x."""
    rows = np.array(rows, float)
    d = np.gradient(rows, axis=0)
    v = []
    f = []
    for i in range(len(rows) - 1):
        for u in np.linspace(0, 1, 7, endpoint=i == len(rows) - 2):
            x, y, z, w, h = (1 - u) ** 2 * ((1 + 2 * u) * rows[i] + u * d[i]) + u**2 * (
                (3 - 2 * u) * rows[i + 1] - (1 - u) * d[i + 1]
            )
            assert w > 0 and h > 0
            j = len(v)
            for k in range(n):
                a = 2 * pi * k / n
                v.append((x, y + w * cos(a), z + h * sin(a)))
                if j:
                    a0 = j + k
                    b0 = j + (k + 1) % n
                    f.extend([(a0 - n, b0 - n, a0), (a0, b0 - n, b0)])
    for k in range(1, n - 1):
        f.extend([(0, k + 1, k), (j, j + k, j + k + 1)])
    s = M(Mesh(np.array(v, np.float32), np.array(f, np.uint32)))
    assert s.volume() > 0
    return s


def fin(rows):
    # (height, aft edge, leading edge, half thickness)
    return loft(
        [(z, 0, -(x1 + x2) / 2, w, (x2 - x1) / 2) for z, x1, x2, w in rows], 32
    ).rotate((0, -90, 0))


def flat(m):
    return m.trim_by_plane((0, 0, 1), 0)


def ball(x, y, z, r):
    return M.sphere(r, 40).translate((x, y, z))


def pair(m):
    return m + m.mirror((0, 1, 0))


def socket(s, px, r, h):
    return s - cyl(r + 0.16, -1, h, px)


def creature(name, g, solids, x=0, y=0, t=0, z=18.1):
    add(name, g, *[(c, put(s, x, y, t, z)) for c, s in solids])


# The lower jaw, fins, hinge cheeks and mounting sockets stay on the deck.
head = flat(
    loft(
        [
            (0, 0, 6, 8, 9),
            (9, 0, 6.6, 10.2, 10.7),
            (19, 0, 7, 13, 12.5),
            (31, 0, 7.4, 14, 13),
            (41, 0, 7, 12.8, 11.8),
            (49, 0, 6, 9.6, 8.7),
            (53, 0, 5.7, 5, 4.8),
            (54, 0, 5.6, 0.9, 1),
        ]
    )
)
head += fin(
    [
        (15, 15, 33, 4.2),
        (20, 18, 30, 3.3),
        (26, 18, 25, 2.1),
        (31, 15, 19, 1.2),
        (32, 15, 16, 0.5),
    ]
)
wing = loft(
    [(8, -23, 1, 0.7, 1.5), (13, -20, 2, 4, 3), (22, -14, 3, 6, 4), (29, -10, 4, 3, 3)]
)
head += flat(pair(wing))
head -= cyl(10.5, -1, 25)


# Split at the lip. A 1 mm gap at rest leaves room for the back edge to dip.
def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate((x0, y0, z0))


jaw = head ^ box(-5, 60, -30, 30, -1, 5.3)
# Preserve the high neck behind the hinge.
jaw += head ^ box(-5, 11, -20, 20, 4.8, 15)
skull = head ^ box(13.65, 60, -22, 22, 6.4, 40)
skull -= box(11, 24, -22, -7.2, 6, 22) + box(11, 24, 7.2, 22, 6, 22)


def crosspin(r, lo, hi):
    return put(cyl(r, lo, hi).rotate((-90, 0, 0)), JX, 0, 0, JZ)


cheek = box(13.6, 22.4, 7.75, 11.6, 3, 11.8) + crosspin(4.4, 7.75, 11.6)
jaw += pair(cheek)
jaw -= crosspin(1.98, -14, 14)
skull -= crosspin(2.16, -12, 12)
jaw -= cyl(2.59, -1, 8, TX, TY)
for x, r in [(18, 3.1), (34, 2.8)]:
    jaw = socket(jaw, x, r, 4.15)
    deck += put(peg(r, 18.1, 21.85, x), P, 0, HEAD)
# Ribs engage only the two outer cheeks. Print vertical with head on bed.
axle = cyl(1.8, 0, 23.7) + cyl(3.1, -1.5, 0)
for z in (0, 19.8):
    for i in range(3):
        axle += cyl(0.43, z, z + 3.2, *polar(1.64, i * 2 * pi / 3), 24)
axle = put(axle.rotate((-90, 0, 0)), JX, -11.65, 0, JZ)
add(
    "Hinge", "sea", ("navy", put(axle, P, 0, HEAD, 18.1)), rotation=(-90, 180 - HEAD, 0)
)
# Rounded top, flat foot with small lead-in on the cam end.
from crank import turn

rod = turn([(0, 3.65), (1.45, 3.65), (2.25, 4.45), (2.25, 22.25), (0, 22.25)]) + ball(
    0, 0, 22.25, 2.25
)
add("Lifter", "lift", ("ivory", put(rod, px, py)))
masters["Jaw"] = put(jaw, P, 0, HEAD, 18.1)
jaw, lower = paint(jaw, [("ivory", box(25, 62, -21, 21, -1, 6))])
creature("Jaw", "sea", [("navy", jaw)] + lower, P, 0, HEAD)
head = skull
# Inlaid eyes and white glints, swept gill slits and a curved mouth.
eye = pair(ball(41, 11.6, 10.7, 3.55))
head += eye
glint = pair(ball(42, 14.2, 12.4, 1.1))
head += glint
for x in (29, 31.8, 34.6):
    head -= pair(
        loft(
            [
                (x - 1.5, 13.7, 8, 0.7, 0.6),
                (x - 0.9, 13.7, 9.6, 0.91, 1.5),
                (x + 0.08, 13, 12, 0.8, 1.8),
                (x + 0.7, 12.4, 13.4, 0.5, 0.6),
            ],
            24,
        )
    )
# White triangular teeth are flush inlays, so the jaws cannot interlock.
teeth = sumall(
    [
        poly([(x - 1.7, 6.1), (x + 1.7, 6.1), (x, 8.65)])
        .extrude(34)
        .rotate((90, 0, 0))
        .translate((0, 17, 0))
        for x in [35, 39, 43, 47, 51]
    ]
)
masters["Shark"] = put(head, P, 0, HEAD, 18.1)
head, marks = paint(
    head,
    [
        ("ivory", glint + teeth),
        (
            "aqua",
            pair(ball(41, 11.6, 10.7, 3.7))
            - ball(41, 13, 11, 2.85)
            - ball(41, -13, 11, 2.85),
        ),
    ],
)
creature("Shark", "bite", [("navy", head)] + marks, P, 0, HEAD)
# The shoulder rocks on a deck stud. A lower tongue carries the second hinge.
trunk = flat(
    loft(
        [
            (-23, 0, 5, 5.8, 7),
            (-15, 0, 5.4, 6.8, 8.2),
            (-6, 0, 6, 8.4, 9.4),
            (2, 0, 6, 9, 10),
            (9, 0, 6, 8, 9),
        ]
    )
)
trunk = trunk ^ (cyl(9.6, -1, 35) + box(-40, 0, -20, 20, -1, 35))
trunk += cyl(8.4, 0, 16.2)
trunk -= cyl(7.72, 4.6, 30, -L)
trunk = trunk.trim_by_plane((1, 0, 0), -L)
trunk += cyl(6.85, 0, 4.6, -L)
trunk -= cyl(4.22, -1, 30) + cyl(2.87, -1, 7, -L)
masters["Body"] = put(trunk, 0, 0, 0, 18.1)
trunk, trim = paint(trunk, [("ivory", box(-40, 20, -20, 20, -1, 2.8))])
creature("Body", "body", [("navy", trunk)] + trim)
# Tail lies above the tongue, printed flat. Its upper pin doubles as a cam follower.
tail = flat(
    loft(
        [
            (-26, 0, 4, 1.8, 2.6),
            (-19, 0, 4, 4.9, 5.6),
            (-10, 0, 4.4, 5.1, 6.2),
            (0, 0, 4.5, 6.4, 6.8),
            (6, 0, 4, 6, 6),
        ]
    )
)
tail += fin(
    [
        (0, -32, -26, 1.4),
        (2, -30, -23, 2.4),
        (6, -24, -17, 3.2),
        (12, -26, -19, 3),
        (19, -31, -24, 2.1),
        (24, -33, -30, 1.4),
        (25, -33, -32, 0.6),
    ]
)
tail = tail ^ (cyl(6.95, -1, 36) + box(-40, 0, -20, 20, -1, 35))
tail += cyl(6.55, 0, 11.5)
tail = socket(tail, -R, 2.7, 7.5) - cyl(3.54, -1, 25)
masters["Tail"] = put(tail, 0, 0, 0, 23.2)
tail, patch = paint(tail, [("ivory", box(-40, 20, -20, 20, -1, 2.25))])
creature("Tail", "tail", [("navy", tail)] + patch, z=23.2)
joint = cyl(2.7, 4.5, 22.7) + cyl(3.2, 22.7, 35.2) + cyl(4.85, 35.2, 37.5)
for i in range(3):
    joint += cyl(0.45, 18.6, 22.7, *polar(2.5, 2 * pi * i / 3), 24)
add("Elbow", "tail", ("navy", joint), flip=True)
follower = peg(2.7, 23.2, 30.2, -R) + cyl(2.7, 4.55, 23.2, -R)
add("Follower", "tail", ("navy", follower))
pivot = peg(3.3, 0, 8.5).mirror([0, 0, 1]).translate((P, 0, 18.1))
pivot += cyl(3.91, 18.1, 34.85, P) + cyl(6, 34.85, 37.25, P)
add("Shoulder", "sea", ("navy", pivot), flip=True)
# Small reef fish on paired locating pegs. Belly faces the bed.
fish = flat(
    loft(
        [
            (-15, 0, 4, 1.1, 6),
            (-12, 0, 4, 1.8, 4.8),
            (-8, 0, 4, 2.4, 3.3),
            (-4, 0, 4.6, 4.8, 6.6),
            (2, 0, 5, 6.6, 7.4),
            (8, 0, 4.4, 5.3, 5.9),
            (11, 0, 4, 2.9, 3.5),
            (12, 0, 4, 0.55, 0.8),
        ]
    )
)
fish += fin([(10, -6, 5, 1.6), (13, -4, 3, 1.3), (15, -5, -3, 0.6)])
fish += pair(ball(7.4, 4.8, 6.8, 1.85))
for x in (-3, 5):
    fish = socket(fish, x, 1.65, 4.8)
dot = pair(ball(8, 6.2, 7.7, 0.62))
fish += dot
stripes = sumall(
    [
        M.cube([w, 25, 25]).translate((x, -12, -3)).rotate((0, k, 0))
        for x, w, k in [(-10.7, 1.6, 6), (-4.5, 2.5, 7), (4, 2.35, -9)]
    ]
)
orange, bands = paint(
    fish, [("ivory", dot + stripes), ("navy", pair(ball(7.4, 4.8, 6.8, 2.05)))]
)
# Radial runners are captive between the deck rebates and the base.
for i, (deg, off) in enumerate(SCHOOL):
    group = "fish" + str(i + 1)
    n = str(i + 1)
    guide = box(P - 9.4, P + 9.4, -5.85, 5.85, 8, 19)
    pocket = box(P - 9.65, P + 9.65, -7.85, 7.85, 8, 11.35)
    deck -= (guide + pocket).rotate((0, 0, deg))
    shoe = box(-4.15, 4.15, -7.45, 7.45, 8.6, 10.95) + box(
        -4.15, 4.15, -5.5, 5.5, 10.95, 18.45
    )
    for k in (-3, 5):
        shoe += peg(1.65, 18.45, 24.25, off, k - 0.95, extra=0.20)
    shoe -= cyl(2.86, 8, 15.75)
    add("Runner-" + n, group, ("aqua", shoe))
    pin = cyl(2.7, 4.45, 8.6) + peg(2.7, 8.6, 15.3)
    add("Guide-" + n, group, ("navy", pin))
    # A thin wake travels with each fish and conceals the slot at either stop.
    wake = slab(
        C.square((25.2, 10.4), True).offset(2.4, circular_segments=48), 18.45, 19.85
    )
    for k in (-3, 5):
        wake -= cyl(2.04, 18, 21, off, k - 0.95)
    name = "Wake-" + n
    masters[name] = wake
    curls = C()
    for sign in (1, -1):
        for j in (0, 1):
            curls += ribbon(6, 0, 5 + 2 * j, 0.82, -49, 49).rotate(
                180 if sign < 0 else 0
            )
    wake, whitecaps = paint(wake, [("ivory", slab(curls, 19.25, 20))])
    add(name, group, ("aqua", wake), *whitecaps)
    name = "Minnow-" + n
    masters[name] = put(fish, off, -0.95, 90, 19.85)
    creature(name, group, [("orange", orange)] + bands, off, -0.95, 90, 19.85)

# Inlaid foam lines and bubble rings keep the deck flat.
foam = C()
for deg, r in [
    (154, 59),
    (193, 49),
    (250, 72),
    (275, 46),
    (126, 41),
    (168, 75),
    (225, 61),
    (322, 45),
]:
    for k in range(3):
        a = radians(deg + 6 * k)
        x, y = polar(r + 3 * sin(k * 2.7), a)
        b = [2.6, 1.85, 1.25][k]
        foam += disk(b, x, y, 36) - disk(b - 0.85, x, y, 36)
for deg, r, length in [
    (141, 45, 18),
    (174, 66, 30),
    (210, 42, 20),
    (240, 60, 23),
    (270, 77, 28),
    (301, 50, 12),
    (42, 47, 12),
    (6, 42, 12),
]:
    for j in range(2):
        a = np.linspace(deg + j * 4, deg + length - j * 5, 50)
        radii = r + 3 * j + 1.3 * np.sin(np.linspace(0, pi * 2, 50))
        foam += poly(
            [polar(rr + 0.65, radians(t)) for t, rr in zip(a, radii)]
            + [polar(rr - 0.65, radians(t)) for t, rr in zip(a[::-1], radii[::-1])]
        )
masters["Water"] = deck
surface, lines = paint(deck, [("ivory", slab(foam, 17.5, 18.2))])
add("Water", "sea", ("aqua", surface), *lines)


# Shallow sand shelf with finger coral and waving kelp.
def branch(path):
    balls = [ball(*p) for p in path]
    return sumall([M.batch_hull([a, b]) for a, b in zip(balls, balls[1:])])


def coral():
    paths = [
        [(0, 0, 3, 5), (-1, 0, 15, 3.8), (1, 1, 28, 3), (-1, 1, 39, 2.25)],
        [(0, 0, 11, 3.6), (-9, 1, 19, 3), (-11, 0, 31, 2.1)],
        [(-9, 1, 19, 2.7), (-16, 0, 24, 2.2), (-17, -1, 29, 1.85)],
        [(0, 0, 16, 3.6), (8, 0, 23, 2.8), (10, 0, 35, 2.1)],
        [(8, 0, 23, 2.7), (15, -1, 29, 2.1), (16, -1, 32, 1.7)],
        [(0, 0, 6, 3.6), (6, -7, 13, 2.8), (6, -9, 20, 2.15)],
        [(1, 1, 28, 2.75), (4, 4, 33, 2), (4, 4, 36, 1.8)],
    ]
    return sumall([branch(path) for path in paths])


def kelp(x, y, ang, h):
    leaf = loft(
        [
            (h * t, 0, -(sin(t * 7) * 2 + 4 * t), w, d)
            for t, w, d in [
                (0, 1.8, 2),
                (0.25, 1.55, 3.8),
                (0.5, 1.4, 3.3),
                (0.74, 1.2, 3.8),
                (1, 0.6, 0.55),
            ]
        ]
    )
    return put(leaf.rotate((0, -90, 0)), x, y, ang, 3)


sand = flat(M.sphere(33, 96).scale((1, 1, 0.36)).translate((0, 0, -1.4)))
sand = socket(sand, 0, 4.2, 8.6)
reef = put(coral(), 0, 10, -12, 3)
grass = sumall(
    [
        kelp(x, y, a, h)
        for x, y, a, h in [
            (-21, -2, 160, 22),
            (-15, -7, 65, 28),
            (-12, -15, 240, 17),
            (17, -6, 25, 28),
            (22, 0, 90, 18),
            (13, -13, 160, 22),
        ]
    ]
)
star = sumall(
    [
        branch([(0, -18, 7.5, 4.3), (x, y - 18, 6, 1.5)])
        for x, y in [polar(9, t * 2 * pi / 5 + 0.35) for t in range(5)]
    ]
)
ornaments = reef + star
island = sand + ornaments + grass
masters["Reef"] = put(island, 0, 0, 0, 18.8)
creature(
    "Reef",
    "fixed",
    [("ivory", sand), ("orange", ornaments - sand), ("aqua", grass - sand - ornaments)],
    0,
    0,
    0,
    18.8,
)


# A sector retains the same journal, thrust tracks, groove and tail socket.
def sector(r, a, b):
    return poly(
        [(0, 0)] + [polar(r, radians(t)) for t in np.linspace(a, b, 111)]
    ) + disk(21)


sample_base = base ^ slab(sector(87, -84.23, 87.33), -1, 30)
sample_deck = deck ^ slab(sector(87, -44.13, 49.11), 0, 30)
add("Cam-sector", "test", ("navy", sample_base))
add("Water-sector", "test", ("aqua", sample_deck))
sample_fish = deck ^ slab(sector(87, 60.73, 87.29), 0, 30)
add("Fish-sector", "test", ("aqua", sample_fish))

# Short trial cut directly from the right-hand clamp pad, including
# the step, thread start, seating face and a little of the locating rim.
die = cyl(18, -1, 25, *anchors[2])
add("Socket-test","test",("navy",base ^ die))
add("Seat-test","test",("ivory",cover ^ die),flip=True)

if __name__ == "__main__":
    outputs(parts, Path(sys.argv[1]), masters)
