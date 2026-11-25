"""Build the gravity-release feeder, its oriented parts, and the review."""
import argparse
from io import BytesIO
from pathlib import Path
import json
import math
import shutil
import sys
from zipfile import ZIP_DEFLATED, ZipFile

import manifold3d as m
import numpy as np
import trimesh
from cadquery import Shape

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", required=True, type=Path, help="New build directory")
OUT = parser.parse_args().output.resolve()
OUT.mkdir(parents=True, exist_ok=False)
sys.path.insert(0, str(HERE.parent/"filament-drybox"/"cad"))
import direct_crank
import direct_interfaces
import outlet

outlet_config = outlet.load_config()
crank_config = direct_interfaces.config()

def from_cad(shape):
    points, triangles = shape.tessellate(.018,.135)
    mesh = trimesh.Trimesh([point.toTuple() for point in points],triangles)
    solid = m.Manifold(m.Mesh(mesh.vertices.astype(np.float32),mesh.faces.astype(np.uint32)))
    if not mesh.is_watertight or solid.status() != m.Error.NoError:
        raise ValueError("Drybox interface tessellation was not a valid solid")
    return solid

def native_brep(shape):
    # Match the tessellation of the native drybox interfaces used on the trial
    # plate. Round-trip in memory so the build never needs prior BREP files.
    stream = BytesIO()
    if not shape.exportBrep(stream):
        raise ValueError("Could not serialize a drybox interface")
    stream.seek(0)
    return Shape.importBrep(stream)

def yz_prism(points, x0, x1):
    return (m.CrossSection([points],m.FillRule.NonZero).extrude(x1-x0)
            .transform([[0,0,1,x0],[1,0,0,0],[0,1,0,0]]))

PIVOT = (-15.5, 0, -10)
IDLER_Z = 4.92
DRIVE = (0, 0, -12.52)
GRIP_DEG = -11.4
FILAMENT = .875
TREAD_RADIUS = 8.60
BODY_Z = -4
FACE_Y = -15.5
WALL_X = -45
FITTING_X = 34
KEY_MOUTH = -13.6
CAP_MAJOR = 62.4
CAP_PITCH = 2.4
CAP_FACE = FACE_Y
CAP_OUTER = 33.7
CAP_THREAD_END = 5.35
CAP_PILOT_RADIUS = 28.42
CAP_DRAW = 360*6.0/CAP_PITCH
GROOVE_DEPTH = 1.42
GROOVE_INNER_LIP = 25.67
GROOVE_OUTER_WALL = 27.91
BEAD_PROTRUSION = .52
FOOT_INNER = 25.16
FOOT_OUTER = 27.76
# Both sections use radius and distance below the housing face. The inside
# lip has a printable ~45° back slope to retain the wider TPU foot.
CAP_GROOVE_PROFILE = [
    (25.45,-.08),(28.05,-.08),(28.05,0),(GROOVE_OUTER_WALL,.15),
    (GROOVE_OUTER_WALL,1.22),(27.87,1.34),(27.77,GROOVE_DEPTH),
    (25.20,GROOVE_DEPTH),(25.10,1.36),(25.06,1.25),(25.06,.96),
    (GROOVE_INNER_LIP,.34),(GROOVE_INNER_LIP,.20),(25.45,0),
]
TPU_SEAL_PROFILE = [
    (25.29,GROOVE_DEPTH),(27.57,GROOVE_DEPTH),(FOOT_OUTER,1.23),
    (27.70,1.05),(27.34,.75),(26.96,.43),(26.85,.14),(26.82,-.22),
    (26.77,-.43),(26.71,-BEAD_PROTRUSION),(26.23,-BEAD_PROTRUSION),
    (26.12,-.43),(26.09,-.22),(26.04,.16),(26.02,.40),(25.61,.81),
    (FOOT_INNER,1.15),(FOOT_INNER,1.23),
]
INSERT_PUSH = 1.08
INSERT_TURN = 90.0
INSERT_UNSEAT = 12.0
EAR_START = WALL_X+4.30
EAR_END = EAR_START+4.60
EAR_RADIUS = 10.47
EAR_POCKET = 10.68
scene = trimesh.Scene()

def box(lo, hi):
    return m.Manifold.cube(np.subtract(hi,lo)).translate(lo)

def axial_y(radius,y0,y1,x=0,z=0,end=-1,sides=96):
    return m.Manifold.cylinder(y1-y0,radius,end,sides).rotate([-90,0,0]).translate([x,y0,z])

def axial_x(radius,x0,x1,end=-1):
    return m.Manifold.cylinder(x1-x0,radius,end,96).rotate([0,90,0]).translate([x0,0,0])

def turn_cap(part, angle, slide=0):
    return part.translate([0,0,-BODY_Z]).rotate([0,-angle,0]).translate([0,slide,BODY_Z])

def ring_y(points,face=CAP_FACE):
    profile=m.CrossSection([points],m.FillRule.EvenOdd)
    return m.Manifold.revolve(profile,160).rotate([-90,0,0]).translate([0,face,BODY_Z])

def ring_x(points,face):
    profile=m.CrossSection([points],m.FillRule.EvenOdd)
    return m.Manifold.revolve(profile,128).rotate([0,90,0]).translate([face,0,0])

