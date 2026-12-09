"""Printable lift-off feeder with two plain shaft journals and a taped test wheel."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import json

import manifold3d as m
import numpy as np

from dock_test_view_mesh import COLORS, export_glb, native_mesh, reference_parts, write_part
from drybox_connections import FACE_GROOVE, FACE_GASKET, GROOVE_DEPTH, GASKET_PROUD

if not __debug__:
    raise RuntimeError('Run the CAD build without Python optimization so fit checks are active')

p = ArgumentParser(description=__doc__)
p.add_argument('reference', type=Path)
p.add_argument('output', type=Path)
p.add_argument('--captive-collar',action='store_true')
p.add_argument('--sketch-key',action='store_true')
p.add_argument('--puzzle-key',action='store_true')
p.add_argument('--square-crank',action='store_true')
p.add_argument('--blunt-ptfe-roof',action='store_true')
p.add_argument('--print-feedback',action='store_true')
p.add_argument('--storage-cap',action='store_true')
args = p.parse_args()
if args.square_crank and (args.sketch_key or args.captive_collar):
    p.error('--square-crank uses the puzzle-key head and a separately printed collar')
if args.blunt_ptfe_roof and not args.square_crank:
    p.error('--blunt-ptfe-roof applies to the square-crank bench trial')
if args.print_feedback and not (args.square_crank and args.blunt_ptfe_roof):
    p.error('--print-feedback requires the audited square-crank bench design')
if args.storage_cap and not args.print_feedback:
    p.error('--storage-cap uses the current square-drive fit revision')
args.puzzle_key=args.puzzle_key or args.square_crank
round_keyed=args.sketch_key or args.puzzle_key
AXLE_Z = 14.60
PITCH = 3.20
TUBE_END = 6.90
PTFE_LEAD_DEPTH = .64
PTFE_LEAD_RADIUS = 1.65
TAPE = .18
NIP = 1.52
JOURNAL_BIAS = .20
AXLE_PITCH = 3.0
WRAPPED_R = AXLE_Z + .83 - NIP
BEARING_Z = -4.83
STORAGE_WHEEL_GAP = .90
BEARING_SEAT_Z = BEARING_Z + (1.25 - STORAGE_WHEEL_GAP if args.storage_cap else 0)
DRIVER_PORT_RISE = .20 if args.storage_cap else 0
DRIVER_R = 5.10
GRIP_X = -33.5


def box(low, high):
    return m.Manifold.cube(np.subtract(high,low)).translate(low)


def cylinder(radius, bottom, top, end=-1, sides=120):
    return m.Manifold.cylinder(top-bottom,radius,end,sides).translate([0,0,bottom])


def along_y(obj, z=AXLE_Z):
    return obj.rotate([-90,0,0]).translate([0,0,z])


def along_x(obj):
    return obj.rotate([0,90,0])


def axle(radius, start, end, tip=-1):
    return along_y(cylinder(radius,start,end,tip))


def keyed_wheel_opening(radius=5.62, flats=9.60, entry_length=.23):
    straight_hole = m.CrossSection.circle(radius,120)^m.CrossSection.square((flats,12),center=True)
    hole = straight_hole.extrude(6.50).translate([0,0,-3.25])
    # Break both entrances so a small first-layer ridge cannot block the key.
    entry = m.Manifold.batch_hull([
        straight_hole.offset(.18).extrude(.02).translate([0,0,3.16]),
        straight_hole.extrude(.02).translate([0,0,3.16-entry_length]),
    ])
    return along_y(hole+entry+entry.mirror([0,0,1]))


def side_printed_bore(radius,start,end):
    tangent=radius/np.sqrt(2)
    roof=m.CrossSection([[(tangent,-tangent),(2*tangent,0),(tangent,tangent)]])
    return axle(radius,start,end)+along_y(roof.extrude(end-start).translate([0,0,start]))


def ring(points):
    return m.Manifold.revolve(m.CrossSection([points],m.FillRule.EvenOdd),120)


def xz_prism(points, y0, y1):
    profile=m.CrossSection([[(x,-z) for x,z in points]],m.FillRule.EvenOdd)
    return profile.extrude(y1-y0).rotate([-90,0,0]).translate([0,y0,0])


def tapered_seat(r0,r1,x0,x1,z0,z1):
    flat=xz_prism([(x0,z0),(25,z0),(25,z1),(x1,z1)],-24,24)
    return cylinder(r0,z0,z1,r1)^flat


def teardrop(radius):
    tangent=radius/np.sqrt(2)
    roof=m.CrossSection([[(tangent,-tangent),(0,-2*tangent),(-tangent,-tangent)]],m.FillRule.EvenOdd)
    return m.CrossSection.circle(radius,120)+roof


def thread(start, stop, minor, pitch, depth, crest, flank, clearance=0, runout=.60, hand=1,
           seat_fit=0):
    """Full-depth trapezoid with a ramped entry and a rounded allowance."""
    n=120
    theta=np.arange(n)*2*np.pi/n
    z=np.linspace(start,stop,1+int(np.ceil((stop-start)/.06)))
    phase=np.abs((z[:,None]-hand*pitch*theta[None,:]/(2*np.pi)+pitch/2)%pitch-pitch/2)
    axial_allowance=clearance*.19
    assert pitch-crest-2*(flank+axial_allowance)>=.55,'Thread root flat too narrow'
    profile=depth*np.clip((crest/2+flank+axial_allowance-phase)/flank,0,1)
    envelope=np.clip(np.minimum(z-start,stop-z)/runout,0,1) if runout else np.ones(len(z))
    radius=minor+clearance+profile*envelope[:,None]
    radius += (seat_fit * np.clip(1 - (z - start) / (pitch / 2), 0, 1))[:, None]
    vertices=np.stack((radius*np.cos(theta),radius*np.sin(theta),np.broadcast_to(z[:,None],radius.shape)),axis=-1).reshape(-1,3)
    low,high=len(vertices),len(vertices)+1
    last=len(vertices)-n
    vertices=np.vstack((vertices,[0,0,start],[0,0,stop]))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend(((low,j,i),(high,last+i,last+j)))
        for k in range(0,last,n):
            a,b=k+i,k+j
            faces.extend(((a,b,b+n),(a,b+n,a+n)))
    return m.Manifold(m.Mesh64(vertices,np.asarray(faces,dtype=np.uint64)))


source=reference_parts(args.reference)
bearing,screw,nut=(source[name].translate([0,0,BEARING_SEAT_Z-BEARING_Z])
                   for name in ('bearing','bearing-screw','bearing-nut'))

# A single cup and a broad D-shaped seat replace the four little keys.
# The thread is wholly above the tube roof and its root is 2.96 mm thick.
main_thread=(22.95,PITCH,1.05,.82,.82)
if args.print_feedback:
    base=ring([(0,-13.40),(22.55,-13.40),(22.95,-13.00),(22.95,7.73),(0,7.73)])
else:
    base=ring([(0,-13.40),(24.85,-13.40),(25.25,-13.0),(25.25,-10.8),
               (22.95,-8.3),(22.95,7.73),(0,7.73)])
base+=thread(3.76,7.72,*main_thread,runout=.47)
if args.puzzle_key:
    # One outline, one flat shoulder. The circles are clearance and threads.
    key_notches=m.CrossSection([[(13.6,3.5),(20,3.5),(20,7.0),(13.6,7.0)],
                                [(-20,4.4),(-14.3,4.4),(-14.3,8.7),(-20,8.7)]])
    puzzle=m.CrossSection.square((31.8,31.8),center=True)-key_notches
    puzzle^=m.CrossSection.circle(19.70,120)
    puzzle=puzzle.offset(-.32).offset(.32,m.JoinType.Round)
    pocket_z=4.39
    base-=ring([(0,-9.78),(17.62,-9.78),(17.62,.1),(13.4,pocket_z),
                (13.4,7.94),(0,7.94)])
    base-=puzzle.offset(.18).extrude(3.63).translate([0,0,pocket_z])
    if not args.square_crank:
        # Open the rim under the wide rear knob without cutting the seat floor.
        base-=box((-2.8,15.4,7.08),(2.8,18,7.94))
else:
    base-=cylinder(17.62,-9.78,7.94)
    seat=tapered_seat(19.25,19.78,-16.41,-16.94,4.22,5.58)+cylinder(19.78,5.56,8.0)
    if args.sketch_key:
        seat=cylinder(20.06,4.39,8.0)
    base-=seat+cylinder(20.02,7.39,7.76)
# Thread-free first half turn and a 45-degree relief on the open collar rim.
collar=ring([(23.95,2.35),(27.00,2.35),(27.40,2.75),(27.40,8.46),
             (26.92,8.94),(18.48,8.94),(18.48,7.94),(22.95,7.94),
             (22.95,2.85)])
collar-=thread(2.32,7.84,*main_thread,clearance=.38,runout=0)
for i in range(6):
    collar-=cylinder(4.0,2.14,9.08).translate([30.93,0,0]).rotate([0,0,60*i])
if round_keyed and not args.square_crank:
    # One indexed opening lets the wider knob cross the collar during service.
    collar-=box((-5.10,17.25,7.02),(5.10,29,9.10))

# Integrated PTFE guide blocks with an outer lead-in.
if args.storage_cap:
    # Locate the tube at its inner end while keeping the rest of the bore
    # loose enough to feed a long tube through the fitting.
    tube_bore=(cylinder(2.10,TUBE_END,8.45) + cylinder(2.10,8.44,8.80,2.18) +
               cylinder(2.18,8.79,26.75))
else:
    tube_bore=cylinder(2.18,TUBE_END,26.75)
if not args.puzzle_key:
    roof=m.CrossSection([[(-1.58,1.5),(1.58,1.5),(0,3.08)]]).extrude(26.75-TUBE_END)
    # Local X becomes -Z when moved onto the filament axis.
    tube_bore+=roof.rotate([0,0,90]).translate([0,0,TUBE_END])
socket=along_x(tube_bore)
socket+=along_x(cylinder(2.18,21.92,23.65,2.92))
if args.puzzle_key:
    # Two bridge ends hold the PTFE. One taper takes the filament from
    # each tube to the open span against the rollers.
    guide=box((4.2,-3.85,-9.95),(22.9,3.85,3.65))
    guide^=cylinder(22.72,-10.05,4.2)
    # Stop the ramp while the bore is open, leaving a square, full-thickness
    # face at the inboard end of the closed roof.
    ramp_end,ramp_height=(9.65,2.03) if args.blunt_ptfe_roof else (14.4,3.75)
    guide-=xz_prism([(4.18,.58),(ramp_end,ramp_height),(ramp_end,4.3),(4.18,4.3)],-3.9,3.9)
    # Keep the inlet exit wider than the tube bore. On the outlet side,
    # bring the open ramp up toward the flared PTFE entrance.
    inlet_radius=1.45 if args.storage_cap else 1.55
    outlet_radius=1.34 if args.storage_cap else inlet_radius
    inlet_funnel=along_x(cylinder(1.85,4.18,TUBE_END+.03,inlet_radius)).mirror([1,0,0])
    outlet_funnel=along_x(cylinder(1.85,4.18,TUBE_END+.03,outlet_radius))

    # Flat rail tops sit below the tapered sides of the wheel.
    front=box((-5.5,-7.10,-10.0),(5.5,-2.17,.68))
    rear=box((-5.5,2.17,-10.0),(5.5,10.80,.68))
    cradle=guide+guide.mirror([1,0,0])+front+rear
    cradle-=inlet_funnel+outlet_funnel
else:
    guide=box((4.20,-4.75,-9.95),(22.9,4.75,3.90))
    nose_profile=[(4.18,-.84),(7.76,-.84),(10.85,-3.93),(10.85,-4.0),(4.18,-4.0)]
    guide-=m.CrossSection([nose_profile],m.FillRule.EvenOdd).extrude(9.7).rotate([-90,0,0]).translate([0,-4.85,0])
    trough=np.array([(4.18,-2.1),(TUBE_END+.08,-1.54),(TUBE_END+.08,1.54),(4.18,2.1)])
    guide-=m.CrossSection([trough]).extrude(4.7).translate([0,0,-1.37])
    # Bridge the exposed last span before each tube. The roof rises into
    # the beveled tube mouth and is cut back by the swept wheel envelope.
    hood=box((6.28,-3.45,-1.65),(9.45,3.45,3.62))
    hood-=xz_prism([(6.25,-1.38),(6.99,-1.38),(6.99,1.45),(6.25,1.25)],-1.55,1.55)
    hood-=axle(WRAPPED_R+.11,-3.33,3.33).translate([0,0,-.275])
    guide+=hood
    # The guide joins the cup from the inside and clears the rotating collar.
    guide^=cylinder(22.72,-10.05,4.20)

    # The bearing and nut drop in from the top. Solid cheeks can stand beside
    # the bearing because the screw goes in along its axis from the outside.
    front=box((-5.5,-7.10,-10.0),(5.5,-2.17,-2.24))
    rear=box((-5.5,2.17,-10.0),(5.5,9.70,-2.24))
    cheek=box((-5.5,2.16,-5.8),(5.5,4.84,.88))
    wheel_clearance=axle(WRAPPED_R+.22,-3.46,3.46).translate([0,0,-.44])
    cheeks=(cheek+cheek.mirror([0,1,0]))-wheel_clearance
    edge=box((4.23,1.48,-3.30),(6.85,2.30,.70))
    guide_ends=m.Manifold.batch_boolean([edge,edge.mirror([1,0,0]),edge.mirror([0,1,0]),
                                        edge.rotate([0,0,180])],m.OpType.Add)-wheel_clearance
    cradle=guide+guide.mirror([1,0,0])+front+rear+cheeks+guide_ends

hardware_slot=along_y(cylinder(1.78,-8.0,9.90)+cylinder(3.33,-8,-6.57)
                      +cylinder(3.34,-6.61,-4.79,1.78),BEARING_SEAT_Z)
nut_slot=box((-3.00,6.55,-8.26),(3.00,9.20,1.00 if args.puzzle_key else -2.10))
if args.print_feedback:
    # Parallel sides catch the hex flats. The lower facets locate the
    # nut close to the screw axis instead of letting it drop to a flat floor.
    half_width=2.85
    floor=BEARING_SEAT_Z-3.175-.08
    flank=floor+half_width/np.sqrt(3)
    nut_slot=xz_prism([(-half_width,flank),(0,floor),(half_width,flank),
                       (half_width,-.22),(3.15,.73),(-3.15,.73),(-half_width,-.22)],
                      6.55,9.20)
base+=cradle-hardware_slot-nut_slot
base-=socket+socket.mirror([1,0,0])


def driver_profile(radius):
    if args.puzzle_key:
        return m.CrossSection.circle(radius,120)
    return teardrop(radius)


port=along_y(driver_profile(DRIVER_R).extrude(18.55).translate([0,0,-27]),BEARING_Z+DRIVER_PORT_RISE)
base-=port

# A replaceable TPU stopper seals on the unthreaded port wall. The free
# part has 0.19 mm of radial interference at each of its two sealing ribs.
def driver_plug(extra):
    stations=[(-23.14,4.96),(-22.83,5.03),(-22.27,DRIVER_R+extra),(-21.72,4.99),
              (-21.11,DRIVER_R+extra),(-20.55,4.98),(-19.60,4.69)]
    bands=[]
    for (a,r0),(b,r1) in zip(stations,stations[1:]):
        lower=driver_profile(r0).extrude(.035).translate([0,0,a])
        upper=driver_profile(r1).extrude(.035).translate([0,0,b])
        bands.append(m.Manifold.batch_hull([lower,upper]))
    if args.print_feedback:
        # Flat face for printing, full rim for gripping, and a curved back
        # that follows the base. The two ribs still seal inside the port.
        flange=along_y(cylinder(6.24,-24.90,-24.60,6.52)+cylinder(6.52,-24.61,-21.65),
                       BEARING_Z)
        flange-=cylinder(22.98,-13.00,2.50)
    else:
        flange=along_y(cylinder(6.95,-25.30,-23.10),BEARING_Z)
        flange^=box((-8,-26,-8.24),(8,-23,1.88))
    return flange+along_y(m.Manifold.batch_boolean(bands,m.OpType.Add),BEARING_Z)


plug_print=driver_plug(.19)
plug_installed=driver_plug(-.016).translate([0,0,DRIVER_PORT_RISE])-base

# Fresh one-piece frame. The 3 mm rim is the clamp face; two full webs
# surround the axle, and two thick longitudinal webs tie them together.
foot=tapered_seat(19.32,19.70,-16.48,-16.86,4.44,5.42)+cylinder(19.70,5.40,7.90)
flange=(foot^box((-16.86,-13.70,4.42),(20,11.45,8.0)))-cylinder(15.30,4.40,8.0)
if args.puzzle_key:
    # Only the lower arc of the wheel passes through this flat plate.
    wheel_opening=m.CrossSection.square((26.0,7.1),center=True)
    flange=(puzzle-wheel_opening).extrude(3.46).translate([0,0,4.44])
front_head=box((-18.1,-13.70,4.99),(15.3,-3.65,24.72))
rear_head=box((-18.1,3.65,4.99),(15.3,11.45,24.72))
spine=box((-18.1,-10.40,4.99),(-14.42,10.40,24.72))
# A low tie ends in a 45-degree bridge when printed on the spine.
# Keep the rest of this side open around the wheel.
bridge_outline=[(11.92,-3.85),(15.77,0),(11.92,3.85),(18.18,3.85),(18.18,-3.85)]
tie=m.CrossSection([bridge_outline],m.FillRule.EvenOdd).extrude(2.91).translate([0,0,4.98])
head=(front_head+rear_head+spine+tie)^cylinder(18.18,4.91,25.0)
if args.puzzle_key:
    # The frame joins the plate inside its outline at the rim.
    head^=puzzle.extrude(3.52).translate([0,0,4.44])+box((-20,-20,7.95),(20,20,26))
    # Carry the two notches and their rounded edges straight up the frame.
    notch_clearance=key_notches.offset(.34)-puzzle
    head-=notch_clearance.extrude(22).translate([0,0,4.4])
head+=flange
head+=axle(7.26,3.44,4.08)
# Keep the clearance needed for printed round bores and put most of it
# below the shaft. The bore ceilings locate the wheel under upward load.
front_bore=side_printed_bore(6.41,-13.82,-3.40)+axle(6.80,-13.82,-13.15,6.41)
rear_bore=side_printed_bore(4.72,3.31,11.58)+axle(4.72,10.88,11.55,5.08)
if round_keyed:
    front_radius,rear_radius=(4.46,5.69) if args.square_crank else (6.29,4.60)
    head-=axle(front_radius,-13.82,-3.40).translate([0,0,-.07])
    head-=axle(rear_radius,3.31,11.58).translate([0,0,-.07])
elif args.captive_collar:
    # Both bores face the inverted build direction. The two diagonals
    # stop shaft drop at .23 mm while removing the flat bridge overhead.
    def inverted_bore(bore,shaft_radius,y0,y1):
        roof=AXLE_Z-(shaft_radius*np.sqrt(2)+.23)
        limits=xz_prism([(-10,roof+10),(0,roof),(10,roof+10),(10,28),(-10,28)],y0,y1)
        bore=bore.translate([0,0,-AXLE_Z]).rotate([0,90,0]).translate([0,0,AXLE_Z-JOURNAL_BIAS])
        return bore^limits
    head-=inverted_bore(front_bore,6.03,-14,-3.3)
    head-=inverted_bore(rear_bore,4.39,3.27,12)
else:
    head-=front_bore.translate([0,0,-JOURNAL_BIAS])^box((-20,-14,AXLE_Z-6.03-.23),(20,-3.3,28))
    head-=rear_bore.translate([0,0,-JOURNAL_BIAS])^box((-20,3.27,AXLE_Z-4.39-.23),(20,12,28))
# Shallow reliefs across the rim leave full-width clamp arcs and make the
# thrust shoulders accessible without interfering as the axle slides in.
head-=axle(7.36,-25.0,-13.75)+axle(7.36,11.52,25.0)
head-=xz_prism([(-22,4),(-16.38,4),(-16.83,5.45),(-16.83,26),(-22,26)],-20,20)
if args.print_feedback:
    # The raised arrow points toward +X, the right side viewed from the crank.
    arrow=m.CrossSection([[(-6.5,-.95),(2.5,-.95),(2.5,-2.5),
                           (6.5,0),(2.5,2.5),(2.5,.95),(-6.5,.95)]])
    arrow=arrow.extrude(.64).translate([0,-8.6,24.68])
    for x in (-5.0,-2.8,-.6):
        arrow-=box((x-.38,-9.7,25.06),(x+.38,-7.5,25.36))
    head+=arrow
    if args.storage_cap:
        # Counterclockwise from the crank side moves the bottom of the tire toward +X.
        def around_axle(radius, degrees):
            angle=np.deg2rad(degrees)
            return np.column_stack((radius*np.cos(angle),AXLE_Z+radius*np.sin(angle)))

        angles=np.linspace(62,143,21)
        arc=np.vstack((around_axle(9.15,angles),around_axle(8.25,angles[::-1])))
        tip=np.vstack((around_axle(7.55,[138]),around_axle(9.85,[138]),around_axle(8.70,[154])))
        head-=xz_prism(arc,-13.76,-13.20)+xz_prism(tip,-13.76,-13.20)

if args.sketch_key:
    # Top view of Nick's sketch, with the filament axis running left/right.
    # Both recesses are on the same long side and have different depths.
    outline=m.CrossSection([[(-13.35,-10.7),(13.35,-10.7),(13.35,3.0),(10.0,3.0),
        (10.0,6.65),(13.35,6.65),(13.35,10.7),(-13.35,10.7),(-13.35,7.5),
        (-11.1,7.5),(-11.1,3.7),(-13.35,3.7)]],m.FillRule.EvenOdd)
    tongue=(outline-outline.offset(-2.05)).extrude(3.57).translate([0,0,2.58])
    tongue-=box((-15,-4.85,2.50),(15,4.85,4.06))
    wheel_slot=axle(WRAPPED_R+.30,-3.55,3.55)
    tongue-=m.Manifold.batch_hull([wheel_slot.translate([0,0,-.28]),wheel_slot.translate([0,0,26])])
    head+=tongue
    receiver=(outline.offset(2.05)-outline.offset(.18)).extrude(14.00).translate([0,0,-9.70])
    base+=receiver-port-socket-socket.mirror([1,0,0])
    assert (tongue.rotate([0,0,180])^base).volume()>6

if args.captive_collar and args.sketch_key:
    # The rectangular tongue supplies the low print datum. The collar and
    # head start on the same layer, and two pairs of ramps trap the collar.
    stops=[]
    for x in (-1,1):
        for y in (-1,1):
            root=box((14.10,4.65,9.65),(16.64,7.60,9.76))
            cap=box((14.10,4.65,11.08),(18.10,7.60,11.56))
            arm=m.Manifold.batch_hull([root,cap])
            if x<0: arm=arm.mirror([1,0,0])
            if y<0: arm=arm.mirror([0,1,0])
            stops.append(arm)
    head+=m.Manifold.batch_boolean(stops,m.OpType.Add)
    collar_print_lift=2.58-2.35
    collar_release_support_height=0.0
elif args.captive_collar:
    # In the inverted print pose the collar starts just past the capture
    # shoulders. It slides towards the flange after its support is removed.
    ears=m.Manifold.batch_boolean(
        [box((x-2.85,y-2.7,22.38),(x+2.85,y+2.7,24.72)) for x in (-17.05,17.05) for y in (-7.1,7.1)],
        m.OpType.Add)
    head+=ears^cylinder(19.72,22.32,24.78)
    collar_print_lift=12.88
    collar_release_support_height=24.72-(collar.bounding_box()[5]+collar_print_lift)
    assert abs(collar_release_support_height-2.90)<.01

# A flat paddle prints against the plate across its entire length.
paddle=m.Manifold.batch_hull([axle(8.0,-34.50,-30.10),axle(7.25,-34.50,-30.10).translate([GRIP_X,0,0])])
key=axle(5.57,-3.42,3.28)^box((-4.70,-3.48,8.8),(4.70,3.34,20.4))
if args.square_crank:
    # Round journals and wheel drive carry over from the rear-insertion
    # study. Four flats in the crank transmit torque around the stud.
    crank_face=-34.50
    square_stop=-28.85
    square_tip=crank_face+.30
    square_clearance=.10
    square=m.CrossSection.square((7.20,7.20),center=True)^m.CrossSection.circle(4.20,120)
    nut_pitch=2.40
    nut_thread=(2.80,nut_pitch,.52,.70,.52)
    axle_key=key^axle(5.45,-3.43,3.30)
    headed_axle=axle(4.20,square_stop,-3.36)+axle_key+axle(5.43,3.24,11.72)
    nail_head=axle(6.9,11.63,13.46)+axle(6.9,13.43,13.90,6.44)
    # The rear head passes over the intact collar with its flats level.
    nail_head^=box((-7,11.60,AXLE_Z-5.30),(7,14,AXLE_Z+5.30))
    headed_axle+=nail_head
    headed_axle+=along_y(square.extrude(square_stop-square_tip+.02).translate([0,0,square_tip]))
    headed_axle+=along_y(thread(crank_face-7.70,square_tip+.05,*nut_thread))

    # The flat paddle face is the print datum and the nut's bearing face.
    rotor=paddle+axle(7.58,crank_face,-29.83)+axle(7.58,-29.88,-27.54,5.22)
    rotor+=axle(5.22,-27.56,-13.84)
    rotor-=axle(4.36,square_stop,-13.80)
    rotor-=along_y(square.offset(square_clearance).extrude(square_stop-crank_face+.08)
                    .translate([0,0,crank_face-.08]))
    keeper=along_y(cylinder(7.20,crank_face-7.15,crank_face,sides=6))
    keeper-=along_y(thread(crank_face-7.17,crank_face+.03,*nut_thread,clearance=.24,runout=0))
else:
    rotor=paddle+axle(7.88,-30.16,-27.48,5.22)+axle(5.22,-27.53,-14.52)
    rotor+=axle(7.08,-14.95,-13.91)
    rotor+=axle(6.03,-14.05,-3.30)
    rotor+=key+axle(4.39,3.16,11.67)
    axle_thread=(2.89,AXLE_PITCH,.86,.82,.71) if round_keyed else (2.42,AXLE_PITCH,.80,.82,.71)
    rotor+=along_y(thread(11.60,17.87,*axle_thread,hand=-1))
    # The short retainer bottoms on the plain shaft shoulder.
    keeper=ring([(0,21.4),(4.5,21.4),(4.92,20.97),(4.92,11.67),
                 (3.49,11.67),(2.42,12.55),(2.42,18.39),(0,18.39)])
    keeper-=thread(11.66,18.14,*axle_thread,clearance=.27,runout=0,hand=-1)
    keeper=along_y(keeper)
    keeper-=box((-1.15,19.62,AXLE_Z-6),(1.15,21.45,AXLE_Z+6))
    if round_keyed:
        keeper=reference_parts(args.reference.parent.parent/'geometry'/'bench.glb')['rear-keeper']

# Print the free-spinning grip as a separate captive pair with its axis
# upright. The cartridge screws into the flat-printed crank as one unit.
grip_thread=(2.52,2.40,.66,.68,.49)
grip_origin=-55.50
def at_grip(shape):
    return along_y(shape).translate([GRIP_X,grip_origin,0])


rotor+=axle(6.18,-30.16,-26.80,5.15).translate([GRIP_X,0,0])
rotor-=at_grip(thread(20.96,28.77,*grip_thread,clearance=.25,runout=0))
pin=ring([(0,0),(4.69,0),(4.69,2.67),(3.20,4.18),(3.20,19.06),
          (4.77,20.96),(4.77,20.995),(0,20.995)])
# Leave the lead-in and pilot turns alone. The shoulder end of the pin
# ramps up by 0.20 mm radially over half a turn in the existing socket.
pin+=thread(20.99,28.39,*grip_thread,runout=.48,seat_fit=.20 if args.storage_cap else 0)
pin-=box((-1,-6,-.05),(1,6,1.15))
grip=ring([(5.25,0),(8.80,0),(9.50,.8),(9.50,18.08),
           (8.45,19.13),(3.70,19.13),(3.70,4.25),(5.25,2.65)])
grip_pin=at_grip(pin)
grip_shell=at_grip(grip)

wheel=along_y(ring([(0,-3.15),(WRAPPED_R-1.28,-3.15),(WRAPPED_R-TAPE,-1.8),
                    (WRAPPED_R-TAPE,1.8),(WRAPPED_R-1.28,3.15),(0,3.15)]))
if args.print_feedback:
    wheel-=keyed_wheel_opening()
else:
    wheel-=axle(5.82,-3.25,3.25)^box((-4.98,-3.3,8.0),(4.98,3.3,21.0))
tape=along_y(ring([(WRAPPED_R-TAPE,-1.8),(WRAPPED_R,-1.8),
                   (WRAPPED_R,1.8),(WRAPPED_R-TAPE,1.8)]))
outlet_tube=along_x(cylinder(2,TUBE_END,28)-cylinder(1.25,TUBE_END-.05,28.05))
inlet_tube=outlet_tube.mirror([1,0,0])
if args.storage_cap:
    # Filament feeds toward +X. Keep the inlet exit square and flare the
    # mouth of the outlet tube so each handoff opens up before it narrows.
    outlet_tube-=along_x(cylinder(PTFE_LEAD_RADIUS+.0125,TUBE_END-.02,
                                  TUBE_END+PTFE_LEAD_DEPTH,1.25))
else:
    outlet_tube-=along_x(cylinder(1.73,TUBE_END-.02,TUBE_END+.65,1.25))
    inlet_tube=outlet_tube.mirror([1,0,0])
filament=along_x(cylinder(.875,-36,36))


def overlap(a,b):
    return abs((a^b).volume())


def motion(part,obstacles,axis,first,last,step=.2):
    direction=np.eye(3)[axis]
    return max(overlap(part.translate(direction*amount),obstacles)
               for amount in np.linspace(first,last,1+int(np.ceil(abs(last-first)/step))))


def spin(part,angle):
    return part.translate([0,0,-AXLE_Z]).rotate([0,angle,0]).translate([0,0,AXLE_Z])


parts={
    'Bench base':('thread-base',base,(0,0,0),(132,182)),
    'Docking collar':('thread-collar',collar,(180,0,0),(207,183)),
    'One-piece head':('solid-head',head,(0,0,0) if round_keyed else
                      (180,0,0) if args.captive_collar else (0,-90,0),(126,109)),
    'Tape-ready PLA wheel':('thread-tread',wheel,(90,0,0),(270,143)),
    'Captive crank grip':('grip-shell',grip_shell+grip_pin,(90,0,0),(256,108)),
    'TPU bearing-port plug':('driver-plug',plug_installed,(90,0,0),(156,154)),
}
if args.square_crank:
    parts.update({
        'Headed axle':('headed-axle',headed_axle,(-90,0,0),(224,136)),
        'Square-drive crank':('thread-rotor',rotor,(90,0,0),(191,111)),
        'Front retaining nut':('front-nut',keeper,(90,0,0),(228,76)),
    })
else:
    parts.update({
        'Crank and axle':('thread-rotor',rotor,(90,0,0),(191,111)),
        'Retaining knob':('rear-keeper',keeper,(-90,0,0),(228,76) if args.puzzle_key else (228,109)),
    })
installed=dict((name,part) for name,(_,part,_,_) in parts.items())
for name,part in installed.items():
    assert part.status()==m.Error.NoError and not part.is_empty(),(name,part.status())
drive=rotor+keeper+wheel+tape+grip_shell+grip_pin
if args.square_crank:
    drive+=headed_axle
offcut_pair=inlet_tube+outlet_tube
tip=m.Manifold.sphere(.875,32)
tip_stations=[(0,0),(2,.10),(4,.22),(TUBE_END-.7,.35),(TUBE_END,.42),
              (TUBE_END+.65,.25),(TUBE_END+1.7,.19),(TUBE_END+3,.12)]
if args.storage_cap:
    tip_stations=[(-8,.22),(-7.30,.23),(-TUBE_END,.25),(-6.50,.30),(-5.40,.38),
                  (-4,.22),(-2,.10),(0,0),(2,.10),(4,.35),(5.40,.39),(6.30,.42),
                  (TUBE_END,.38),(TUBE_END+PTFE_LEAD_DEPTH,.24),(8.60,.19),(9.90,.12)]
tips=[]
for theta in np.arange(0,2*np.pi,np.pi/4):
    points=[tip.translate([x,delta*np.cos(theta),delta*np.sin(theta)]) for x,delta in tip_stations]
    tips.append(m.Manifold.batch_boolean([m.Manifold.batch_hull([a,b]) for a,b in zip(points,points[1:])],m.OpType.Add))
if not args.storage_cap:
    tips += [path.mirror([1,0,0]) for path in tips]
checks={f'{left} / {right}':overlap(a,b) for (left,a),(right,b) in combinations(installed.items(),2)}
checks.update({
    'Drop-in bearing and nut':max(motion(part,base,2,0,14) for part in (bearing,nut)),
    'Whole M3 screw enters from outside':motion(screw,base+bearing+nut,1,-24,0,.08),
    'Driver envelope to the shoulder':overlap(
        along_y(cylinder(4.90,-27.0,-8.55),BEARING_SEAT_Z),base),
    'PTFE insertion':max(motion(outlet_tube,base,0,0,20),
                         motion(inlet_tube,base,0,-20,0)),
    'Filament centerline':overlap(filament,base),
    'Guided filament across the PTFE handoffs':max(overlap(path,base+offcut_pair) for path in tips),
    'Collar slides between the print position and the flange':motion(
        collar,head,2,0,collar_print_lift if args.captive_collar else 28),
    'Wheel into head':motion(wheel+tape,head,2,0,25),
    'Grip spins on captive pin':max(overlap(pin.rotate([0,0,angle]),grip) for angle in range(0,360,15)),
    'Grip cartridge screws onto paddle':max(
        overlap(at_grip(pin.rotate([0,0,-360*d/grip_thread[1]])).translate([0,-d,0]),rotor)
        for d in np.linspace(0,8,81)),
    'Collar can draw head home':max(overlap(collar.rotate([0,0,-360*d/PITCH]).translate([0,0,-d]),base)
                                   for d in np.linspace(0,.09,21)),
    'Docking thread cycle':max(overlap(collar.rotate([0,0,d*360/PITCH]).translate([0,0,d]),base)
                               for d in np.linspace(0,6,101)),
    'Head lift after collar catches':motion(head+drive,base+offcut_pair,2,0,9),
    'Drive rotation through vertical travel':max(
        overlap(spin(drive,degrees).translate([0,0,z]),base+head+collar+offcut_pair)
        for degrees in np.arange(0,360,10) for z in (-.225,0,.125)),
    'Drive clears base after head seats':max(
        overlap(spin(drive,degrees).translate([0,0,-.26]),base+offcut_pair)
        for degrees in np.arange(0,360,10)),
})
if args.square_crank:
    checks.update({
        'Axle inserts from rear':motion(headed_axle,head+wheel+collar,1,0,57,.08),
        'Crank slides over stud onto square':motion(rotor,headed_axle+head+collar,1,-15,0,.08),
        'Front nut threads onto axle':max(
            overlap(spin(keeper,-d*360/nut_pitch).translate([0,-d,0]),headed_axle+rotor+grip_pin+grip_shell)
            for d in np.linspace(0,11,221)),
        'Drive clears with axle shifted to either stop':max(
            overlap(spin(drive,d).translate([0,y,z]),base+head+collar+offcut_pair)
            for d in np.arange(0,360,10) for z in (-.225,.125) for y in (-.10,.13)),
    })
    assert overlap(rotor.translate([0,.12,0]),headed_axle)>.05,'Crank must seat on the axle shoulder'
    assert overlap(keeper.translate([0,.12,0]),rotor)>.10,'Nut must seat on the crank'
else:
    checks.update({
        'Axle through rigid wheel':motion(rotor,head+wheel,1,-48,0),
        'Rear knob reaches thread over docking collar':max(
            overlap(spin(keeper,-d*360/AXLE_PITCH).translate([0,d,z]),rotor.translate([0,0,z])+head+collar)
            for d in np.linspace(0,23,117) for z in (-.23,0,.13)),
    })
bad={name:round(volume,6) for name,volume in checks.items() if volume>.002}
if bad:
    raise RuntimeError(json.dumps(bad,indent=2))
assert overlap(collar.translate([0,0,-.14]),head)>1,'Flange must take clamp load'
assert overlap(collar.translate([0,0,.65]),rotor+keeper)>.2,'Collar must catch under shaft'
assert overlap(head.translate([0,0,-.075]),base)>.3,'Base must support head'
assert overlap(head.rotate([0,0,180]),base)>.2,'The key must block reversed installation'
if args.puzzle_key:
    assert overlap(head.rotate([0,0,180]),base)>4,'The one flat profile must reject reversal'
assert all(overlap(grip.translate([0,0,d]),pin)<.002 for d in (-.42,.42))
assert all(overlap(grip.translate([0,0,d]),pin)>.02 for d in (-.68,.68))
if args.storage_cap:
    assert overlap(grip_pin.translate([0,.003,0]),rotor)<.002,'Grip pin must reach the shoulder'
    assert overlap(grip_pin.translate([0,.045,0]),rotor)>.02,'The pin shoulder must seat on the crank'
assert overlap(plug_print.translate([0,0,DRIVER_PORT_RISE]),base)>2,'The free TPU plug must compress on insertion'
if args.captive_collar:
    pull_test=2.0 if args.sketch_key else .85
    for angle in range(0,360,15):
        rotated=collar.rotate([0,0,angle])
        assert overlap(rotated.translate([0,0,collar_print_lift+pull_test]),head)>1
        assert overlap(rotated.translate([0,0,collar_print_lift]),head)<.002


args.output.mkdir(parents=True,exist_ok=False)
area={}
islands={}
for name,(_,shape,orientation,_) in parts.items():
    if name=='TPU bearing-port plug':
        shape=plug_print
    assert shape.status()==m.Error.NoError and len(shape.decompose())==(2 if name=='Captive crank grip' else 1),name
    shape=shape.rotate(orientation).simplify(.003)
    low_x,low_y,low_z,high_x,high_y,high_z=shape.bounding_box()
    shape=shape.translate([-(low_x+high_x)/2,-(low_y+high_y)/2,-low_z])
    area[name]=round(shape.slice(.10).area(),3)
    assert area[name]>30,(name,area[name])
    islands[name]=[]
    previous=shape.slice(.10)
    for z in np.arange(.30,high_z-low_z,.20):
        current=shape.slice(float(z))
        for item in current.decompose():
            if item.area()>.5 and (item^previous).area()<.05:
                islands[name].append(round(float(z),2))
        previous=current
    # The drybox build exports its validated wall base in print/.
    if not args.storage_cap or name!='Bench base':
        write_part(args.output/f'{name}.stl',shape)
layout={material:{name:data[3] for name,data in parts.items()
                 if name.startswith('TPU ')==(material=='TPU')} for material in ('PLA','TPU')}
if args.storage_cap:
    layout['PLA'].pop('Bench base')
if args.captive_collar:
    pair=head+collar.translate([0,0,collar_print_lift])
    if not args.sketch_key:
        pair=pair.rotate([180,0,0])
    pair=pair.translate([0,0,-pair.bounding_box()[2]]).simplify(.003)
    assert len(pair.decompose())==2,'The head and collar must start separate'
    write_part(args.output/'Captive head and collar.stl',pair)
    layout['PLA'].pop('One-piece head')
    layout['PLA'].pop('Docking collar')
    layout['PLA']['Captive head and collar']=(143,179)
    layout['PLA']['Bench base']=(213,179)
(args.output/'layout.json').write_text(json.dumps(layout,indent=2))
proof={'overlap_mm3':checks,'footprint_mm2':area,'unsupported_starts_z':islands,'wrapped_nip_mm':NIP,
       'tape_nominal_mm':TAPE,'thread_pitch_mm':PITCH,'tube_tip_spacing_mm':2*TUBE_END,
       'driver_nominal_diameter_mm':2*DRIVER_R,'TPU_radial_squeeze_mm':.19}
if args.captive_collar:
    proof['collar_print_height_mm']=collar_release_support_height
(args.output/'proof.json').write_text(json.dumps(proof,indent=2))
print(json.dumps(proof,indent=2))
COLORS.update({'thread-base':'416d99','thread-collar':'c16b2f','solid-head':'785fa4',
               'thread-rotor':'b0862d','thread-tread':'267e62','rear-keeper':'924c67',
               'grip-shell':'74923c','grip-pin':'acae4a','driver-plug':'9d4e92',
               'headed-axle':'327c94','front-nut':'a44e63'})
view={key:native_mesh(shape) for key,shape,_,_ in parts.values()}
view['grip-shell']=native_mesh(grip_shell)
view['grip-pin']=native_mesh(grip_pin)
for key,shape in {'bearing':bearing,'bearing-screw':screw,'bearing-nut':nut,'left-tube':inlet_tube,
                  'right-tube':outlet_tube,'filament':filament-tape-bearing}.items():
    view[key]=native_mesh(shape)
if args.puzzle_key:
    COLORS['wheel-tape']='30363a'
    view['wheel-tape']=native_mesh(tape)
export_glb(args.output/'bench.glb',view)
if args.puzzle_key:
    export_glb(args.output/'dock-thread-puzzle.glb',{key:view[key] for key in ('thread-base','solid-head')})
    outlines=[[[round(float(c),4) for c in point] for point in shape.to_polygons()[0]]
              for shape in (puzzle.offset(.18),puzzle)]
    template=Path(__file__).with_name('dock-thread-puzzle.html').read_text()
    (args.output/'dock-thread-puzzle.html').write_text(
        template.replace('/* CAD outlines */ null',json.dumps(outlines,separators=(',',':'))))

if args.storage_cap:
    storage=args.output/'storage'
    storage.mkdir()
    face=7.73
    # Same wide-foot gasket section as the prior cap, scaled across the
    # radius to sit on the continuous annular face of this base.
    def sealed_profile(profile, radial_shift=0):
        return ring([(21.39+.80*(r-26.50)+radial_shift,face+depth) for r,depth in profile])

    lid=ring([(0,face),(23.33,face),(23.33,4.45),(24.45,3.68),
              (26.50,3.68),(27.0,4.18),(27.0,10.35),(26.50,10.85),(0,10.85)])
    lid-=thread(3.64,face,*main_thread,clearance=.38,runout=0)
    for angle in range(0,360,60):
        lid-=cylinder(3.6,3.64,10.87).translate([29.87,0,0]).rotate([0,0,angle])
    # A broad bar provides leverage from above and a flat bed contact in the crown-down print pose.
    grip_base=[cylinder(5.0,10.82,10.86).translate([x,0,0]) for x in (-15.5,15.5)]
    grip_top=[cylinder(3.5,16.65,16.75).translate([x,0,0]) for x in (-13.75,13.75)]
    lid+=m.Manifold.batch_hull(grip_base+grip_top)
    lid-=sealed_profile(FACE_GROOVE)
    free_gasket=sealed_profile(FACE_GASKET)
    groove=sealed_profile(FACE_GROOVE)

    def ring_witness(inner,outer,z):
        return cylinder(outer,z-.02,z)-cylinder(inner,z-.025,z+.01)

    land=ring_witness(21.18,21.49,face)
    minimum_crush=.35
    bead_edges=[radius for radius,depth in FACE_GASKET if depth == -GASKET_PROUD]
    pulled=sealed_profile(FACE_GASKET,.12).translate([0,0,-.85])
    cap_checks={
        'thread_cycle_max_overlap_mm3':max(
            overlap(lid.rotate([0,0,360*d/PITCH]).translate([0,0,d]),base)
            for d in np.linspace(0,6,121)),
        'gasket_lid_overlap_mm3':overlap(free_gasket,lid),
        'land_coverage':overlap(base,land)/land.volume(),
        'minimum_crush_contact_coverage':
            overlap(free_gasket.translate([0,0,GASKET_PROUD-minimum_crush]),land)/land.volume(),
        'gasket_retention_overlap_mm3':overlap(pulled,lid),
        'hard_stop_overlap_mm3':overlap(lid.translate([0,0,-.075]),base),
        'gasket_proud_mm':GASKET_PROUD,
        'gasket_free_height_mm':GROOVE_DEPTH+GASKET_PROUD,
        'gasket_bead_face_width_mm':.80*(max(bead_edges)-min(bead_edges)),
        'nominal_axial_squeeze':GASKET_PROUD/(GROOVE_DEPTH+GASKET_PROUD),
        'nominal_gland_fill':free_gasket.volume()/(groove^cylinder(24,face,face+GROOVE_DEPTH+.01)).volume(),
    }
    assert cap_checks['thread_cycle_max_overlap_mm3']<.002,cap_checks
    assert cap_checks['gasket_lid_overlap_mm3']<.002,cap_checks
    assert cap_checks['land_coverage']>.998 and cap_checks['minimum_crush_contact_coverage']>.998,cap_checks
    assert cap_checks['gasket_retention_overlap_mm3']>2 and cap_checks['hard_stop_overlap_mm3']>1,cap_checks
    assert .68<cap_checks['nominal_gland_fill']<.80,cap_checks
    for name,shape in [('Storage lid',lid),('TPU lid gasket',free_gasket)]:
        printable=shape.rotate([180,0,0])
        PRINT_Z=printable.bounding_box()[2]
        printable=printable.translate([0,0,-PRINT_Z]).simplify(.003)
        assert len(printable.decompose())==1,(name,printable.status())
        assert printable.slice(.10).area()>100,name
        write_part(storage/f'{name}.stl',printable)
    COLORS.update({'storage-lid':'c16b2f','face-gasket':'972d62','gasket-seated':'972d62'})
    fitted_gasket=free_gasket^box((-24,-24,face),(24,24,face+GROOVE_DEPTH+.02))
    extras={'storage-lid':lid,'face-gasket':free_gasket,'gasket-seated':fitted_gasket}
    export_glb(storage/'storage.glb',view|{key:native_mesh(shape) for key,shape in extras.items()})
    (storage/'seal-proof.json').write_text(json.dumps(cap_checks,indent=2))
    print(json.dumps(cap_checks,indent=2))
