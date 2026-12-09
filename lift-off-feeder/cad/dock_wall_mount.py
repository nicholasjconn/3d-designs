"""Build the drybox-mounted feeder, print meshes, and review assembly."""
from pathlib import Path
import importlib.util
import json
import sys
from zipfile import ZIP_DEFLATED, ZipFile

import manifold3d as m
import numpy as np

from dock_test_view_mesh import COLORS, export_glb, native_mesh
from drybox_connections import wall_insert


if not __debug__:
    raise RuntimeError('Run the CAD build without Python optimization so fit checks are active')

HERE = Path(__file__).resolve().parent
reference, drybox_source, output = map(Path, sys.argv[1:])

# Read the same GLB and primitive helpers used by the bench CAD.
sys.argv[1:] = [str(reference), str(output)]
bench = {}
bench_source = (HERE / 'dock_thread_rebuild.py').read_text()
helpers, boundary, _ = bench_source.partition('\nsource=reference_parts(args.reference)')
if not boundary:
    raise RuntimeError('The bench CAD helper boundary is missing')
exec(helpers, bench)
parts = bench['reference_parts'](reference)
box, cylinder, along_x = (bench[name] for name in ('box', 'cylinder', 'along_x'))
ring, xz_prism = (bench[name] for name in ('ring', 'xz_prism'))

drybox = {'__file__': str(drybox_source.resolve())}
exec(compile(drybox_source.read_text(), str(drybox_source), 'exec'), drybox)
spec = drybox['load_config']()
wall_x = -47.0
liner_tip = bench['TUBE_END']
collar_bottom = 3.68
neck_roof = 3.28
floor_z = -15.0
wheel_gap = bench['STORAGE_WHEEL_GAP']
journal_clearance = .16


def from_drybox(shape, origin_x=wall_x):
    """Place canonical drybox geometry on the filament axis."""
    points, triangles = shape.tessellate(.035, .10)
    vertices, indices = np.unique(
        np.array([point.toTuple() for point in points]).round(7), axis=0, return_inverse=True)
    mesh = m.Mesh64(vertices, indices.reshape(-1)[np.asarray(triangles)].astype(np.uint64))
    mesh.merge()
    solid = m.Manifold(mesh)
    assert solid.status() == m.Error.NoError, solid.status()
    return along_x(solid).translate([origin_x, 0, 0])


flange_spec = spec['flange']
flange = drybox['cylinder'](flange_spec['diameter_mm'] / 2, *flange_spec['z_mm'])
flats = flange_spec['across_flats_mm'] / 2
flange = from_drybox(flange) ^ box((-48, -20, -flats), (-42, 20, flats))
flange_half_width = flange_spec['diameter_mm'] / 2
flange += box((wall_x, -flange_half_width, floor_z),
              (wall_x + flange_spec['z_mm'][1], flange_half_width, .01))
# Keep a full-width load path from the bayonet socket to the neck. The
# thinnest backing behind the socket is now 2.23 mm axially.
flange_back = wall_x + 12.55
flange += along_x(cylinder(14.15, wall_x + 3.98, flange_back, 12.40))
flange += box((wall_x + 3.95, -14.15, floor_z), (flange_back, 14.15, .02))
thread_spec = spec['stem_thread']
stem = from_drybox(drybox['external_thread'](
    thread_spec['major_diameter_mm'], thread_spec['pitch_mm'], *thread_spec['z_mm']))
stem += along_x(cylinder(8.1, wall_x - .08, wall_x + .08))
wall_ring = spec['wall_ring']
gland = cylinder(wall_ring['gland_outer_radius_mm'], wall_x - .05,
                 wall_x + wall_ring['gland_depth_mm'])
gland -= cylinder(wall_ring['gland_inner_radius_mm'], wall_x - .06,
                  wall_x + wall_ring['gland_depth_mm'] + .02)
flange -= along_x(gland)

