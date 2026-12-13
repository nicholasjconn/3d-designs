# Reef Run

[Try the guard fastener](print/Guard-fit.3mf) · [Watch removal](index.html#guard) · [Read the load assessment](Load-check.md)

[Build guide](Assembly.pdf) · [3D viewer](index.html) · [Step through the build](assembly.html) · [24-second film](Reef-Run.mp4) · [Bambu H2D project](print/Reef-Run-H2D.3mf) · [STLs and fit tests](print/parts.zip)

[![A shark chasing three orange fish around a coral island](viewer/cover.jpg)](Reef-Run.mp4)

Two clockwise turns send the shark around the reef once. Its body and tail
swing in sequence six times, its mouth opens three times, and each fish slides
8.6 mm across the water. The outer track lifts the upper head. Gravity closes
it. The grip spins on a captive printed axle.

**Removable guard.** Six printed starfish thumbscrews hold the guard on a stepped
rim. The guard screws turn by hand. No glue or metal inserts are needed. The integrated crank and
small gear print together with a captive grip. Its turquoise axle
widens into a collar before the orange handle begins. The [crab and bubbles](index.html#dial)
are flush inlays on the rotating crank disk. Use the base, rotating
Water wheel, crank, guard and screws from this set together. The film shows the original drive
and guard.

**Prototype · 298 × 210 × 63 mm · 34 printed parts · no hardware.**
The shark has ivory eye rings. The design has passed digital motion checks and all four plates have been
sliced. The first physical print, assembled fit and retention are still untested.

## Matching parts

This is the reinforced version. For an upgrade from the preceding version
with stops on **both** pivots, keep the Lagoon base, Water wheel, Crank,
Body, upper Shark, Lifter, Reef and six starfish screws. Replace the
following parts to get all the reinforcements.

- Plate 1 · Jaw, Hinge, Shoulder, Tail, Elbow, Follower and all three Guides.
- Plate 2 · Both Mount screws, all three Runners and all three Wakes.
- Plate 3 · Guard and all three Minnows.

Always pair the shorter rear Follower with the new Tail. The earlier
follower is too long for this pocket. Use complete matching fish sets,
including the Guide, Runner, Wake and Minnow. For earlier revisions use
the full new set. The optional driver in `Test/Slot-key.stl` prints flat
on its broad face. Use the updated 2.6 mm wide, 1 mm thick blade or a
matching small flat screwdriver. Use light fingertip pressure. Back off
at the first sign of binding. A seating shoulder limits travel but cannot
prevent damage from excess torque.

## First print · about 31 minutes and 14 g of PLA

Open [Guard-fit.3mf](print/Guard-fit.3mf) as a project and slice at 100%.
This separate one-spool trial prints one screw and matching sections of the
base and guard. For a material-specific check, assign navy to the socket
and white to both the seat and screw. The estimate is for one spool.
The trial uses the complete knob shape in one color. The full project adds
the flush orange starfish on the ivory face.

1. Turn the thin seat over so the step underneath nests on the socket.
   Match the outside curves and check that the faces sit flat.
2. Set the screw in the opening. Turn it backward slowly until the lead
   drops into the thread. Turn clockwise with fingertips until the head
   touches the seat. Expect roughly three engaged turns.
3. Check for rocking or thread skipping. Unscrew and refit a few times.
   Stop at binding, cracking, white stress marks or stripping. Check for
   strands or a flared first layer before changing clearances. The full
   rim, repeated loads and the different colors still need their own tests.

## Start here

1. Extract the complete package. Open `index.html` locally in a recent browser
   with WebGL 2. Pause and scrub through the lap, or select **Cams** to see
   what the pins do underneath. Scroll down to inspect all four print plates
   in print order. Each plate shows estimated time, total weight and filament
   use by color and feed. Keep the `viewer` folder beside both HTML files.
2. Open the 3MF in Bambu Studio **as a project**. Check the nozzle and slot
   assignments below, then slice and review each plate. The file contains
   editable plates without machine G-code.
3. Follow the [illustrated booklet](Assembly.pdf) or open `assembly.html` and
   use the arrow keys or step picker. Each tray shows the new parts. Follow the
   red arrows and compare the fitted view before moving on.

Choose **Rotate** or **Pan** to change what dragging does in any view.
Shift-drag, right-drag or move two fingers together to pan in Rotate mode.
Scroll or pinch to zoom. **Expand** opens a larger view of an individual
plate. Turn it over to see the bottom of the print. **Reset** recenters it.

**Adult assembly and supervised demonstration only.** The screws come out completely.
Check the shoulder and tail screws before use. Small parts can come loose. Keep away from children who mouth parts. Keep fingers clear of
the jaws, slots and crank gap. Turn the crank only with the guard fully seated.
Stop if any part binds, cracks, lifts or comes loose. This prototype has no
toy safety certification.

## Print on the H2D

Open the four-plate project at 100% scale. Use the textured PEI plate,
two standard 0.4 mm hotends and 0.20 mm Standard with four wall loops.
Keep one model color on the left spool. Feed the remaining colors and
Bambu Support for PLA/PETG (GFS05) through the right AMS. Check the
mapping after each spool change. The fourth plate uses only model PLA.

Check plate 1 before printing. All six threaded openings should be empty.
If pins appear inside the openings, reopen the updated project and slice
again. Keep the pins outside the base outline if rearranging the plate.

| Plate and parts | Left | Right AMS | Time | Total |
| --- | --- | --- | ---: | ---: |
| 1 · Lagoon, shark and guides | Dark blue | White, support | 6 h 30 min | 268.0 g |
| 2 · Water, crank, mounts, runners and wakes | Turquoise | White, orange, support | 4 h 37 min | 160.0 g |
| 3 · Guard, screws, fish and lifter | White | Dark blue, turquoise, orange, support | 4 h 16 min | 103.1 g |
| 4 · Reef | Orange | White, turquoise | 1 h 25 min | 30.9 g |

Bambu Studio 02.09.02.62 estimates **16 h 48 min and 562.0 g** across
the four plates. Times are rounded individually. Allow extra time for
three plate changes and reloading the left spool. The estimate includes
36 AMS changes and 222 nozzle switches.

| Filament including purge and tower | Estimated use |
| --- | ---: |
| Dark Blue Matte (navy) | 265.4 g |
| Turquoise Basic (aqua) | 156.8 g |
| Jade White Basic (ivory) | 108.1 g |
| Mandarin Orange Matte | 30.0 g |
| Support for PLA/PETG | 1.65 g |

Allow extra filament beyond these estimates. The parts use about 514.5 g.
Tree supports use 0.65 g including 0.11 g of interface material. Purge uses 19.8 g and
prime towers use 27.1 g. The [plate viewer](index.html#plates)
marks each tower footprint in coral.

- Keep automatic Tree Slim supports enabled. Use regular PLA for the trees
  and the special support filament only for the interface. The project uses
  zero top Z distance, zero top interface spacing, Rectilinear Interlaced,
  and independent support layer height off. Leave the flushing volumes intact.
- Remove the accessible supports in the lower jaw on plate 1, under the
  crank and in the two mount recesses in Water on plate 2, and under the
  lifter foot on plate 3. The reef, all fish parts and the upper jaw
  have no support paths in this slice. Keep the automatic brims on the
  narrow upright screws and remove them after printing.
- Keep the project support overrides on the three Guides and Follower.
  Their small slots have sloping roofs. When importing STLs, turn support
  off on those four parts only. Leave the crank shells together and print
  the guard face down and the six starfish screws head down.
- Number the fish in order of increasing Y on plate 3. The middle fish is
  offset inward on its wake. The three Guides, runners and wakes are
  interchangeable within each type. The two Mount screws are identical.
- All four slices completed without plate warnings. The CLI tool-change
  parser flagged T1001, T65535 and T65279 in the stock machine start/end
  commands. Review the slice with the installed H2D preset before sending it.

### Printing from STL instead

Extract `print/parts.zip`. Print each of the 34 files under `STL/` once in its
supplied orientation. Load them as separate objects. For multicolor printing,
replace a whole STL with the files in its matching `AMS/` folder. Import that
folder together as **one object with multiple parts** to preserve alignment,
then assign colors by filename. Leave space for the prime tower.

## First-fit checks

At step 5, fit the longest slotted screw (Elbow) through the tail into the
body tongue. At step 7, fit the wider cap (Shoulder) through the body into
Water. Stop when each shaft seats. Expect 1 mm of total vertical movement
at the tail pivot and 0.55 mm clearance above the body at the shoulder.
Check for free swing at both joints. Do not tighten away the clearance.

Check the grip on its own. The radial gap is 0.45 mm. The grip should spin and
stay captive. Check the upper head after step 20 on a level surface. It should
fall freely to a small gap above the lower lip. Never force a tight joint.

### Fitting the guard

With the small gear and spinner already on the post, follow steps 16 and 17.
The stepped rim locates the guard. Seat it flat before starting any screws.
Start all six, then finger-tighten opposite pairs in turn. Stop when the
heads touch. Do not use the screws to pull a bowed or misaligned guard down.
Check all six heads before use. Stop if a screw loosens, the guard lifts,
the handle catches or the gear teeth rub.

### Removing the guard

1. Set the base on a level surface. Stop the crank anywhere in the lap.
   The round opening clears the shark without a special alignment.
2. Turn the six starfish screws counterclockwise, about 3½ turns each.
   Set them aside out of children's reach. Count all six before lifting.
3. Raise both ends of the guard evenly. Leave the animals, reef and handle
   installed. If the guard catches, lower it and check that it is level.
   Keep the wheels still while open.
4. Refit the guard and all six screws before turning the handle again.

See [the last page of the booklet](Assembly.pdf#page=24) or choose **Remove
guard** in the 3D viewer. The animation moves all screws together for
clarity. On the print, release them individually.

### Optional trial sectors

The three optional sector pieces under `Test/` let you check motion before printing
the full base. Keep the tail screw seated when transferring the assembled body and tail to the full wheel.

- **Shark** — Follow steps 1–7 using Water-sector in place of Water. Lower it
  over the post on Cam-sector with both pins in the groove, then do steps
  18–20. Keep the deck level and sweep about 24° each way by hand from the
  middle. Check the tail joints, the sliding rod and the gravity return.
- **Fish** — Use Fish-sector in place of Water-sector on the same Cam-sector.
  Fit set 1 using steps 8–11. Center the narrow wedge on the wider wedge, with
  its guide in the groove. Sweep 30° each way by hand for a full cycle.

For the full build, set the shoulder 45° counterclockwise from the crank axis
and seat all five hanging pins in the groove. **The lower jaw goes on first. Fit the guard before the upper head.**
Secure all six screws. Install the lifter flat end down,
then fit the upper head, hinge screw and reef. Turn slowly through two full crank turns each way.
Check that the reef stays fixed and the fish, shark and grip move freely.

## Rebuild and check the design

From this directory, using Python 3.10.11 or a compatible interpreter in a
separate environment, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python cad/build.py build
.venv/bin/python cad/check.py
.venv/bin/python cad/support.py
.venv/bin/python cad/gravity.py
```

Edit the geometry in [build.py](cad/build.py), [crank.py](cad/crank.py) and [fastener.py](cad/fastener.py).
[motion.py](cad/motion.py) defines the cam and linkage positions.
The exporter writes `build/parts.zip` and `build/scene.js`. After checking a
revision, update `print/parts.zip` and `viewer/scene.js` together. Recreate
and verify the Bambu plates separately. The exporter leaves both 3MF projects, the film
and PDF unchanged.

Both HTML pages use the same geometry. Assembly cameras, arrows and text live
in [steps.js](viewer/steps.js).
The [plate viewer](viewer/plates.js) reuses
the same geometry with placements from the H2D project and material estimates
from its Studio slice. Refresh those values when changing the layout or slice.

To refresh the PDF, serve this directory with
`python3 -m http.server 8000 --bind 127.0.0.1`, open
`http://127.0.0.1:8000/assembly.html?print` in Chromium and wait for the title
**Ready to print**. Save all 24 pages as landscape US Letter at 100%, with
background graphics, zero margins and browser headers and footers disabled.

The checks cover nominal motion, clearances, thread travel, guard removal and disconnected layer starts.
The gravity simulation uses the four-wall sliced head mass of 6.73 g. It
predicts a smooth return at 0.50 N·mm of hinge resistance through 120 crank
rpm. At 0.80 N·mm the head-only model lags by 0.88 mm at 120 rpm. These are sensitivity tests
on a level base with no rebound. Real friction and wear need physical testing.
Update the mass properties if changing the head or slicing settings.

## Repository and credits

Git LFS applies to `Reef-Run.mp4` only in this folder. For a Git checkout,
install Git LFS and run `git lfs pull --include="reef-run/Reef-Run.mp4"` from
the repository root if the film is a text pointer. The standalone download
includes the playable video.

Original work is covered by the [repository license](../LICENSE).
The bundled Three.js and OrbitControls code is distributed under the
[MIT license](viewer/THREE-LICENSE.txt).
