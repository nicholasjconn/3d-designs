# Gravity-release crank feeder

First-fit prototype for the filament drybox. The keyed inlet fits the existing
drybox opening and inside locknut. It uses the existing removable crank and
one HANGLIFE PC4-M10 pass-through fitting at the outlet. The squeeze arm lifts
the lower TPU tread against a 693ZZ bearing. The arm drops clear when released.
A screw cap closes the crank opening against the captured TPU gasket.

The [compact 693 feeder](../manual-feeder/README.md) is the earlier version.
This build takes its drybox mounting and crank interfaces from the
[filament drybox CAD](../filament-drybox/cad) and has its own feeder geometry.

## Build and review

Run the build from the repository root with Python 3.12.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-core.txt
.venv/bin/python crank-feeder/build.py --output build/crank-feeder/geometry
.venv/bin/python -m http.server --bind 127.0.0.1 --directory build/crank-feeder/geometry 8865
```

Open `http://127.0.0.1:8865/` for the exploded and assembled views. The build
exports the oriented STL files, interference checks, and the cap test kit.

## Parts and first fit

| Print material | Parts |
| --- | --- |
| PLA Basic | Housing, screw cap, keyed wall insert, squeeze arm, drive roller, pivot sleeve, bearing collar |
| TPU 95A | Captured cap gasket, inlet bushing, drive tread, drive keeper |

Reuse the drybox crank and inside locknut, the 22 × 2 mm wall O-ring, the
4 mm PTFE tube, one 693ZZ bearing (3 × 8 × 4 mm), two BelMetric SF3X16SS
M3 × 16 countersunk screws, and one HANGLIFE PC4-M10 fitting. The fitting's
packaging specifies a tapered PT 1/8 thread. Both printed guide tips locate the
PTFE ends. The TPU keeper snaps into the roller's rear groove after the roller
slides through the arm. The printed sleeves leave the arm and bearing free
when their screws are snug.

The PLA trial uses one H2D 0.4 mm plate with Textured PEI, PLA Basic, 0.20 mm
Standard, and Tree Slim automatic supports enabled at plate level. For the
automatic plate build, use Bambu Studio 02.09.02.62 and the shared
Castle Harker profile resolver. Set `HARKER_ROOT` to that checkout before
running the plate builder.

```sh
.venv/bin/python crank-feeder/prepare_pla.py \
  --geometry build/crank-feeder/geometry \
  --engineering-root "$HARKER_ROOT" \
  --output build/crank-feeder/pla
```

The editable project opens in Bambu Studio for slicing and support review.
Inspect the paddle and the horizontal sockets in Preview. Bench-check screw
fit, free rotation, gravity release, and tube entry. Follow the
[cap and gasket fit instructions](fit-test.txt) for retention and a dry leak
check. The printed parts are awaiting the first fit trial.

The editable plate used to start the 2026-11-25 PLA trial was
`Crank Feeder - PLA - Reduced Support.3mf`, SHA-256
`98500ddb0fd51381d7d9fb55910a8eb08bb3ef882e68330d54f4fd3940a3013a`.