def helical_envelope(z0,z1,root,pitch,depth,crest,foot,count,step,flank=0):
    angles=np.linspace(0,2*np.pi,count,endpoint=False)
    heights=np.linspace(z0,z1,int(np.ceil((z1-z0)/step))+1)
    phase=np.abs((heights[:,None]-pitch*angles[None,:]/(2*np.pi)
                  +pitch/2)%pitch-pitch/2)
    radius=root+depth*np.clip((foot+flank-phase)/(foot-crest),0,1)
    xyz=np.stack([radius*np.cos(angles),radius*np.sin(angles),
                  np.broadcast_to(heights[:,None],radius.shape)],axis=-1).reshape(-1,3)
    first,last=len(xyz),len(xyz)+1
    xyz=np.vstack([xyz,(0,0,z0),(0,0,z1)])
    faces=[]
    upper=(len(heights)-1)*count
    for i in range(count):
        j=(i+1)%count
        faces.extend([(first,j,i),(last,upper+i,upper+j)])
        for low in range(0,upper,count):
            a,b=low+i,low+j
            faces.extend([(a,b,b+count),(a,b+count,a+count)])
    solid=m.Manifold(m.Mesh64(xyz,np.asarray(faces,dtype=np.uint64)))
    assert solid.status() == m.Error.NoError
    return solid

def cap_thread(z0,z1,radial=.0,flank=.0):
    """Closed right-hand trapezoidal thread with a shared cap/socket phase."""
    root=CAP_MAJOR/2-1.10+radial
    solid=helical_envelope(z0,z1,root,CAP_PITCH,1.10,.17,.84,192,.045,flank)
    return solid.rotate([-90,0,0]).translate([0,CAP_FACE,BODY_Z])

def static_gland(inner,outer,depth,corner=.23):
    points=[(inner+.22,-.08),(outer+.12,-.08),(outer+.12,0),(outer,.14)]
    points.extend((outer-corner+corner*np.cos(a),depth-corner+corner*np.sin(a))
                  for a in np.linspace(0,np.pi/2,9))
    points.extend((inner+corner+corner*np.cos(a),depth-corner+corner*np.sin(a))
                  for a in np.linspace(np.pi/2,np.pi,9))
    points.extend([(inner,.73),(inner+.34,.15),(inner+.22,0)])
    return points

def sector_x(inner,outer,angle,width,x0,x1):
    angles=np.radians(np.linspace(angle-width/2,angle+width/2,41))
    yz=[(outer*np.cos(t),outer*np.sin(t)) for t in angles]
    yz.extend((inner*np.cos(t),inner*np.sin(t)) for t in angles[::-1])
    return yz_prism(yz,x0,x1)

def axial_model(shape, x):
    return from_cad(shape).rotate([0,90,0]).translate([x,0,0])

def shifted(shape,degrees):
    return shape.translate(np.negative(PIVOT)).rotate([0,degrees,0]).translate(PIVOT)

def exhibit(tag, solid, color, half=None):
    if half is not None:
        assert not half.is_empty(), tag
        exhibit(tag+"-cut",half,color)
    indexed=solid.to_mesh64()
    mesh=trimesh.Trimesh(indexed.vert_properties[:,:3],indexed.tri_verts,process=False)
    assert mesh.is_watertight and mesh.volume>0,tag
    mesh=mesh.smooth_shaded
    mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=color+[255], alphaMode="OPAQUE",metallicFactor=.06,roughnessFactor=.68))
    scene.add_geometry(mesh,node_name=tag,geom_name=tag)

blue=[47,109,157]
orange=[208,113,52]
green=[44,121,99]
steel=[162,180,194]
rubber=[36,88,87]
flange=[148,163,179]
crank_color=[236,189,86]

# The cap opening is the upward-facing datum when the housing prints.
# Match the inlet flange so the broad back of the housing is on the bed.
HOUSING_BACK=16.2
opening=24.3
body=(axial_y(26.8,CAP_FACE,10,z=BODY_Z)
      +axial_y(26.8,9.99,HOUSING_BACK,z=BODY_Z,end=24.6))
body-=axial_y(opening,CAP_FACE-.2,11,z=BODY_Z)
# Long sloping front collar joins the existing body without an abrupt shelf.
thread_collar=(axial_y(CAP_OUTER,CAP_FACE,CAP_FACE+6.1,z=BODY_Z)
          +axial_y(CAP_OUTER,CAP_FACE+6.08,1.2,z=BODY_Z,end=26.7))
thread_collar-=axial_y(opening,CAP_FACE-.25,1.25,z=BODY_Z)
body+=thread_collar
female=cap_thread(-.10,5.85,.24,.12)
female-=axial_y(CAP_PILOT_RADIUS,CAP_FACE-.20,CAP_FACE+6.02,z=BODY_Z)
lead=(axial_y(31.83,CAP_FACE-.05,CAP_FACE+.49,z=BODY_Z,end=30.92)
      -axial_y(CAP_PILOT_RADIUS,CAP_FACE-.10,CAP_FACE+.55,z=BODY_Z))
gland=ring_y(CAP_GROOVE_PROFILE)
cap_land=(axial_y(28.04,CAP_FACE-.030,CAP_FACE-.010,z=BODY_Z)
          -axial_y(25.45,CAP_FACE-.033,CAP_FACE-.007,z=BODY_Z))
