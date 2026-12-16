"""Reef Run. Millimeters. Z up. CCW from above moves the school forward."""

from math import *
import numpy as np
import trimesh as tm
from manifold3d import Manifold as M, CrossSection as C, FillRule, OpType, Mesh
from crank import crank, turn
from fastener import thread, drive_slot, thumbscrew, socket_tool, SEAT, TOP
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


# Ledges on the smooth journals seat against fixed parts before the caps
# reach the swiveling links. Axial dimensions are measured from these seats.
SHOULDER_PITCH = 2.15
ELBOW_PITCH = 1.73
JAW_PITCH = 1.56
REEF_PITCH = 3.0
MOUNT_PITCH = 1.85
GUIDE_PITCH = 1.9
REAR_PITCH = 2.03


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
base += thread(6.85, REEF_PITCH, 6.4).translate((0,0,18.8))
# Clear the full sweep of the shark. Bring the water out to the same
# circular edge, leaving the gear shoulder under the guard.
water_radius = 88.0
opening = disk(water_radius + .7, n=360)
cover = slab(footprint - opening - disk(40.75,D),15.2,TOP)
skirt = footprint - register.offset(.4)
# Relieve the four narrow crescents below the continuous seating plate.
for x,y in anchors:
    if x < D:
        skirt -= disk(10.85,x,y)
cover += slab(skirt,SEAT,15.2)
guard_thread = socket_tool()
for x,y in anchors:
    base -= guard_thread.translate((x,y,0))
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


# Print a spotted orange sea star flush with each sand-colored knob. All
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
    add(name, "fixed", ("sand", (screw - badge).translate((x,y,0))),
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
    ("sand", cover - inset - direction),
    ("aqua", cover ^ inset),
    ("orange", cover ^ direction),
    flip=True,
)
big, small = gear(92), gear(46, 0.5).translate((D, 0))
deck = slab(big, 8.6, 14.6) + cyl(water_radius, 14.6, 18.1, n=360)
deck -= cyl(12.35, 8, 19)
deck -= thread(2.9, SHOULDER_PITCH, 9.6, .27).translate((P,0,8.55))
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
dial, accents = paint(wheel, [("white", dial_mask(foam_marks)),
                               ("orange", dial_mask(shell))])
bottom,cap=grip.split_by_plane((0,0,-1),-27.2)
assert bottom.bounding_box()[5]<27.21
add("Crank", "drive", ("aqua", dial), ("aqua",bottom),("orange",cap), *accents)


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


def roof(radius, height):
    # A tapered ceiling avoids support deep in a blind socket.
    return M.cylinder(height, radius, max(.3, radius-height), 96)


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
# The outer cheek passes the journal. Its end bears on the inner cheek.
# The bore roof rises slightly to reduce support on the running surfaces.
def relief(r, span):
    k = r / sqrt(2) - .03
    return poly([(-k,k),(k,k),(.7,2*k-.7),(-.7,2*k-.7)]).extrude(span).rotate((90,0,0)).translate((JX,span/2,JZ))


jaw -= crosspin(2.88, -14, -7.6) + relief(2.88,4.4).translate((0,-9.7,0))
jaw -= put(thread(1.97, JAW_PITCH, 4.1, .24).rotate((-90,0,0)), JX, 7.75, 0, JZ)
skull -= crosspin(2.9, -12, 12) + relief(2.9,15)
# Carry the pushrod bore down to the deck with a rounded, full-width lip.
jaw += turn([(0,0),(4.1,0),(4.1,2.5),(4.02,3.1),(3.65,4.1),
             (3.4,4.6),(0,4.6)]).translate((TX,TY,0))
jaw -= cyl(2.59, -1, 8, TX, TY)
for i, x in enumerate((18,34), 1):
    jaw -= thread(3.05, MOUNT_PITCH, 4.15, .26).translate((x,0,0))
    pocket = cyl(3.35,8,19,x) + cyl(4.85,8,11.35,x)
    deck -= put(pocket, P, 0, HEAD)
    bolt = cyl(4.55,8.85,11.35) + cyl(2.74,11.35,18.1)
    bolt += thread(3.05, MOUNT_PITCH, 3.88).translate((0,0,18.1))
    bolt -= drive_slot(2.35).translate((0,0,8.85))
    add("Mount-"+str(i), "sea", ("aqua", put(bolt.translate((x,0,0)),P,0,HEAD)))
axle = cyl(3.4,-13.75,-11.65) + cyl(2.57,-11.7,7.75) + cyl(1.5,7.6,8.1)
axle += thread(1.97, JAW_PITCH, 3.53).translate((0,0,7.75))
axle -= drive_slot(2.05).translate((0,0,-13.75))
axle = put(axle.rotate((-90,0,0)), JX, 0, 0, JZ)
add("Hinge", "sea", ("navy", put(axle, P, 0, HEAD, 18.1)), rotation=(90, HEAD, 0))