wall_thickness = spec['wall_thickness_mm']
panel = box((wall_x - wall_thickness, -22, -25), (wall_x, 22, 25))
panel -= along_x(cylinder(spec['panel_hole_diameter_mm'] / 2,
                         wall_x - wall_thickness - .05, wall_x + .05))
neck = m.CrossSection([
    [(wall_x + 3.9, -12), (-37, -7), (-20.7, -7),
     (-20.7, 7), (-37, 7), (wall_x + 3.9, 12)]
]).extrude(neck_roof - floor_z).translate([0, 0, floor_z])
insert, insert_socket, insert_turn, insert_push = wall_insert(bench, stem, wall_x)
bridge = (flange + neck) - (along_x(cylinder(2.18, -60, -20.65)) + insert_socket)

# Reuse the original drybox cap and exterior radial seal. Position its
# mouth just outside the lid so the cap can be removed independently.
outlet_origin = 24.40
cap_thread = spec['cap_thread']
seal_neck = spec['seal_neck']
radial_ring = spec['radial_ring']
cap_pitch = cap_thread['pitch_mm']
cap_mouth = outlet_origin + spec['cap']['mouth_z_mm']
cap_end = outlet_origin + spec['cap']['blind_z_mm']
neck_start, seat_x = [outlet_origin + z for z in seal_neck['z_mm']]
clip_path = drybox_source.with_name('clip.py').resolve()
sys.path.insert(0, str(clip_path.parent))
clip_spec = importlib.util.spec_from_file_location('drybox_filament_stop', clip_path)
clip = importlib.util.module_from_spec(clip_spec)
clip_spec.loader.exec_module(clip)
collet = (seat_x + spec['fitting_envelope']['reference_total_length_mm'] -
          spec['fitting_envelope']['reference_thread_length_mm'])
filament_stop = from_drybox(clip.build(clip.load_config(), spec), collet)
tail_length = spec['tail']['exposed_tail_mm']
cap = from_drybox(drybox['make_cap'](spec), outlet_origin)
outlet_neck = from_drybox(drybox['make_body'](spec), outlet_origin)
outlet_neck ^= box((neck_start+.005,-15,-15),(seat_x+.01,15,15))
neck_radius = seal_neck['diameter_mm'] / 2
outlet_neck ^= along_x(cylinder(20,neck_start-.02,seat_x-.60) +
                       cylinder(neck_radius,seat_x-.60,seat_x+.01,neck_radius-.60))

# Leave 0.35 mm nominal radial thread clearance with the existing cap.
# Smooth the underside of the thread so supports contact its root.
male_major = cap_thread['major_diameter_mm'] - .30
root_radius = drybox['minor_diameter'](male_major,cap_pitch) / 2
male = from_drybox(drybox['external_thread'](male_major,cap_pitch,*cap_thread['z_mm']), outlet_origin)
male ^= box((cap_mouth-.01,-15,-7.60),(neck_start-.004,15,15))
male += along_x(cylinder(root_radius,cap_mouth-.20,neck_start-.005))
outlet_neck += along_x(cylinder(neck_radius-.045,neck_start-.07,neck_start+.07))

# The ring sits in the exposed groove when the cap comes off.
root = radial_ring['root_diameter_mm'] / 2
ring_mid = sum(radial_ring['gland_z_mm']) / 2
stretch = 2 * root / radial_ring['nominal_id_mm']
free_cs = radial_ring['cross_section_mm'] / np.sqrt(stretch)
cap_ring = from_drybox(drybox['elliptical_ring'](root+free_cs/2,free_cs,free_cs,ring_mid),outlet_origin)
cap_seated = from_drybox(drybox['elliptical_ring'](
    radial_ring['compressed_mean_radius_mm'],radial_ring['compressed_axial_height_mm'],
    radial_ring['compressed_radial_width_mm'],ring_mid),outlet_origin)