gland_floor=(axial_y(27.65,CAP_FACE+GROOVE_DEPTH+.020,CAP_FACE+GROOVE_DEPTH+.050,z=BODY_Z)
             -axial_y(25.38,CAP_FACE+GROOVE_DEPTH+.015,CAP_FACE+GROOVE_DEPTH+.055,z=BODY_Z))
cap_receiver_rim=thread_collar-female-lead-gland

body+=axial_x(6.8,21.8,28,7.70)+axial_x(7.70,27.95,FITTING_X)
# A narrow web grows from the print bed into the underside of the outlet
# boss. Its end stays behind the fitting face and outside the socket.
outlet_foot=box((22.8,15.88,-1.55),(25.45,HOUSING_BACK,1.55))
outlet_web_tip=box((31.8,7.15,-3.22),(FITTING_X-.10,7.55,3.22))
body+=(outlet_foot+outlet_web_tip).hull()
stem=outlet_config["stem_thread"]
body+=axial_x(16.2,WALL_X,WALL_X+4.2)+axial_x(16.2,WALL_X+4.18,-34,12.25)
body+=axial_x(12.25,-34.03,-21.8,11.9)
seal_spec=outlet_config["wall_ring"]
body-=ring_x(static_gland(seal_spec["gland_inner_radius_mm"],
                          seal_spec["gland_outer_radius_mm"],seal_spec["gland_depth_mm"]),WALL_X)
wall_thickness=outlet_config["wall_thickness_mm"]
wall=box((WALL_X-wall_thickness,-23,-23),(WALL_X,25,27))
wall-=axial_x(outlet_config["panel_hole_diameter_mm"]/2,WALL_X-wall_thickness-.12,WALL_X+.1)
wall_seal=axial_model(outlet.elliptical_ring(
    seal_spec["compressed_mean_radius_mm"],seal_spec["compressed_axial_height_mm"],
    seal_spec["compressed_radial_width_mm"],seal_spec["gland_depth_mm"]/2),WALL_X)
nut=axial_model(native_brep(outlet.make_nut(outlet_config)),WALL_X)

# The insert goes in from the wall side, then turns into unequal blind seats.
# The entry slots lie entirely within the existing wall O-ring.
stem_shape=axial_model(native_brep(outlet.external_thread(stem["major_diameter_mm"],
                       stem["pitch_mm"],*stem["z_mm"])),WALL_X)
insert_core=axial_x(9.09,WALL_X-.06,EAR_END)
ears=[]
passages=axial_x(9.59,WALL_X-.14,EAR_END+INSERT_PUSH+.34)
rotation_chamber=axial_x(EAR_POCKET,EAR_START+INSERT_PUSH-.045,EAR_END+INSERT_PUSH+.25)
for angle,width in ((12,78),(192,60)):
    ears.append(sector_x(8.94,EAR_RADIUS,angle,width,EAR_START,EAR_END))
    passages+=sector_x(9.43,EAR_POCKET,angle-INSERT_TURN,width+4.2,
                       WALL_X-.15,EAR_START+INSERT_PUSH+.065)
    passages+=sector_x(9.43,EAR_POCKET,angle,width+3.0,
                       EAR_START-.040,EAR_START+INSERT_PUSH+.065)
bulkhead=stem_shape+insert_core+ears[0]+ears[1]
lip_seat=axial_x(3.0,WALL_X+stem["z_mm"][0]-.1,WALL_X+stem["z_mm"][0]+3.63)
bulkhead-=axial_x(2.18,WALL_X+stem["z_mm"][0]-.13,EAR_END+.23)+lip_seat
body-=passages+rotation_chamber

# Match the replacement bushing already sized for the earlier compact inlet.
stem_tip=WALL_X+stem["z_mm"][0]
inlet_bush=(axial_x(3.8,stem_tip-1.05,stem_tip+.015)
      +axial_x(3.08,stem_tip-.02,stem_tip+3.18)
      +axial_x(3.08,stem_tip+3.16,stem_tip+3.53,2.85))
inlet_bush-=(axial_x(2.31,stem_tip-1.12,stem_tip-.69,1.99)
      +axial_x(1.99,stem_tip-.70,stem_tip-.41)
      +axial_x(1.99,stem_tip-.42,stem_tip-.08,2.23)
      +axial_x(2.23,stem_tip-.09,stem_tip+3.25)
      +axial_x(2.23,stem_tip+3.24,stem_tip+3.62,2.37))

purchase=outlet_config["purchased_interfaces"]
fitting_origin=FITTING_X-purchase["shoulder_stop_z_mm"]
fitting=axial_model(outlet.fitting_envelope(outlet_config),fitting_origin)
socket_tool=native_brep(outlet.purchased_socket_tool(outlet_config))
body-=axial_model(socket_tool,fitting_origin)
body-=axial_x(2.25,19.8,FITTING_X+.15)

