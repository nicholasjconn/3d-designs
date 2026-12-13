"""Nominal clearances from the printable solids. No friction or compliance model."""

from build import *
from release import mesh

solid = {
    n: masters[n] if n in masters else M.compose([v for c, v in colors])
    for n, g, colors, r in parts
}
groups = {n: g for n, g, _, _ in parts}


def radii(m):
    r = np.linalg.norm(mesh(m).vertices[:, :2], axis=1)
    return r.min(), r.max()


def radius(pts):
    return np.linalg.norm(pts[:, :2], axis=1)


limits = {}


def measure(key, value, lower, upper=1e6):
    if key not in limits:
        limits[key] = [inf, -inf]
    limits[key] = [min(limits[key][0], value), max(limits[key][1], value)]
    assert lower <= value <= upper, (key, value, lower, upper)


for t in np.arange(0, 360 / 92, 0.04):
    a = big.rotate(t)
    b = small.translate((-D, 0)).rotate(-2 * t).translate((D, 0))
    assert (a.offset(0.12) ^ b).area() == 0 and (a.offset(0.45) ^ b).area() > 0
print("gear sweep passed")
assert (base ^ deck).volume() < 1e-5 and (wheel ^ base).volume() < 1e-5
assert solid["Jaw"].min_gap(cover, 1) > 0.71
assert solid["Lifter"].min_gap(deck, 1) > 0.30
assert solid["Lifter"].min_gap(solid["Jaw"], 1) > 0.30
track = base.slice(6)
deck_slice = deck.slice(12.5)
sample_track = sample_base.slice(6)
# Compute mesh envelopes in the rotating deck frame. Six and three cycles per lap.
vertices = {
    n: mesh(m).vertices
    for n, m in solid.items()
    if n in ["Body", "Tail", "Jaw", "Shark"] or n.startswith(("Minnow", "Wake"))
}


def coords(name):
    v = vertices[name]
    if groups[name] == "sea":
        return v
    mat = np.array(transforms[groups[name]])
    return v @ mat[:, :3].T + mat[:, 3]


def placed(n):
    return solid[n].transform(transforms[groups[n]])


for i in range(360):
    t = radians(i)
    transforms = poses(t)
    pins = [("Elbow", 0), ("Follower", -R)] + [
        ("Guide-" + str(k), 0) for k in (1, 2, 3)
    ]
    for name, offset in pins:
        mat = np.array(transforms[groups[name]])
        x, y, _ = mat @ np.array([offset, 0, 0, 1])
        profile = disk(2.95, x, y, n=48)
        assert (profile ^ deck_slice).area() < 1e-6, (i, name)
        world = profile.rotate(i)
        assert (world ^ track).area() < 1e-6 and (
            world.offset(0.8) ^ track
        ).area() > 0, (i, name)
        if (i <= 36 or i >= 336) and not name.startswith("Guide"):
            assert (world ^ sample_track).area() < 1e-6 and (
                world.offset(0.8) ^ sample_track
            ).area() > 0
    if i >= 120:
        continue
    # Projected radius bounds exclude the stationary island, guard and crank.
    for name in vertices:
        r = radius(coords(name))
        measure("minimum orbit", r.min(), 34)
        measure("maximum orbit", r.max(), 0, D - 41 - 7)
    h = placed("Shark")
    measure("jaw angle", degrees(bite(t)), 0, 10)
    measure("jaw clearance", h.min_gap(solid["Jaw"], 1), 0.4)
    measure("axle clearance", h.min_gap(solid["Hinge"], 1), 0.3)
    rod = placed("Lifter")
    measure("head to lifter", h.min_gap(rod, 1), 0, 0.025)
    assert (h ^ rod).volume() < 0.0001
    foot = put(rod, 0, 0, i)
    measure("cam contact", foot.min_gap(base, 1), 0, 0.015)
    assert (foot ^ base).volume() < 0.0002, i
    if i <= 36 or i >= 96:
        assert (
            put(foot, 0, 0, -120 if i >= 96 else 0).min_gap(sample_base, 1) < 0.015
        ), i
    if i >= 60:
        continue
    (x, y, a), (u, v, b) = chain(t)
    measure("body angle", degrees(a), 65, 95)
    measure("tail angle", degrees(b), 40, 85)
    body = placed("Body")
    tail = placed("Tail")
    measure("neck clearance", body.min_gap(solid["Jaw"], 2), 0.6)
    measure("tail clearance", body.min_gap(tail, 2), 0.45)
    measure("rear hinge clearance", tail.min_gap(placed("Elbow"), 1), 0.28)
    measure("front hinge clearance", body.min_gap(pivot, 1), 0.28)
    for j in (1, 2, 3):
        f = placed("Minnow-" + str(j))
        measure(
            "fish offset " + str(j),
            channel(t + radians(SCHOOL[j - 1][0])) - P,
            -4.31,
            4.31,
        )
        measure("slider clearance", placed("Runner-" + str(j)).min_gap(deck, 1), 0.3)
        for k in range(1, j):
            assert f.min_gap(placed("Minnow-" + str(k)), 5) > 4
        if j == 1:
            assert f.min_gap(h, 5) > 4 and f.min_gap(solid["Jaw"], 5) > 4