socket = spec['purchased_interfaces']
socket_origin = seat_x - socket['shoulder_stop_z_mm']
relief_x, relief_end = [socket_origin + value for value in socket['tip_relief_z_mm']]
relief_radius = socket['tip_relief_diameter_mm'] / 2
bore_radius = 2.18
socket_tool = from_drybox(drybox['purchased_socket_tool'](spec), socket_origin)
guide_start = relief_x - (relief_radius - bore_radius)
guide_tool = along_x(
    cylinder(bore_radius, 20.65, guide_start + .01) +
    cylinder(bore_radius, guide_start, relief_x + .01, relief_radius) +
    cylinder(relief_radius, relief_x, relief_end + .02)
)
shoulder = cap_mouth - .27
outlet_blank = xz_prism([(20.7,floor_z),(shoulder,floor_z),(shoulder,7.20),
                         (28.04,7.20),(27.45,neck_roof),(20.7,neck_roof)], -8, 8)
outlet_blank += along_x(cylinder(root_radius,shoulder-.70,cap_mouth+.10))
outlet = (outlet_blank + male + outlet_neck) - (socket_tool + guide_tool)
fitting_envelope = from_drybox(drybox['fitting_envelope'](spec), socket_origin)
fitting_tip = seat_x - spec['fitting_envelope']['reference_thread_length_mm']
# Use the purchased drawing's external envelope and a tapered root in section.
# The helix in the blue socket is the real CAD. Core clearance alone tests
# the passage and the seated envelope, so thread fit still needs a print.
half_angle = np.deg2rad(socket['included_angle_deg'] / 2)
root_depth = socket['pitch_mm'] / (3 * np.tan(half_angle))
root_at_seat = spec['fitting_envelope']['purchased_thread_envelope_diameter_mm'] / 2 - root_depth
root_at_tip = root_at_seat - (seat_x - fitting_tip) / (2 * socket['diameter_taper_ratio'])
shank = along_x(cylinder(root_at_tip, fitting_tip, seat_x + .025, root_at_seat) -
                cylinder(spec['tube']['fitting_envelope_passage_mm'] / 2,
                         fitting_tip - .05, seat_x + .06))
fitting = (fitting_envelope ^ box((seat_x, -8, -8), (seat_x + 13, 8, 8))) + shank

base = parts['thread-base']
base_foot = ring([(0, floor_z), (22.55, floor_z), (22.95, floor_z + .4),
                  (22.95, -12.99), (0, -12.99)])
mount = base + base_foot + bridge + outlet
short_collar = parts['thread-collar'] ^ box((-30, -30, collar_bottom), (30, 30, 10))
inside_tip = wall_x + spec['tube']['inside_tip_z_mm']
liner_bore = cylinder(1.25, inside_tip - .02, -27.97)
liner_bore += cylinder(bench['PTFE_LEAD_RADIUS'] + .0125, inside_tip - .02,
                       inside_tip + bench['PTFE_LEAD_DEPTH'], 1.25)
liner_extension = along_x(cylinder(2, inside_tip, -27.99) - liner_bore)
liner = parts['left-tube'] + liner_extension
outlet_tip = fitting.bounding_box()[3] + 11
outlet_tube = parts['right-tube'] + along_x(cylinder(2, 27.99, outlet_tip) -
                                           cylinder(1.25, 27.97, outlet_tip + .03))
native_nut = drybox['make_nut'](spec)
nut = from_drybox(native_nut)
seal = from_drybox(drybox['elliptical_ring'](
    wall_ring['compressed_mean_radius_mm'], wall_ring['compressed_axial_height_mm'],
    wall_ring['compressed_radial_width_mm'], wall_ring['gland_depth_mm'] / 2))

# The existing axle drives a rigid PLA hub. Four rounded lobes drive the
# TPU tire, which is axially captured by shallow tapered lips.
bearing_top = parts['bearing'].bounding_box()[5]
wheel_radius = bench['AXLE_Z'] - bearing_top - wheel_gap
shoulder_radius = bench['WRAPPED_R'] - 1.28
# The running band leaves the tapered shoulders clear of the guide rails
# at both ends of the axle's measured axial travel.
rim_edge = 1.45
key_radial_clearance = .05
along_y = bench['along_y']
wheel_blank = along_y(ring([(0, -3.15), (shoulder_radius, -3.15),
                           (wheel_radius, -rim_edge), (wheel_radius, rim_edge),
                           (shoulder_radius, 3.15), (0, 3.15)]))