# The near-nip guide outlets are now cast into the housing. The incoming
# PTFE liner threads through the mounted insert into this fixed guide.
right_guide=axial_x(2.65,5.65,8.46,3.50)+axial_x(3.50,8.45,25.7,5.10)
guide_foot=box((5.65,10.96,-2.35),(24.8,11.25,2.35))
right_guide=(right_guide+guide_foot).hull()
body+=right_guide+right_guide.mirror([1,0,0])
body-=axial_x(2.16,5.60,FITTING_X+.18)+axial_x(2.16,EAR_END-.15,-5.60)
body-=axial_x(2.16,25.72,27.04,3.44)+axial_x(3.28,-34.76,-33.56,2.16)

# Pilots sit behind the arm and accept the two screws from the front.
pivot_block=axial_y(3.2,7.5,12.7,PIVOT[0],PIVOT[2])
pivot_pilot=axial_y(1.36,7.48,14.15,PIVOT[0],PIVOT[2])
idler_block=(axial_y(1.98,2,2.46,0,IDLER_Z)
             +axial_y(1.98,2.45,3.92,0,IDLER_Z,end=3.45)
             +axial_y(3.45,3.91,13.2,0,IDLER_Z))
idler_pilot=(axial_y(1.57,1.99,3.51,0,IDLER_Z)
             +axial_y(1.36,3.50,12.25,0,IDLER_Z))
body+=pivot_block+idler_block
drop_stop=box((11.3,6.85,-21.35),(14.4,11.3,-19.185))
grip_stop=box((11.3,6.45,-8.12),(14.4,11.3,-6.25))
body+=drop_stop+grip_stop
body-=female+lead+gland+pivot_pilot+idler_pilot

cap=(axial_y(CAP_OUTER,CAP_FACE-11.9,CAP_FACE,z=BODY_Z,sides=12)
     +axial_y(CAP_OUTER-1.7,CAP_FACE-13,CAP_FACE-11.88,z=BODY_Z,end=CAP_OUTER,sides=12))
cap-=axial_y(opening+.20,CAP_FACE-10.45,CAP_FACE+.2,z=BODY_Z)
male=cap_thread(0,CAP_THREAD_END)
nose=(axial_y(31.9,CAP_FACE-.06,CAP_FACE+4.44,z=BODY_Z)
      +axial_y(31.9,CAP_FACE+4.43,CAP_FACE+5.38,z=BODY_Z,end=29.89))
male=male^nose
cap+=(male+axial_y(29.85,CAP_FACE-.12,CAP_FACE+.23,z=BODY_Z)
      -axial_y(CAP_PILOT_RADIUS+.22,CAP_FACE-.16,CAP_FACE+5.68,z=BODY_Z))
# The annular stop is independent of the cap's angular position.
cap_stop=(axial_y(17.3,CAP_FACE-11.1,-21.06,z=BODY_Z,end=15.06)
          +axial_y(15.06,-21.08,-18.00,z=BODY_Z))
cap_stop-=axial_y(12.7,CAP_FACE-11.2,-17.94,z=BODY_Z)
cap+=cap_stop
closed_gland=gland^axial_y(28.15,CAP_FACE,CAP_FACE+GROOVE_DEPTH+.02,z=BODY_Z)
tpu_gasket=ring_y(TPU_SEAL_PROFILE)
seal_fill=tpu_gasket.volume()/closed_gland.volume()
seal_height=GROOVE_DEPTH+BEAD_PROTRUSION
seal_squeeze=BEAD_PROTRUSION/seal_height
seal_throat=GROOVE_OUTER_WALL-GROOVE_INNER_LIP
seal_foot=FOOT_OUTER-FOOT_INNER
seal_capture=seal_foot-seal_throat
# Check ±0.10 mm on finished axial dimensions and effective radial widths,
# plus up to 0.05 mm residual gap at the cap shoulder. These are checks
# against a dimensional allowance, not predictions of actual print accuracy.
minimum_crush=BEAD_PROTRUSION-.10-.10-.05
minimum_capture=seal_capture-.10-.10
maximum_fill=(seal_fill*(seal_foot+.10)/seal_foot*(seal_height+.10)/seal_height
              *seal_throat/(seal_throat-.10)*GROOVE_DEPTH/(GROOVE_DEPTH-.10))
# SF3X16SS flat-head envelope. Length includes the countersunk head.
def m3_screw(head,x,z):
    screw=(axial_y(3,head,head+1.50,x,z,end=1.50)
           +axial_y(1.5,head+1.48,head+15.75,x,z)
           +axial_y(1.5,head+15.74,head+16,x,z,end=1.2))
    return screw-axial_y(1.17,head-.03,head+1.13,x,z,sides=6)

def screw_clearance(head,back,x,z):
    return (axial_y(3.15,head-.15,head+.01,x,z)
            +axial_y(3.15,head,head+1.58,x,z,end=1.57)
            +axial_y(1.57,head+1.57,back+.02,x,z))

pivot_head=-2.5
pivot_pin=m3_screw(pivot_head,PIVOT[0],PIVOT[2])
pivot_sleeve=(axial_y(3.80,pivot_head-.08,3.55,PIVOT[0],PIVOT[2])
              +axial_y(2.28,3.54,7.50,PIVOT[0],PIVOT[2]))