for k, v in limits.items():
    print(k, np.round(v, 4))
print("Motion checks passed")
# Sweep one full thread engagement from the seated position to clear of
# the base. All six pockets use this identical right-hand profile.
from fastener import PITCH, HEAD as HEAD_RADIUS
pad = (base ^ cyl(12.8, -1, 17, *anchors[0])).translate((-anchors[0][0],-anchors[0][1],0))
assert (base ^ cover).volume() < 1e-5
for x,y in anchors:
    fitted = screw.translate((x,y,0))
    assert fitted.min_gap(base, 1) > .23
    assert (fitted ^ cover).volume() < 1e-5
    assert (fitted ^ cover.translate((0,0,.2))).volume() > 30
    assert (fitted.translate((0,0,.8)) ^ base).volume() > 1
    assert hypot(x,y) - HEAD_RADIUS > 90 and hypot(x-D,y) - HEAD_RADIUS > 52
for theta in range(0, 1261, 10):
    out = screw.rotate((0,0,theta)).translate((0,0,PITCH*theta/360))
    assert out.min_gap(pad,1) > .22, theta
assert out.bounding_box()[2] > SEAT
print("Six seats, axial stops and screw travel passed")

# The circular opening clears all lap positions. Rotation about the
# wheel axis leaves the radial envelope unchanged. Check all moving
# parts above the gear, including the elbow, pivots and upper jaw.
limit = min(np.linalg.norm(p, axis=1).min() for p in opening.to_polygons()) * cos(pi/360)
orbit = {n:mesh(m).vertices for n,m in solid.items()
         if groups[n] not in ("fixed","test","drive") and n != "Water"}
for angle in range(360):
    transforms = poses(radians(angle))
    for name,v in orbit.items():
        if groups[name] != "sea":
            mat = np.array(transforms[groups[name]])
            v = v @ mat[:,:3].T + mat[:,3]
        assert radius(v).max() < limit - .5, (angle,name)
assert radii(solid["Reef"])[1] < limit - .5
assert radii(deck.trim_by_plane((0,0,1),14.7))[1] < limit - .5
assert (deck ^ cover).volume() < 1e-5
# The guard must catch the gear even between teeth, with room for
# bearing play. It must not crop the artwork or let a knob mask it.
assert (opening.offset(.6) - big).area() < 1e-5
assert (deck.translate((0,0,.9)) ^ cover).volume() > 200
assert ((arrows + tide) - cover.slice(17)).area() < 1e-5
for x,y in anchors:
    assert ((arrows + tide) ^ disk(HEAD_RADIUS+3,x,y,n=192)).area() < 1e-5
print("Circular guard lift, gear retention and knob artwork clearance passed")

# The smaller trial deck is centered about the first runner.
for i in range(-30, 31):
    transforms = poses(radians(i - 74))
    guide = put(placed("Guide-1"), 0, 0, i - 74)
    assert placed("Runner-1").min_gap(sample_fish, 1) > 0.3
    assert (guide ^ sample_base).volume() < 0.0001
    assert guide.min_gap(sample_base, 1) < 0.6
print("Trial runner and guard assembly checks passed")

# Spinner cannot come out of the gear in either direction. No clip or
# lever joint. Its 8.65 mm radius foot sweeps between two bearing rings.
assert len(wheel.decompose()) == 1 and len(grip.decompose()) == 1
assert wheel.min_gap(grip, 1) > .4
for dz in (-1,1):
    assert (wheel ^ grip.translate((0,0,dz))).volume() > 1
axis = np.array([D, 0])
def radial(part):
    return np.linalg.norm(np.asarray(part.to_mesh().vert_properties)[:,:2]-axis,axis=1)

# The colored inlays belong on the flat upper face of the disk.
# Check the actual colored meshes against the arm and outside edge.
art = M.compose([part for _,part in accents])
assert np.allclose(art.bounding_box()[2::3], [16.8,17.4])
assert art.min_gap(wheel.trim_by_plane((0,0,1),17.41), 2) > 1
assert art.min_gap(grip, 2) > 1
assert radial(art).max() < 39

print("Grip radius range", radial(grip).min(),radial(grip).max())
assert radial(grip).min() > 12.5 and radial(grip).max() < 40
assert radial(grip.trim_by_plane((0,0,-1), -9.6)).max() < 36.7
assert radial(wheel.trim_by_plane((0,0,1), 14.7)).max() < 40.05
assert (wheel ^ cover).volume() < .0001
assert (wheel.translate((0,0,.9)) ^ cover).volume() > 40
assert len(arrows.decompose()) == 2
assert (arrows ^ cover.slice(17)).area() > arrows.area()-.001
print("Captive spinner, guard overlap and full crank sweep passed")