bore = bench['keyed_wheel_opening'](radius=5.45 + key_radial_clearance,
                                   flats=9.40 + 2 * key_radial_clearance,
                                   entry_length=.48)
lobes = (m.CrossSection.circle(8.70, 120) +
         m.CrossSection.square((20.40, 4.20), center=True) +
         m.CrossSection.square((4.20, 20.40), center=True)).offset(-.65).offset(.65)
hub = along_y(lobes.extrude(5.36).translate([0, 0, -2.68]) +
              lobes.offset(-.34).extrude(6.30).translate([0, 0, -3.15])) - bore
cavity = lobes.offset(.10)
opening = cavity.extrude(.48, scale_top=(.97, .97)).translate([0, 0, 2.72])
tire = wheel_blank - along_y(cavity.extrude(5.44).translate([0, 0, -2.72]) +
                            opening + opening.mirror([0, 0, 1]))
wheel = hub + tire

# Limit vertical and lateral journal travel so the larger tread clears the
# original PTFE tips even when the axle rests at the bottom of the bores.
old_head = parts['solid-head']
head = old_head
for shaft_radius, start, stop in ((4.20, -13.70, -3.65), (5.43, 3.44, 11.45)):
    # Overlap the frame around the old bore to avoid coincident cylinder seams.
    old_bore = along_y(cylinder(shaft_radius + .29, start, stop)).translate([0, 0, -.07])
    new_bore = along_y(cylinder(shaft_radius + journal_clearance, start - .01, stop + .01))
    head += old_bore - new_bore
# The bottom corner of the rotating nail head sweeps over the puzzle flange.
# Run its existing relief another 0.10 mm into the flange.
head -= bench['axle'](7.36, 11.42, 11.54)
head = head.simplify(.003)

parts['wheel-hub'] = hub
parts['thread-tread'] = tire
parts['solid-head'] = head
parts.pop('wheel-tape')
drive_names = ('thread-rotor', 'grip-pin', 'grip-shell', 'front-nut', 'headed-axle', 'wheel-hub', 'thread-tread')
drive = m.Manifold.batch_boolean([parts[name] for name in drive_names], m.OpType.Add)
added_mount = mount - base


def overlap(a, b):
    return abs((a ^ b).volume())


def rotate_drive(angle):
    z = bench['AXLE_Z']
    return drive.translate([0, 0, -z]).rotate([0, angle, 0]).translate([0, 0, z])


def thread_motion(part):
    return max(overlap(part.rotate([0, 0, 360 * rise / bench['PITCH']])
                       .translate([0, 0, rise]), mount) for rise in np.linspace(0, 6, 61))


first_layer = mount.slice(floor_z + .02)
neck_footprint = (neck + flange).slice(floor_z + .02)
socket_ring = along_x(cylinder(6.8, seat_x - .05, seat_x) -
                      cylinder(5.3, seat_x - .06, seat_x + .02))
outlet_insertion = along_x(cylinder(spec['tube']['od_mm'] / 2, liner_tip, outlet_tip))
tubes = liner + outlet_tube
wheel_obstacles = mount + tubes + head + short_collar + parts['bearing']
axial_samples = (-.205, -.13, 0, .13, .139)
# Stay 1 micron inside the cylindrical fit when testing polyhedral contact.
free_radius = journal_clearance - .001
radial_travel = [(free_radius * np.cos(a), y, free_radius * np.sin(a))
                 for a in np.radians(np.arange(0, 360, 5)) for y in axial_samples]
wheel_travel_radius = free_radius + key_radial_clearance
wheel_travel = [(wheel_travel_radius * np.cos(a), y, wheel_travel_radius * np.sin(a))
                for a in np.radians(np.arange(0, 360, 5)) for y in axial_samples]