pivot_sleeve-=screw_clearance(pivot_head,7.50,PIVOT[0],PIVOT[2])
ARM_BACK=7.43
back_a=axial_y(3.45,3.85,ARM_BACK,PIVOT[0],PIVOT[2])
back_b=axial_y(4.35,3.85,7.43,DRIVE[0],DRIVE[2])
back_c=box((8.2,3.85,-19.12),(16,7.43,-16.0))
arm=m.Manifold.batch_hull([back_a,back_b,back_c])
arm-=axial_y(2.41,-2.8,8.0,PIVOT[0],PIVOT[2])
arm-=axial_y(2.63,-3,7.6,DRIVE[0],DRIVE[2])
# The wide paddle projects ahead of the front rim for access from below.
paddle=m.Manifold.batch_hull([
    m.Manifold.cylinder(2.4,1.65,1.65,24).translate((x,y,-21.52))
    for x in (-4.45,14.70) for y in (-19.15,-14.35)
])
tab=(m.Manifold.batch_hull([
    box((8.1,6.3,-19.12),(15.85,ARM_BACK,-16.32)),
    box((8.4,-17.7,-21.25),(15.6,-17.5,-19.22)),
])+paddle)
arm+=tab
# The rear groove takes a flat-printed TPU clip. The user can pull the
# square-drive crank off without withdrawing the roller from the arm.
RETAINER_START, RETAINER_END = 7.64, 8.96
AXLE_REAR = 9.58
axle=(axial_y(2.5,KEY_MOUTH-.04,AXLE_REAR,DRIVE[0],DRIVE[2])
      -axial_y(2.61,RETAINER_START,RETAINER_END,DRIVE[0],DRIVE[2])
      +axial_y(2.04,RETAINER_START-.04,RETAINER_END+.04,DRIVE[0],DRIVE[2]))
drive_keeper=(axial_y(3.82,7.70,8.90,DRIVE[0],DRIVE[2])
              -axial_y(2.10,7.68,8.92,DRIVE[0],DRIVE[2])
              -box((0,7.68,DRIVE[2]-1.27),(4.1,8.92,DRIVE[2]+1.27)))
key_engagement=crank_config["axle"]["right_end_x"]-crank_config["port"]["crank_socket_x"][0]
key_tip=KEY_MOUTH-key_engagement
key=(axial_y(4.00,key_tip+.45,KEY_MOUTH+.06,0,DRIVE[2])
     ^box((-3.20,KEY_MOUTH-4.0,DRIVE[2]-3.20),
          (3.20,KEY_MOUTH+.10,DRIVE[2]+3.20)))
key+=m.Manifold.batch_hull([
    axial_y(r,y,y+.015,0,DRIVE[2]) ^ box((-flat,y-.01,DRIVE[2]-flat),
                                       (flat,y+.025,DRIVE[2]+flat))
    for y,r,flat in ((key_tip,3.5,2.7),(key_tip+.46,4.0,3.2))
])
drive_rim=axial_y(7.06,-4.65,3.57,DRIVE[0],DRIVE[2])
# The roller prints key-down. The underside grows from the shaft at
# about 42 degrees while preserving the tread seat and bearing journal.
drive_rim+=axial_y(2.49,-9.82,-4.64,DRIVE[0],DRIVE[2],end=7.06)
drive=drive_rim+axle+key
tread=(axial_y(7.75,-3.42,-2.64,0,DRIVE[2],end=TREAD_RADIUS)
       +axial_y(TREAD_RADIUS,-2.65,2.65,0,DRIVE[2])
       +axial_y(TREAD_RADIUS,2.64,3.42,0,DRIVE[2],end=7.75))
tread-=axial_y(6.99,-3.48,3.45,0,DRIVE[2])
idler=(axial_y(4,-2,2,0,IDLER_Z)
       -axial_y(1.5,-2.02,2.02,0,IDLER_Z))
idler_head=-4.42
idler_pin=m3_screw(idler_head,0,IDLER_Z)
# Match the 4 mm bearing width. The two 3.96 mm lands clamp only the inner ring.
idler_collar=(axial_y(3.72,idler_head-.08,-3.32,0,IDLER_Z)
               +axial_y(3.72,-3.33,-2.22,0,IDLER_Z,end=2.02)
               +axial_y(2.02,-2.23,-2,0,IDLER_Z))
idler_collar-=screw_clearance(idler_head,-2,0,IDLER_Z)

# Detail the shield seams and screw threads in the viewer. Keep the full
# nominal envelopes above for checking clearance.
def bearing_seam(inner,outer):
    groove=(axial_y(outer,-2.02,-1.94,0,IDLER_Z)
            -axial_y(inner,-2.03,-1.93,0,IDLER_Z))
    return groove+groove.mirror([0,1,0])

idler_display=idler-bearing_seam(2.07,2.16)-bearing_seam(3.35,3.53)
thread_stock=helical_envelope(1.44,16.02,1.25,.5,.25,.035,.18,32,.025).rotate([-90,0,0])

def show_screw(screw,head,x,z):
    screw_head=axial_y(3.08,head-.015,head+1.46,x,z)
    return screw^(screw_head+thread_stock.translate([x,head,z]))

# Exact crank geometry from the existing filament holder's CAD.
c = crank_config
crank=from_cad(direct_crank.build(c)).translate(
    [-c["port"]["crank_socket_x"][0],-c["bearings"]["axis_y"],0])
crank=crank.rotate([0,0,-90]).translate([0,KEY_MOUTH,DRIVE[2]])

