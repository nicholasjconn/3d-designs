# Lift-off crank feeder

This is the full drybox-mounted prototype with the integral wall stem. The square-drive crank and the head lift out so the screw lid can compress the captured TPU gasket against the base. The 95A TPU wheel has a 1.25 mm centered nominal gap to the 693 bearing. The neck carries the crank load and encloses the inlet PTFE liner. The right-side HANGLIFE PC4-M10 socket and both 4 mm PTFE stops are included.

## Build

Run from the repository root with Python 3.12 and the dependencies in `requirements-core.txt`.

```sh
.venv/bin/python lift-off-feeder/build.py --output build/lift-off-feeder/geometry
```

The build creates eight oriented STLs in `print/`, nominal CAD checks, and an interactive review in `assembly/index.html`. Serve the assembly directory on loopback to open the review. The bearing hardware GLB holds just the three modeled hardware envelopes from the preceding square-drive bench version, so the build uses the same bearing, screw and nut references.

| Plate | Parts |
| --- | --- |
| PLA Basic | Drybox-mount base, shortened docking collar, head, drybox locknut and storage lid |
| 95A TPU | Drive wheel, bearing-port plug and lid gasket |

Carry over the printed crank handle, rotating grip, headed axle, and front retaining nut from the square-drive trial. Reuse the 693 bearing, M3 screw and nut, PC4-M10, and 22 × 2 mm drybox face O-ring. Cut the two longer PTFE sections from 4 mm stock and seat them at the guide stops.

## Prototype record

The saved two-plate project is `Lift-off feeder - Full redesign prototype.3mf`. The local print receipt is retained in `build/lift-off-feeder/print-receipts/` with SHA-256 `8af02aff97dd42f7ec2eccfb5282f30bbce440415f0ec8404a09d2a4d6a4526d`. The source build produces the CAD and print meshes. The receipt preserves the actual Bambu Studio project and its settings.

## Next iteration

- Address the unsupported lower side of the integral Ø18.4 × 1.5 male wall stem. Compare an underside flat without thread to the earlier [upright keyed wall insert](../crank-feeder/build.py). Retain the drybox opening, locknut and 22 × 2 mm face seal.
- The large screw lid seals the top opening. The PC4-M10 outlet still needs its own closure. The previous [drybox outlet](../filament-drybox/cad/outlet.py) seals around the fitting with a radial O-ring and a blind cap. The [compact feeder cap](../manual-feeder/README.md) is another reference for a cap that attaches directly to the housing.
