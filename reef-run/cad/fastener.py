"""Hand-operated right-hand PLA thread. Positive rotation raises the screw."""
from math import cos, sin, pi
import numpy as np
from manifold3d import CrossSection as C, Manifold as M, Mesh

PITCH = 3.8
CORE = 6.4
MAJOR = 7.7
FIT = 0.38
HEAD = 12.9
TOP = 17.3
SEAT = 13.2


def helix(clearance=0):
    # Each ring advances one pitch. Join the last azimuth to the next
    # turn, so there is a continuous crest and no vertical seam.
    res = 72
    profile = [(0, CORE), (.55, CORE), (1.9, MAJOR), (2.45, MAJOR)]
    verts, faces = [], []
    for turn in range(-2, 7):
        for height, r in profile:
            for j in range(res):
                t = j / res
                a = 2 * pi * t
                verts.append(((r+clearance)*cos(a), (r+clearance)*sin(a),
                              PITCH*(turn+t)+height))
    # Close the thread past both end planes with a triangle fan.
    # Each azimuth has four more points at the seam on one side.
    def index(col, row):
        return (row + 4*(col // res)) * res + col % res

    rows = len(verts)//res
    for j in range(res):
        for k in range(rows - (5 if j==res-1 else 1)):
            a,b=index(j,k),index(j+1,k)
            faces.extend([(a,b,b+res),(a,b+res,a+res)])
    lo = list(range(res)) + [k*res for k in range(4,0,-1)]
    hi = list(range((rows-1)*res,len(verts))) + [res*k-1 for k in range(rows-1,rows-5,-1)]
    for ring, direction, z in ((lo,-1,-9),(hi,1,30)):
        center = len(verts)
        verts.append((0,0,z))
        for a,b in zip(ring,ring[1:]+ring[:1]):
            faces.append((center,a,b) if direction==1 else (center,b,a))
    result = M(Mesh(np.array(verts,np.float32),np.array(faces,np.uint32)))
    assert result.volume()>0, result.status()
    return result


def socket_tool():
    # Stagger the cone seams so the boolean produces distinct STL vertices.
    lead = M.cylinder(1.65, CORE+FIT, 8.33, 96).translate((0,0,SEAT-1.65))
    return (helix(FIT) + lead.rotate((0, 0, .81))).simplify(.0005)


def thumbscrew():
    # Print head down. Four walls around both the shank and its inner
    # bore concentrate material at the root without a solid post.
    # Five shallow finger grips. Keep a continuous bearing face under
    # the inlay, with no thin arms sticking out beyond the head.
    outline = []
    for a in np.arange(200)*pi/100:
        r = HEAD - 1 + cos(5*a)
        outline.append((r*cos(a), r*sin(a)))
    head = C([outline]).rotate(18)
    cap = head.extrude(7.2).translate((0,0,TOP))
    # Reduced entry diameter helps find the thread without cross-threading.
    tip = M.cylinder(2.25,5.65,7.9,96).translate((0,0,.6))
    blank = tip + M.cylinder(TOP-2.85,7.9,7.9,96).translate((0,0,2.85))
    stem = helix() ^ blank.rotate((0, 0, .81))
    bore = M.cylinder(19,2.6,2.6,64)
    return ((cap + stem) - bore).simplify(.0005)


def thread(radius, pitch, height, clearance=0):
    """Scale the guard profile, keeping the same helix phase at z=0 on both parts."""
    scale = radius / MAJOR
    form = helix(clearance / scale).scale((scale, scale, pitch / PITCH))
    return (form ^ M.cylinder(height, radius+1, radius+1, 72)).simplify(.0001)


def drive_slot(half_length):
    """Recess in the bed-facing end with a pitched roof above the blade."""
    outline = C([[(-.65,-.2),(.65,-.2),(.65,1.05),(0,1.95),(-.65,1.05)]])
    cut = outline.extrude(2*half_length).rotate((90,0,90)).translate((-half_length,0,0))
    # Round the drive corners while retaining the full blade contact depth.
    slot = C.square((2*half_length-.7,.6), True).offset(.35, circular_segments=24)
    return cut ^ slot.extrude(2.4).translate((0,0,-.25))