# Print the small head pad on the bed and the round cam foot at the top.
arc = np.linspace(0, pi / 2, 49)[:-1]
profile = [(0, 0), (PAD, 0), (FOOT, 2.30)]
profile.extend((FOOT * cos(t), 18.6 + FOOT * sin(t)) for t in arc)
pin = tm.creation.revolve(profile + [(0, 20.85)], sections=96)
rod = M(Mesh(pin.vertices.astype("f"), pin.faces.astype("uint32")))
rod = rod.rotate((180, 0, 0)).translate((0, 0, 24.5))
add("Lifter", "lift", ("white", put(rod, px, py)), flip=True)
masters["Jaw"] = put(jaw, P, 0, HEAD, 18.1)
jaw, lower = paint(jaw, [("white", box(25, 62, -21, 21, -1, 6))])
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
iris = pair(ball(41, 11.6, 10.7, 3.7)) - pair(ball(41, 13, 11, 2.85))
head, marks = paint(head, [("white", glint + teeth + iris)])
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
trunk -= cyl(4.22, -1, 30) + thread(3.31, ELBOW_PITCH, 4.6, .27).translate((-L,0,0))
masters["Body"] = put(trunk, 0, 0, 0, 18.1)
trunk, trim = paint(trunk, [("white", box(-40, 20, -20, 20, -1, 2.8))])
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
# Keep the entry and the conical roof inside the tail, even beside the fin.
# The shorter thread still engages almost three turns.
rear_depth = 6.2
tail += turn([(0,0),(4.6,0),(4.6,6.2),(4.45,6.7),(2.05,9.1),
              (1.45,9.45),(0,9.55)]).translate((-R,0,0))
rear_socket = thread(2.87, REAR_PITCH, rear_depth, .25)
rear_socket += roof(3.16,2.15).translate((0,0,rear_depth))
tail -= rear_socket.translate((-R,0,0)) + cyl(4.52, -1, 25)
masters["Tail"] = put(tail, 0, 0, 0, 23.2)
tail, patch = paint(tail, [("white", box(-40, 20, -20, 20, -1, 2.25))])
creature("Tail", "tail", [("navy", tail)] + patch, z=23.2)
# The smooth 8.36 mm journal seats on the body tongue at z=22.7.
# Its 12.5 mm length leaves 1 mm of travel for the 11.5 mm tail hub.
joint = cyl(2.7, 4.5, 18.2) + thread(3.31, ELBOW_PITCH, 4.6).translate((0, 0, 18.1))
joint += cyl(4.18, 22.7, 35.2) + cyl(5.55, 35.2, 37.5)
joint -= drive_slot(3.75).rotate((180, 0, 0)).translate((0, 0, 37.5))
add("Elbow", "body", ("navy", joint.translate((-L, 0, 0))), flip=True)
follower = cyl(2.7,4.55,22.35) + M.cylinder(.85,2.7,3.5,96).translate((0,0,22.35))
follower += thread(2.87, REAR_PITCH, rear_depth - .4).translate((0,0,23.2))
follower -= drive_slot(1.56).translate((0,0,4.55))
add("Follower", "tail", ("navy", follower.translate((-R,0,0))))
pivot = thread(2.9, SHOULDER_PITCH, 9.55).translate((0,0,8.55))
pivot = pivot.trim_by_plane((0,0,1),9.6)
pivot += cyl(3.91,18.1,34.85) + cyl(6,34.85,37.25)
pivot -= drive_slot(3.45).rotate((180,0,0)).translate((0,0,37.25))
pivot = pivot.translate((P,0,0))
add("Shoulder", "sea", ("navy", pivot), flip=True)

# The screw follows the track. A broad tab sets the heading without carrying
# the pull-out load. The conical seat is accessible from below.
guide_screw = turn([(0,4.45),(2.7,4.45),(2.7,8.7),(3.22,9.5),(3.22,9.85),
                    (2.25,10.82),(2.25,19.55),(2.01,19.85),(0,19.85)])
guide_screw += thread(2.45, GUIDE_PITCH, 5.85).translate((0,0,19.85))
guide_screw -= drive_slot(1.56).translate((0,0,4.45))
# Separate the key from the bore with a printable strip in both parts.
keyhole = box(-1.86,1.86,4.06,6.08,18.35,20.9)
belly = thread(2.45, GUIDE_PITCH, 6.25, .25) + roof(2.72,2.58).translate((0,0,6.25))
belly = belly.translate((0,0,19.85)) + keyhole

