# Lift-off crank feeder

This is the canonical manual feeder for the filament drybox. It uses a drybox-mounted housing with a separate upright-printed wall insert. The square-drive crank and the head lift out so the screw lid can compress the captured TPU gasket against the base. The PLA drive hub keys onto the axle and drives a separate 95A TPU tire. The 693 bearing has a 0.90 mm nominal gap to the tire with the axle centered. The neck carries the crank load and encloses the inlet PTFE liner. The original drybox cap covers the right-side HANGLIFE PC4-M10 fitting for storage.

## Build

Run from the repository root with Python 3.12 and the dependencies in `requirements.txt`.

```sh
.venv/bin/python lift-off-feeder/build.py --output build/lift-off-feeder/geometry
```

Use a new `--output` directory for each build, including retries. The build creates twelve oriented STLs in `print/` and writes nominal CAD checks, including sampled wheel travel. Serve `assembly/index.html` on loopback to open the wall-mount review. The viewer loads Three.js over the internet. The bearing hardware GLB holds just the three modeled hardware envelopes from the preceding square-drive bench version, so the build uses the same bearing, screw and nut references.

| Plate | Parts |
| --- | --- |
| PLA Basic | Drybox-mount base, keyed wall insert, shortened docking collar, head, drybox locknut, storage lid, outlet storage cap, drive hub and captive crank grip |
| 95A TPU | Drive tire, bearing-port plug and lid gasket |

Reuse the crank arm, headed axle and front retaining nut from the square-drive trial, or print `bench/Square-drive crank.stl`, `bench/Headed axle.stl` and `bench/Front retaining nut.stl` from this build. Reuse the 693 bearing, M3 screw and nut, PC4-M10, and 22 × 2 mm drybox face O-ring. Cut the two PTFE sections square from 4 mm OD × 2.5 mm ID stock. Flare the inside edge of the tube openings that receive the filament: the spool-facing end inside the drybox and the wheel-facing end of the outlet tube. Aim for a 3.3 mm mouth about 0.65 mm deep, keeping the outside diameter and the flat shoulder. On the inlet tube at the wheel, leave a square, deburred exit. The outlet guide ramp tapers to about 2.70 mm at the 3.30 mm flared opening. Seat both tubes fully so the guide meets the tube. Reuse the [drybox filament stop](../filament-drybox/OUTLET-PRINTING.md#barrel-stop-fit-print) or print a copy from its build.

The keyed hub has a deeper entry chamfer at both faces. Its working clearance is 0.05 mm per side. Line up the drive hub's four rounded lobes with the TPU tire and press the hub through the tapered lip until it seats. Print the finger grip and its pin captive in PLA. Use the screwdriver slot to seat the pin against the existing crank arm and check that the grip spins freely. The last half-turn of the pin has a closer thread fit. Verify the tire stays keyed under feed load and the grip pin stays seated after repeated cranking.

Follow the curved arrow on the handle side of the head to crank counterclockwise. The straight arrow on top shows the outgoing filament direction. The raised bar on the storage lid gives you a grip from above. Enable tree supports when slicing the lid in its exported orientation. The bar sits on the bed and the outside of the lid needs support below it. Its TPU gasket has a 2.02 mm free height and stands 0.60 mm proud of the groove. The first print should be checked for comfortable lid seating, airtightness, and smooth feed at the tighter gap.

## Prototype record

The revised PLA base and keyed hub were printed together and the owner reported that the feeder works. That print included the raised outlet guide ramp, reinforced inlet and 1.10 mm nominal bearing gap. Storage airtightness has not been measured.

The earlier two-plate project is `Lift-off feeder - Full redesign prototype.3mf`. The archived local print receipt has SHA-256 `8af02aff97dd42f7ec2eccfb5282f30bbce440415f0ec8404a09d2a4d6a4526d`. The source build produces the CAD and print meshes. The receipt preserves the actual Bambu Studio project and its settings.

## Wall insert and outlet cap

- Before feeding the PTFE liner through, push the insert into the wall flange, turn it 90° and pull it back into the seats. The retaining ears sit inside the drybox face O-ring. Tighten from inside the drybox with the existing locknut pattern.
- Stretch the 18 × 2 mm NBR O-ring over the chamfered outlet end and into the exposed groove. The original drybox cap compresses the ring radially before the cap reaches its stop. The cap uses the original 2 mm pitch and has added radial thread clearance in the feeder boss. For storage, remove the outlet PTFE tube and slide the 16 mm winged stop onto the filament until it rests on the collet. Leave up to 20 mm of filament measured from the collet, bend the tip sideways just beyond the stop, and tug gently to check that the bend holds. Screw the cap on after checking that it clears the tip. The cap has 3 mm of headroom beyond a straight 20 mm tail. With Tree Slim supports, check the underside of the radial groove for residues after removing the supports. Check the printed threads and seal with the actual cap and ring.
