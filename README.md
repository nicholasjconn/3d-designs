# 3D designs

Original, printable mechanisms by Nick Conn. Each project includes its design files and build notes.

## [Reef Run](reef-run/)

[![Reef Run, a hand-cranked shark chasing three fish around a coral island](reef-run/viewer/cover.jpg)](reef-run/)

Two turns of the crank send the shark on a full lap. Its tail beats, its mouth
opens and three little fish weave around the reef. All 34 parts print in PLA,
including the gears, screws and spinning grip.

[Explore the mechanism](reef-run/) · [Print files](reef-run/print/) · [Assembly guide (PDF)](reef-run/Assembly.pdf)

## Filament storage

- [Filament drybox](filament-drybox/) — A bearing-supported spindle, removable crank and two desiccant boxes.
- [Lift-off crank feeder](lift-off-feeder/) — A removable crank head and drive wheel with a screw lid for storage.

## Tools

Reef Run has [separate build instructions](reef-run/cad/).
The feeder and drybox projects use Python 3.12 and CadQuery 2.8.0. Install their
dependencies in a local virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Bambu Studio is used for print preparation. A slicer project records the actual
printer, nozzle, filament, orientation, process and support selections. A CAD
clearance check does not establish printed fit or mechanical performance.

## Licensing

Copyright © 2026 nicholasjconn. Unless a file states otherwise, original designs,
CAD source, previews and documentation are licensed under
[Creative Commons Attribution-NonCommercial 4.0 International](LICENSE)
(`CC-BY-NC-4.0`).

You may use, share and modify this material for noncommercial purposes with
attribution and an indication of changes, subject to the license terms.
Commercial use requires separate permission; contact
[nicholasjconn on GitHub](https://github.com/nicholasjconn) to discuss it.
The public license does not include a commercial license or a revenue-sharing
agreement.

Third-party material retains its own license and attribution. This license
grants only the rights the author holds; it does not grant patent or trademark
rights. See the [full license](LICENSE) for the governing terms.
