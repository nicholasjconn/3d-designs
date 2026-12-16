# 3D designs

Original parametric designs, printable models and practical build notes.

Each project has its own folder, CAD source and parameters. Keep intermediate
models, slices and local print evidence in ignored `build/` directories. Reef Run
includes editable H2D plates and a matching set of STLs.
Use a committed source revision and retain the exact project sent to the printer
when making a physical prototype.

## Projects

- [Reef Run](reef-run/README.md) is a hand-cranked shark chase with three
  swimming fish, a print-in-place grip, an interactive viewer and an illustrated
  assembly guide. Five H2D plates include a one-piece jaw and a loose, rounded mouth lifter.
- [Filament drybox](filament-drybox/README.md): a passive spool holder with a
  bearing-supported spindle, removable through-wall crank, filament outlet and
  two removable desiccant boxes.
- [Lift-off crank feeder](lift-off-feeder/README.md), the canonical manual
  filament feeder for the drybox. It has a removable crank head, a keyed drive
  wheel, and a separate screw lid for storage.

## Tools

Reef Run has [separate build instructions](reef-run/README.md#rebuild-and-check-the-design).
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