# The lifted wheel meets the filament at the end of the modeled stroke.
x,_,z = np.array(DRIVE)-PIVOT
theta=math.radians(GRIP_DEG)
dx=PIVOT[0]+x*math.cos(theta)+z*math.sin(theta)
dz=PIVOT[2]-x*math.sin(theta)+z*math.cos(theta)
engaged_gap=math.hypot(dx,dz)-TREAD_RADIUS-FILAMENT
released=-DRIVE[2]-TREAD_RADIUS-FILAMENT
tube=(axial_x(2,-63,-5.65)-axial_x(1.22,-63.04,-5.59))
tube-=axial_x(1.22,-6.40,-5.59,1.50)
tube+=tube.mirror([1,0,0])
film=axial_x(FILAMENT,-70,70)
# Keep the tube ends clear of both rollers throughout the displayed travel.
wheel=drive+tread
samples=np.linspace(0,GRIP_DEG,13)
assert abs(engaged_gap) < .20 and released>2.8
assert max(abs((shifted(wheel,alpha)^tube).volume()) for alpha in samples) < .02
assert abs((idler^tube).volume()) < .02
# Check the closed cap can seat with the arm released, and the cap
# shoulder interferes with the arm if someone tries to lift it.
live=arm+wheel+drive_keeper
assert abs((cap^live).volume()) < .05
assert (cap_stop^shifted(tab,GRIP_DEG/12)).volume() > .08
assert max(abs((shifted(live,alpha)^body).volume()) for alpha in samples) < .02
assert len(body.decompose())==1 and len(pivot_sleeve.decompose())==len(idler_collar.decompose())==1
assert max(abs((shifted(live,alpha)^pivot_sleeve).volume()) for alpha in samples) < .02
assert abs((idler_collar^(idler+tube+body)).volume()) < .02
assert abs(((idler_pin+idler_collar+pivot_pin+pivot_sleeve)^film).volume()) < .02
assert abs((pivot_pin^pivot_sleeve).volume()) < .02
assert abs((idler_pin^idler_collar).volume()) < .02
assert abs((cap^(pivot_sleeve+idler_collar+pivot_pin+idler_pin)).volume()) < .02
assert (shifted(arm,.7)^drop_stop).volume()>.12
assert (shifted(arm,GRIP_DEG-.7)^grip_stop).volume()>.08
# The only intentional overlap with the axis is the driven nip at full squeeze.
assert (film^wheel).volume() < .01
def interference(a,b):
    return abs((a^b).volume())

assert max(interference(arm,drive+drive_keeper),interference(drive,drive_keeper))<.02
assert interference(crank,drive+drive_keeper)<.03
assert interference(arm,drive.translate([0,.40,0]))>1
assert interference(arm,drive_keeper.translate([0,-.40,0]))>.3
assert interference(drive,drive_keeper.translate([0,.16,0]))>.15
assert interference(drive,drive_keeper.translate([0,-.16,0]))>.15
assert len(drive_keeper.decompose())==len(drive.decompose())==1
assert max(interference(shifted(drive+drive_keeper,alpha),body)
           for alpha in samples)<.02

# Compare both standard bearings at the same filament tangent.
large_idler=axial_y(11,-3.5,3.5,0,IDLER_Z+7)
large_idler_overlap=interference(large_idler,body)
print(f"608 at the same tangent intersects the present housing by {large_idler_overlap:.1f} mm³",flush=True)
assert large_idler_overlap>1 and interference(idler,body)<.02

# Check the modeled motion with the gasket omitted from solid-body clashes.
covered = body+live+tube+idler+bulkhead+idler_collar+pivot_sleeve+idler_pin+pivot_pin
slot_seat=max(interference(turn_cap(cap,alpha,-CAP_PITCH*alpha/360),covered)
             for alpha in np.linspace(0,CAP_DRAW,103))
cap_entry=max(interference(turn_cap(cap,CAP_DRAW,shift),covered)
              for shift in np.linspace(-20,-6,20))
arm_extraction=max(interference(live.translate([0,-distance,0]),body+tube+idler)
                   for distance in np.linspace(0,29,30))
# Recreate the push, quarter turn and pull into the locating seats.
bulkhead_entry=max(interference(bulkhead.rotate([-INSERT_TURN,0,0]).translate([distance,0,0]),body)
                   for distance in np.linspace(-INSERT_UNSEAT,INSERT_PUSH,59))
bulkhead_turn=max(interference(bulkhead.rotate([angle,0,0]).translate([INSERT_PUSH,0,0]),body)
                  for angle in np.linspace(-INSERT_TURN,0,61))
bulkhead_seat=max(interference(bulkhead.translate([distance,0,0]),body)
                  for distance in np.linspace(0,INSERT_PUSH,24))
seat_contact=(bulkhead.translate([-.15,0,0])^body).volume()/(.15-.04)
# Test at the entry slots. Once fully pushed in, the chamber intentionally
# clears rotation at every angle.
wrong_key=interference(bulkhead.rotate([180-INSERT_TURN,0,0]).translate([-4.15,0,0]),body)
key_wiggle=min(interference(bulkhead.rotate([angle,0,0]),body) for angle in (-4,4))
wall_land=(axial_x(13.72,WALL_X+1.525,WALL_X+1.554)
             -axial_x(11.48,WALL_X+1.52,WALL_X+1.56))