fish = flat(
    loft(
        [
            (-15, 0, 4, 1.1, 6),
            (-12, 0, 4, 1.8, 4.8),
            (-8, 0, 3.60, 2.4, 3.87),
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
dot = pair(ball(8, 6.2, 7.7, 0.62))
fish += dot
stripes = sumall(
    [
        M.cube([w, 25, 25]).translate((x, -12, -3)).rotate((0, k, 0))
        for x, w, k in [(-10.7, 1.6, 6), (-4.5, 2.5, 7), (4, 2.35, -9)]
    ]
)

# Radial runners are captive between the deck rebates and the base.
for i, (deg, off) in enumerate(SCHOOL):
    group = "fish" + str(i + 1)
    n = str(i + 1)
    guide = box(P - 9.4, P + 9.4, -5.85, 5.85, 8, 19)
    pocket = box(P - 9.65, P + 9.65, -7.85, 7.85, 8, 11.35)
    deck -= (guide + pocket).rotate((0, 0, deg))
    shoe = box(-4.99, 4.99, -7.45, 7.45, 8.6, 10.95) + box(
        -4.35, 4.35, -5.5, 5.5, 10.95, 18.45
    )
    shoe += box(-1.6,1.6,4.32,5.82,18.45,20.6)
    shoe -= turn([(0,8),(3.47,8),(3.47,9.6),(2.86,10.21),(2.86,19),(0,19)])
    add("Runner-"+n, group, ("aqua", shoe))
    add("Guide-"+n, group, ("navy", guide_screw))
    wake = slab(
        C.square((25.2, 10.4), True).offset(2.4, circular_segments=48), 18.45, 19.85
    ) - cyl(2.8,18,21) - keyhole
    name = "Wake-" + n
    masters[name] = wake
    curls = C()
    for sign in (1, -1):
        for j in (0, 1):
            curls += ribbon(6, 0, 5 + 2 * j, 0.82, -49, 49).rotate(
                180 if sign < 0 else 0
            )
    wake, whitecaps = paint(wake, [("white", slab(curls, 19.25, 20))])
    add(name, group, ("aqua", wake), *whitecaps)
    name = "Minnow-" + n
    # Blend a flat landing into the belly without moving the eyes or stripes.
    pad = turn([(0,0),(4.18,0),(4.18,2.5),(4,3.5),(3.45,5),(0,5)])
    tab_pad = slab(C.square((3.72,2.02), True).offset(1.4, circular_segments=48),
                   0,2.15).translate((0,5.07,0))
    landing = put(pad + tab_pad,-off,.95,0).rotate((0,0,-90))
    minnow = (fish + landing) - put(belly,-off,.95,0,-19.85).rotate((0,0,-90))
    orange, bands = paint(minnow, [
        ("white", dot + stripes), ("navy", pair(ball(7.4,4.8,6.8,2.05)))
    ])
    masters[name] = put(minnow, off, -0.95, 90, 19.85)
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
surface, lines = paint(deck, [("white", slab(foam, 17.5, 18.2))])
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


# Rounded edge leading to a flat substrate for the three relief colors.
sand = turn([(0,0)] + [(21.25+11.5*cos(t),12.6*sin(t)) for t in np.linspace(0,pi/2,33)] + [(0,12.6)])
# The sand seats on the fixed 12 mm radius hub, 0.7 mm above Water.
sand_blank = sand
sand -= thread(6.85, REEF_PITCH, 6.9, .33) + M.cylinder(4.7,7.18,1.1,96).translate((0,0,6.9))
reef = put(coral(), 0, 10, -12, 3)
grass = sumall(
    [
        kelp(x, y, a, h)
        for x, y, a, h in [
            (-19, -2, 160, 22),
            (-15, -7, 65, 28),
            (-12, -15, 240, 17),
            (17, -6, 25, 28),
            (19, 0, 90, 18),
            (15, -12, 160, 23),
        ]
    ]
)
star = sumall(
    [
        branch([(0, -18, 7.5, 4.3), (x, y - 18, 6, 1.5)])
        for x, y in [polar(8.1, t * 2 * pi / 5 + 0.27) for t in range(5)]
    ]
)
star = star.translate((0,3,6.24))
# Trim decorations to the uncut surface so no coral fills the thread.
ornaments = (reef + star) - sand_blank
grass = grass - sand_blank - ornaments
island = sand + ornaments + grass
masters["Reef"] = put(island, 0, 0, 0, 18.8)
creature(
    "Reef",
    "fixed",
    [("sand", sand), ("orange", ornaments), ("aqua", grass)],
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
add("Seat-test","test",("sand",cover ^ die),flip=True)

# Optional flat driver for the small slots. The short blade prints in XY.
handle = C.batch_hull([disk(3,0,5),disk(7,0,17)])
key = slab(handle,0,3.2) + box(-1.3,1.3,-1,5,0,1)
add("Slot-key", "test", ("aqua",key))

if __name__ == "__main__":
    outputs(parts, Path(sys.argv[1]), masters)