old_drop = wheel.translate([0, 0, -.32])
installed_nut_pitch = thread_spec['pitch_mm']
gland_start, gland_end = [outlet_origin + z for z in radial_ring['gland_z_mm']]
cap_bore = spec['cap']['bore_diameter_mm'] / 2
gland_envelope = cylinder(cap_bore, gland_start, gland_end) - cylinder(root, gland_start-.01, gland_end+.01)
gland_void = along_x(gland_envelope) - outlet_neck
parked_tail = along_x(cylinder(.875, 30, collet + tail_length))

proof = {
    'body_cylinder_to_panel_mm': round(abs(wall_x) - 22.95, 2),
    'minimum_wall_to_crank_mm': min(rotate_drive(i).bounding_box()[0] - wall_x for i in range(360)),
    'collar_skirt_removed_mm': round(collar_bottom - parts['thread-collar'].bounding_box()[2], 2),
    'collar_to_neck_mm': round(collar_bottom - neck_roof, 2),
    'thinnest_neck_roof_mm': round(neck_roof - 2.18, 2),
    'mount_pieces': len(mount.decompose()),
    'liner_pieces': len(liner.decompose()),
    'outlet_tube_pieces': len(outlet_tube.decompose()),
    'first_layer_islands': len(first_layer.decompose()),
    'neck_first_layer_coverage': (first_layer ^ neck_footprint).area() / neck_footprint.area(),
    'fitting_shoulder_land_coverage': overlap(mount, socket_ring) / socket_ring.volume(),
    'wheel_gap_mm': round(wheel.bounding_box()[2] - bearing_top, 5),
    'wheel_outer_diameter_mm': round(wheel_radius * 2, 5),
    'wheel_nominal_interference_with_1_75_mm_filament_mm': round(1.75 - wheel_gap, 5),
    'journal_diametral_clearance_mm': journal_clearance * 2,
    'wheel_key_radial_clearance_mm': key_radial_clearance,
    'old_head_rub_at_0_32_mm_drop_mm3': overlap(old_drop, tubes),
    'hub_tire_overlap_mm3': overlap(hub, tire),
    'tire_retention_contact_mm3': min(overlap(hub, tire.translate([0, shift, 0]))
                                     for shift in (-.42, .42)),
    'tire_drive_contact_mm3': min(overlap(hub, tire.translate([0, 0, -bench['AXLE_Z']])
                                        .rotate([0, angle, 0]).translate([0, 0, bench['AXLE_Z']]))
                                 for angle in (-5, 5)),
    'wheel_body_count': len(wheel.decompose()),
    'head_body_count': len(head.decompose()),
    'wheel_sampled_journal_travel_overlap_mm3': max(
        overlap(wheel.translate(shift), wheel_obstacles) for shift in wheel_travel),
    'shaft_rotation_through_travel_overlap_mm3': max(
        overlap(parts['headed-axle'].translate([0, 0, -bench['AXLE_Z']])
                .rotate([0, angle, 0]).translate([x, y, z + bench['AXLE_Z']]), head)
        for angle in range(0, 360, 15) for x, y, z in radial_travel),
    'wheel_drop_into_head_overlap_mm3': max(
        overlap(wheel.translate([0, 0, lift]), head) for lift in np.linspace(0, 26, 131)),
    'head_and_wheel_seating_overlap_mm3': max(
        overlap((head + wheel).translate([0, 0, lift]), mount + tubes)
        for lift in np.linspace(0, 10, 101)),
    'shaft_insertion_overlap_mm3': max(
        overlap(parts['headed-axle'].translate([0, shift, 0]), head + wheel + short_collar)
        for shift in np.linspace(0, 57, 286)),
    'nut_thread_motion_overlap_mm3': max(
        overlap(nut.rotate([-360 * shift / installed_nut_pitch, 0, 0]).translate([-shift, 0, 0]), mount + insert)
        for shift in np.linspace(0, 11, 111)),
    'insert_push_overlap_mm3': max(overlap(insert.rotate([-insert_turn,0,0]).translate([shift,0,0]), mount)
                                   for shift in np.linspace(-16, insert_push, 90)),
    'insert_turn_overlap_mm3': max(overlap(insert.rotate([angle,0,0]).translate([insert_push,0,0]), mount)
                                   for angle in np.linspace(-insert_turn, 0, 61)),
    'insert_seat_overlap_mm3': max(overlap(insert.translate([shift,0,0]), mount)
                                   for shift in np.linspace(0, insert_push, 24)),
    'insert_pull_stop_mm3': overlap(insert.translate([-.16,0,0]), mount),
    'insert_liner_overlap_mm3': overlap(insert, liner),
    'outlet_cap_thread_overlap_mm3': max(
        overlap(cap.rotate([360 * shift / cap_pitch,0,0]).translate([shift,0,0]), mount + fitting)
        for shift in np.linspace(0, 7, 100)),
    'outlet_cap_stop_mm3': overlap(cap.translate([-.1,0,0]), mount),
    'outlet_ring_seated_overlap_mm3': overlap(cap,cap_seated),
    'outlet_ring_nominal_squeeze': 1-(cap_bore-root)/free_cs,
    'outlet_ring_nominal_fill': radial_ring['nominal_free_volume_mm3']/gland_void.volume(),
    'outlet_ring_installed_id_stretch': stretch-1,
    'outlet_ring_full_seat_margin_mm': gland_start-(outlet_origin+spec['cap']['lead_in_z_mm'][1]),
    'outlet_ring_pullout_contact_mm3': overlap(outlet_neck,cap_ring.translate([1.50,0,0])),
    'outlet_cap_depth_past_collet_mm': cap_end - fitting.bounding_box()[3],
    'outlet_cap_stop_sweep_overlap_mm3': max(
        overlap(cap.rotate([360 * shift / cap_pitch,0,0]).translate([shift,0,0]),
                filament_stop + parked_tail) for shift in np.linspace(0, 42, 211)),
    'outlet_cap_lid_overlap_mm3': overlap(cap,parts['storage-lid']),
    'outlet_cap_crank_overlap_mm3': max(overlap(rotate_drive(i), cap) for i in range(0,360,10)),
    'added_mount_crank_overlap_mm3': max(overlap(rotate_drive(i), added_mount) for i in range(0, 360, 5)),
    'fitting_crank_overlap_mm3': max(overlap(rotate_drive(i), fitting) for i in range(0, 360, 5)),
    'liner_mount_overlap_mm3': overlap(liner, mount),
    'outlet_tube_mount_overlap_mm3': overlap(outlet_tube, mount),
    'outlet_tube_fitting_overlap_mm3': overlap(outlet_tube, fitting),
    'straight_outlet_insertion_overlap_mm3': overlap(outlet_insertion, mount + fitting),
    'fitting_mount_overlap_mm3': overlap(mount, fitting),
    'changed_roller_area_mm3': overlap(added_mount, box((-20, -25, -13), (20, 25, 8))),
    'stem_wall_overlap_mm3': overlap(mount + insert, panel),
    'wall_locknut_overlap_mm3': overlap(mount, nut),
    'wall_seal_overlap_mm3': overlap(mount, seal),
    'collar_thread_cycle_overlap_mm3': thread_motion(short_collar),
    'storage_lid_thread_cycle_overlap_mm3': thread_motion(parts['storage-lid']),
}
assert proof['mount_pieces'] == proof['liner_pieces'] == proof['outlet_tube_pieces'] == 1, proof
assert proof['first_layer_islands'] == 1 and proof['neck_first_layer_coverage'] > .999, proof
assert proof['fitting_shoulder_land_coverage'] > .999, proof
assert proof['insert_pull_stop_mm3'] > .5 and proof['outlet_cap_stop_mm3'] > .5, proof
assert proof['outlet_ring_full_seat_margin_mm'] > .6 and proof['outlet_ring_pullout_contact_mm3'] > .5, proof
assert .60 < proof['outlet_ring_nominal_fill'] < .85, proof
assert .20 < proof['outlet_ring_nominal_squeeze'] < .30, proof
assert proof['wheel_gap_mm'] == wheel_gap, proof
assert proof['wheel_body_count'] == 2 and proof['head_body_count'] == 1, proof
assert proof['tire_retention_contact_mm3'] > .05 and proof['tire_drive_contact_mm3'] > .5, proof
assert proof['old_head_rub_at_0_32_mm_drop_mm3'] > .005, proof
assert proof['minimum_wall_to_crank_mm'] >= 3.9, proof
assert all(value < .002 for key, value in proof.items() if key.endswith('_overlap_mm3')), proof
assert proof['wheel_sampled_journal_travel_overlap_mm3'] < .0005, proof
print(json.dumps(proof, indent=2))
(output / 'wall-mount-proof.json').write_text(json.dumps(proof, indent=2) + '\n')