wall_land_coverage=(body^wall_land).volume()/wall_land.volume()
crank_positions = [
    shifted(crank.translate(np.negative(DRIVE)).rotate([0,theta,0]).translate(DRIVE),alpha)
    for theta in range(0,360,15) for alpha in (0,GRIP_DEG)
]
crank_sweep=max(interference(part,body+tube) for part in crank_positions)
crank_wall_gap=min(part.bounding_box()[0]-WALL_X for part in crank_positions)
checks=dict(cap_screw=slot_seat,cap_entry=cap_entry,arm_extraction=arm_extraction,
            crank_sweep=crank_sweep,bulkhead_entry=bulkhead_entry,
            bulkhead_turn=bulkhead_turn,bulkhead_seat=bulkhead_seat)
print("Solid overlap checks (mm³)",checks,flush=True)
print("Retention area, wrong orientation interference, rotation interference, seal land",
      seat_contact,wrong_key,key_wiggle,wall_land_coverage,flush=True)
assert max(checks.values())<.09
assert seat_contact > 17
assert wrong_key > .25 and key_wiggle > .20
assert wall_land_coverage > .998
assert interference(crank,key)<.03
assert interference(turn_cap(cap,0,-.80),body)>1
assert interference(cap.translate([0,.09,0]),body)>1
assert crank_wall_gap>9.5
assert .22<seal_squeeze<.29 and .68<seal_fill<.77 and maximum_fill<.92
assert minimum_crush>.25 and minimum_capture>.14
assert (cap^cap_land).volume()/cap_land.volume()>.998
assert (body^gland_floor).volume()/gland_floor.volume()>.998
assert interference(tpu_gasket,body)<.01
# Axial removal intersects the lip even with the foot shifted outward by
# its available radial play. The gasket has to flex to exit the groove.
shifted_gasket=ring_y([(r+GROOVE_OUTER_WALL-FOOT_OUTER,d) for r,d in TPU_SEAL_PROFILE])
pull_contact=interference(shifted_gasket.translate([0,-.9,0]),body)
assert pull_contact>4
# Verify continuous annular contact inside the narrow crown even when the
# calculated minimum squeeze is applied. This checks the hard stop in 3D.
limit=CAP_FACE-.075
bead_contact=(axial_y(26.64,limit-.010,limit,z=BODY_Z)
              -axial_y(26.30,limit-.014,limit+.004,z=BODY_Z))
minimum_seal_pose=tpu_gasket.translate([0,BEAD_PROTRUSION-minimum_crush,0])
assert (cap^bead_contact).volume()/bead_contact.volume()>.998
assert (minimum_seal_pose^bead_contact).volume()/bead_contact.volume()>.998
print("TPU cap seal",dict(protrusion=BEAD_PROTRUSION,foot=seal_foot,throat=seal_throat,
      fill=seal_fill,maximum_fill=maximum_fill,minimum_crush=minimum_crush,
      minimum_capture=minimum_capture,pull_contact=pull_contact),flush=True)
assert max(interference(wall,body+bulkhead),interference(nut,body+bulkhead),
           interference(tube,body+fitting+bulkhead))<.08
# In the shown orientation gravity opens the arm at every crank phase.
def moment_about_pivot(part):
    data=part.to_mesh64()
    mesh=trimesh.Trimesh(data.vert_properties[:,:3],data.tri_verts,process=False)
    return mesh.volume*(mesh.center_mass[0]-PIVOT[0])

core_moment=min(moment_about_pivot(shifted(live,angle)) for angle in (0,GRIP_DEG))
assert core_moment+min(0,*(moment_about_pivot(part) for part in crank_positions))>0

# Reuse the complete cap rim on a shallow closed receiver. Its horizontal
# socket also checks the real push-fit and provides a dry leak-test port.
coupon=cap_receiver_rim+axial_y(32.5,-6.10,6.1,z=BODY_Z)
coupon-=axial_y(opening,-6.16,2.85,z=BODY_Z)
coupon_port=(axial_x(7.5,21.4,36.8).translate([0,-2.3,BODY_Z]))
coupon+=coupon_port
coupon-=axial_model(socket_tool,
                    36.8-purchase["shoulder_stop_z_mm"]).translate([0,-2.3,BODY_Z])
coupon-=axial_x(2.25,20.0,36.92).translate([0,-2.3,BODY_Z])
assert (coupon^gland_floor).volume()/gland_floor.volume()>.998
assert interference(tpu_gasket,coupon)<.01
assert abs(interference(shifted_gasket.translate([0,-.9,0]),coupon)-pull_contact)<.01
assert interference(cap.translate([0,.09,0]),coupon)>1
assert interference(turn_cap(cap,0,-.80),coupon)>1
assert max(interference(turn_cap(cap,alpha,-CAP_PITCH*alpha/360),coupon)
           for alpha in np.linspace(0,CAP_DRAW,71))<.10

def bed_pose(part, rotation):
    turned=part.rotate(rotation)
    lower=turned.bounding_box()[2]
    return turned.translate([0,0,-lower])

def physical_mesh(part):
    indexed=part.to_mesh64()
    mesh=trimesh.Trimesh(indexed.vert_properties[:,:3],indexed.tri_verts,process=False)
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0
    return mesh

