# Reef Run CAD

[Project overview](../) · [Print guide](../print/) · [Mechanical assessment](Load-check.md)

## Rebuild and check the design

From the `reef-run/` directory, using Python 3.10.11 or a compatible interpreter in a
separate environment, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python cad/build.py build
.venv/bin/python cad/check.py
.venv/bin/python cad/support.py
.venv/bin/python cad/gravity.py
```

Edit the geometry in [build.py](build.py), [crank.py](crank.py) and [fastener.py](fastener.py).
[motion.py](motion.py) defines the cam and linkage positions.
The exporter writes `build/parts.zip` and `build/scene.js`. After checking a
revision, update `print/parts.zip` and `viewer/scene.js` together. Recreate
and verify the Bambu plates separately. The exporter leaves the 3MF projects, the film
and PDF unchanged.

Both HTML pages use the same geometry. Assembly cameras, arrows and text live
in [steps.js](../viewer/steps.js).
The [plate viewer](../viewer/plates.js) reuses
the same geometry with placements from the H2D projects and material estimates
from their Studio slices. Refresh those values when changing the layout or slice.

To refresh the PDF, serve this directory with
`python3 -m http.server 8000 --bind 127.0.0.1`, open
`http://127.0.0.1:8000/assembly.html?print` in Chromium and wait for the title
**Ready to print**. Save all 21 pages as landscape US Letter at 100%, with
background graphics, zero margins and browser headers and footers disabled.

The checks cover nominal motion, clearances, thread travel, guard removal and disconnected layer starts.
The gravity simulation uses the four-wall sliced head mass of 6.73 g. It
predicts a smooth return at 0.50 N·mm of hinge resistance through 120 crank
rpm. At 0.80 N·mm the head-only model lags by 0.94 mm at 120 rpm. These are sensitivity tests
on a level base with no rebound. Real friction and wear need physical testing.
Update the mass properties if changing the head or slicing settings.


## Film

Only the MP4 uses Git LFS. If a clone contains a pointer, install Git LFS and run
`git lfs pull --include="reef-run/Reef-Run.mp4"` from the repository root.
The offline viewer and assembly guide run without the film.