print_shapes = {
    'PLA drive wheel hub.stl': hub.rotate([90, 0, 0]),
    'TPU 95A drive tire.stl': tire.rotate([90, 0, 0]),
    'PLA feeder head.stl': head,
    'PLA outlet storage cap.stl': cap.rotate([0,90,0]),
}
for filename, shape in print_shapes.items():
    shape = shape.translate([0, 0, -shape.bounding_box()[2]])
    assert len(shape.slice(.12).decompose()) == 1, filename
    bench['write_part'](output / filename, shape)
nut_print, _ = drybox['print_pose'](native_nut, 'nut', spec)
nut_file = output / 'PLA drybox locknut.stl'
if not nut_print.exportStl(str(nut_file), tolerance=.035, angularTolerance=.10, relative=False):
    raise RuntimeError('Failed to export the upright drybox locknut')
with ZipFile(output / 'dock-square-next-round-parts.zip', 'w', compression=ZIP_DEFLATED) as bundle:
    for filename in (*print_shapes, nut_file.name):
        bundle.write(output / filename, filename)

parts.update({
    'thread-base': mount, 'thread-collar': short_collar, 'left-tube': liner,
    'right-tube': outlet_tube, 'outlet-fitting': fitting,
    'wall-panel': panel, 'wall-nut': nut, 'wall-seal': seal,
    'wall-insert': insert, 'outlet-cap': cap, 'outlet-gasket': cap_ring,
    'outlet-gasket-seated': cap_seated,
    'filament-stop': filament_stop,
    'stored-filament': parts['filament'] + along_x(cylinder(.875, inside_tip - 2, -35.95)) + parked_tail,
    'filament': (parts['filament'] + along_x(cylinder(.875, inside_tip - 2, -35.95) +
                                            cylinder(.875, 35.95, outlet_tip + 1))) - wheel,
})
COLORS.update({
    'thread-base': '3c6b9d', 'thread-collar': 'c47b38', 'solid-head': '7b62a4',
    'thread-rotor': 'c89a31', 'grip-shell': '718942', 'grip-pin': 'a9ad55',
    'headed-axle': '327c94', 'front-nut': 'a44e63', 'wheel-hub': 'bd6739', 'thread-tread': '267e62',
    'storage-lid': 'c16b2f', 'face-gasket': '9e3c69',
    'gasket-seated': '9e3c69', 'driver-plug': '9d4e92', 'left-tube': 'aad9cb',
    'right-tube': 'aad9cb', 'filament': 'eb7d32', 'outlet-fitting': '727984',
    'wall-panel': 'b8b1a4', 'wall-nut': '73523d', 'wall-seal': 'bf3863',
    'wall-insert': '559778', 'outlet-cap': 'cf7050', 'outlet-gasket': '9e3c69',
    'outlet-gasket-seated': '9e3c69', 'filament-stop': 'c59c4b', 'stored-filament': 'eb7d32',
})
export_glb(output / 'dock-square-wall-mount.glb',
           {name: native_mesh(shape) for name, shape in parts.items()})