print_parts={
    "crank-feeder-housing":bed_pose(body,[-90,0,0]),
    "screw-cap":bed_pose(cap,[90,0,0]),
    "keyed-wall-insert":bed_pose(bulkhead,[0,90,0]),
    "squeeze-arm":bed_pose(arm,[-90,0,0]),
    "drive-roller":bed_pose(drive,[90,0,0]),
    "pivot-sleeve":bed_pose(pivot_sleeve,[90,0,0]),
    "bearing-collar":bed_pose(idler_collar,[90,0,0]),
    "flange-and-fitting-coupon":bed_pose(coupon,[-90,0,0]),
    "tpu-95a-face-gasket":bed_pose(tpu_gasket,[-90,0,0]),
    "tpu-95a-drive-keeper":bed_pose(drive_keeper,[90,0,0]),
    "tpu-95a-drive-tread":bed_pose(tread,[90,0,0]),
    "tpu-95a-inlet-bushing":bed_pose(inlet_bush,[0,-90,0]),
}
for filename, part in print_parts.items():
    mesh=physical_mesh(part)
    mesh.export(OUT/(filename+".stl"))

exhibit("housing",body,blue,body.trim_by_plane([0,1,0],0))
# Peel away the front face in the capped cutaway to expose the inner stop.
exhibit("cap",cap,green,cap.trim_by_plane([0,1,0],-22.2))
exhibit("inlet-insert",bulkhead,[184,136,68],bulkhead.trim_by_plane([0,1,0],0))
exhibit("inlet-bushing",inlet_bush,[184,77,56],inlet_bush.trim_by_plane([0,1,0],0))
exhibit("arm",arm,orange)
exhibit("pivot",show_screw(pivot_pin,pivot_head,PIVOT[0],PIVOT[2]),steel)
exhibit("pivot-sleeve",pivot_sleeve,[206,109,66])
exhibit("drive",drive,[83,101,117])
exhibit("drive-keeper",drive_keeper,[26,123,97])
exhibit("tread",tread,rubber)
exhibit("idler",idler_display,steel)
exhibit("crank",crank,crank_color)
exhibit("idler-pin",show_screw(idler_pin,idler_head,0,IDLER_Z),steel)
exhibit("idler-collar",idler_collar,[188,83,59])
exhibit("wall",wall,[153,162,164],wall.trim_by_plane([0,1,0],0))
exhibit("wall-seal",wall_seal,[56,51,71])
exhibit("wall-nut",nut,[207,156,93])
exhibit("fitting",fitting,steel,fitting.trim_by_plane([0,1,0],0))
exhibit("tube",tube,flange,tube.trim_by_plane([0,1,0],0))
exhibit("inlet-tube",tube.trim_by_plane([-1,0,0],0),flange)
exhibit("outlet-tube",tube.trim_by_plane([1,0,0],0),flange)
exhibit("tpu-gasket",tpu_gasket,[64,67,88])
exhibit("filament",film,[250,160,62])
exhibit("housing-print",print_parts["crank-feeder-housing"].translate([-31,0,0]),blue)
exhibit("cap-print",print_parts["screw-cap"].translate([51,0,0]),green)
exhibit("insert-print",print_parts["keyed-wall-insert"].translate([49,-49,0]),[184,136,68])
scene.export(OUT/"model.glb",include_normals=True)
(OUT/"motion.json").write_text(json.dumps({"pivot":PIVOT,"drive":DRIVE,"capTurn":CAP_DRAW,"capDraw":6,
               "insertTurn":INSERT_TURN,"insertPush":INSERT_PUSH,"insertSlide":INSERT_UNSEAT,
               "insertSeatArea":round(seat_contact,1), "insertEarThickness":round(EAR_END-EAR_START,1),
               "capMajor":CAP_MAJOR,"capPitch":CAP_PITCH,
               "capSeal":{"depth":GROOVE_DEPTH,"protrusion":BEAD_PROTRUSION,
                   "throat":round(seal_throat,2),"foot":round(seal_foot,2),
                   "minimumCrush":round(minimum_crush,2),"minimumCapture":round(minimum_capture,2),
                   "fill":round(100*seal_fill,1),"maximumFill":round(100*maximum_fill,1),
                   "grooveProfile":CAP_GROOVE_PROFILE,"gasketProfile":TPU_SEAL_PROFILE},
               "wall":WALL_X,"fittingX":FITTING_X,"crankEngagement":round(key_engagement,2),
               "crankWallGap":round(crank_wall_gap,2),
               "squeezeDegrees":GRIP_DEG,"releaseGap":round(released,2),"engagedGap":round(engaged_gap,2)},indent=2))
print("Released roller clearance",round(released,2),"mm, grip gap",round(engaged_gap,3),"mm")
shutil.copyfile(HERE/"viewer.html", OUT/"index.html")
with ZipFile(OUT/"cap-fit-test.zip","w",ZIP_DEFLATED) as kit:
    for filename in ("screw-cap.stl","flange-and-fitting-coupon.stl","tpu-95a-face-gasket.stl"):
        kit.write(OUT/filename,filename)
    kit.write(HERE/"fit-test.txt","fit-test.txt")
