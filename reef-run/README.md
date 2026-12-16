# Reef Run

**Hand-cranked ocean automaton · 34 printed parts · no hardware · 298 × 210 × 63 mm**

[Open the 3D viewer](index.html) · [Print the five plates](#print-on-the-h2d) · [Assembly PDF](Assembly.pdf) · [Interactive guide](assembly.html) · [24-second film](Reef-Run.mp4)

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

**Prototype for supervised demonstration.** The crank grip and loose mouth
lifter worked on a physical print. The lifter can fall out if the base is
inverted. Keep the base level when moving it. Long-term retention and
durability have not been established. See the [load assessment](Load-check.md).

## Start here

1. Extract the whole archive and open **index.html** in a browser with WebGL 2.
   Keep both HTML files beside the viewer and print folders. Everything works
   offline. Pause, scrub through a lap or choose **Cams** to see the mechanism.
2. Scroll to **Print plates**. Open files 01–05 as separate projects in Bambu
   Studio and slice at 100%. The table below lists the spool changes.
3. Sort the 34 parts on page 2 of the [booklet](Assembly.pdf). Follow the
   18 steps in the booklet or use the arrow keys in the [interactive guide](assembly.html).
   Each tray shows the parts to add. Compare the fitted view before continuing.

Choose **Rotate** or **Pan** to change how dragging works. Shift-drag, right-drag
or move two fingers together to pan in Rotate mode. Scroll or pinch to zoom.
**Expand** opens a larger plate view. **Reset** recenters it.

**Adult assembly and supervised demonstration only.** The screws come out completely.
Check the shoulder and tail screws before use. Small parts can come loose. Keep away from children who mouth parts. Keep fingers clear of
the jaws, slots and crank gap. Turn the crank only with the guard fully seated.
Stop if any part binds, cracks, lifts or comes loose. This prototype has no
toy safety certification.

## Print on the H2D

Use two standard 0.4 mm hotends and a textured PEI plate. The projects use
0.20 mm Standard, four walls and PLA. The rounded end of the mouth lifter
uses **0.10 mm layers**. Keep the supplied orientation and layer profile.
Each 3MF contains one editable plate without machine G-code.

| Open as a project | Left external spool | Right AMS | Time | Total |
| --- | --- | --- | ---: | ---: |
| [01 · Shark and base](print/01-Shark-and-Base.3mf) | Dark Blue | Jade White, support | 6 h 30 min | 268.0 g |
| [02 · Water and crank](print/02-Water-and-Crank.3mf) | Turquoise | Jade White, orange, support | 4 h 38 min | 160.2 g |
| [03 · Guard and six starfish screws](print/03-Guard-and-Screws.3mf) | Desert Tan | Turquoise, orange | 2 h 35 min | 78.5 g |
| [04 · Center island](print/04-Center-Island.3mf) | Orange | Desert Tan, turquoise | 1 h 25 min | 31.8 g |
| [05 · Three fish and mouth lifter](print/05-Fish-and-Lifter.3mf) | Orange | Dark Blue, Jade White | 1 h 41 min | 25.7 g |

Bambu Studio 02.09.02.65 estimates **16 h 49 min and 564.2 g** including
startup and 34 AMS changes. Allow extra time for four plate swaps and
three left-spool changes. Check the mapping on each file. The H2D profile
includes a support material slot even on jobs with no support paths.

| Filament including purge and tower | Estimated use |
| --- | ---: |
| Dark Blue Matte | 264.3 g |
| Turquoise Basic | 156.7 g |
| Desert Tan Matte | 95.2 g |
| Jade White Basic | 25.3 g |
| Mandarin Orange Matte | 21.4 g |
| Support for PLA/PETG (GFS05) | 1.3 g |

Approximate toolpath usage is 518.3 g of parts, 0.64 g of supports,
0.24 g of brims, 18.5 g of purge and 26.3 g of prime towers. Allow a
little extra for startup and handling. The [viewer](index.html#plates)
marks each tower footprint in coral.

- **01 and 02** need automatic Tree Slim supports. Use regular PLA for trees
  and Bambu Support for PLA/PETG only for the interface. Keep zero top Z
  distance, zero top interface spacing, Rectilinear Interlaced and independent
  support layer height off. Leave the flushing volumes intact. Remove supports
  from the lower jaw, under the crank and in the two mount recesses in Water.
- **01** keeps the six threaded holes clear. Leave the four support overrides
  on the three Guides and Follower. **02** keeps the crank shells together.
- **03** prints the guard face down and the six screws head down. **04** uses
  the same sand color on the island. **05** uses white for stripes and the
  lifter. Mark the middle fish while it is on the plate. Its key is offset.
- **05** prints the small flat end of the pin on a 5 mm brim. Trim the brim.
  At step 15, turn the pin over and drop it through the jaw **round end down**.
  The dome rides on the base ramp. Never glue the pin in place.

### Replacement parts

Already have the reinforced one-piece jaw? Keep it and the other reinforced
parts. Only the lifter geometry changed. To replace a missing pin or switch
back from a split jaw, open [Pins and Jaw](print/optional/Pins-and-Jaw.3mf).
This optional project uses two walls and is excluded from the build totals.

| Replacement plate | Left external spool | Right AMS | Time | Total |
| --- | --- | --- | ---: | ---: |
| 1 · Three loose lifters, two spares | Unused | Jade White | 15 min | 1.17 g |
| 2 · One-piece lower jaw | Dark Blue | Jade White, support | 39 min | 9.87 g |

### Matching parts

If upgrading from the earlier design with stops on both pivots, keep the
Lagoon base, Water wheel, Crank, Body, upper Shark, Reef and six starfish
screws. Use the reinforced Jaw, Hinge, Shoulder, Tail, Elbow, Follower and
Guides from 01, Mount screws, Runners and Wakes from 02, Guard from 03 and
the Minnows and rounded lifter from 05.

Always pair the shorter rear Follower with the new Tail. The earlier
follower is too long for this pocket. Use complete matching fish sets,
including the Guide, Runner, Wake and Minnow. For earlier revisions use
the full new set. The optional driver in `Test/Slot-key.stl` prints flat
on its broad face. Use the updated 2.6 mm wide, 1 mm thick blade or a
matching small flat screwdriver. Use light fingertip pressure. Back off
at the first sign of binding. A seating shoulder limits travel but cannot
prevent damage from excess torque.

### Optional guard fit test · about 31 minutes and 14 g of PLA

Open [Guard-fit.3mf](print/optional/Guard-fit.3mf) as a project and slice at 100%.
This separate one-spool trial prints one screw and matching sections of the
base and guard. For a material-specific check, assign navy to the socket
and Desert Tan to both the seat and screw. The estimate is for one spool.
The trial uses the complete knob shape in one color. The full project adds
the flush orange starfish on the sand-colored face.

1. Turn the thin seat over so the step underneath nests on the socket.
   Match the outside curves and check that the faces sit flat.
2. Set the screw in the opening. Turn it backward slowly until the lead
   drops into the thread. Turn clockwise with fingertips until the head
   touches the seat. Expect roughly three engaged turns.
3. Check for rocking or thread skipping. Unscrew and refit a few times.
   Stop at binding, cracking, white stress marks or stripping. Check for
   strands or a flared first layer before changing clearances. The full
   rim, repeated loads and the different colors still need their own tests.

### Printing from STL instead

Extract `print/parts.zip`. Print each of the 34 files under `STL/` once in its
supplied orientation. Load them as separate objects. For multicolor printing,
replace a whole STL with the files in its matching `AMS/` folder. Import that
folder together as **one object with multiple parts** to preserve alignment,
then assign colors by filename. Leave space for the prime tower.
For the lifter, use a 0.20 mm first layer and a 5 mm outer brim with no gap.
Reduce layer height from 0.20 mm at 18.2 mm to 0.10 mm at 18.6 mm and keep
0.10 mm to the top. Leave supports off for the lifter.

## First-fit checks

At step 5, fit the longest slotted screw (Elbow) through the tail into the
body tongue. At step 7, fit the wider cap (Shoulder) through the body into
Water. Stop when each shaft seats. Expect 1 mm of total vertical movement
at the tail pivot and 0.55 mm clearance above the body at the shoulder.
Check for free swing at both joints. Do not tighten away the clearance.

Check the grip on its own. The radial gap is 0.45 mm. The grip should spin and
stay captive. Check the upper head after step 17 on a level surface. It should
fall freely to a small gap above the lower lip. Never force a tight joint.

### Fitting the guard

With the small gear and spinner already on the post, follow steps 13 and 14.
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

See [the last page of the booklet](Assembly.pdf#page=21) or choose **Remove
guard** in the 3D viewer. The animation moves all screws together for
clarity. On the print, release them individually.

### Optional trial sectors

The three optional sector pieces under `Test/` let you check motion before printing
the full base. Keep the tail screw seated when transferring the assembled body and tail to the full wheel.

- **Shark** — Follow steps 1–7 using Water-sector in place of Water. Lower it
  over the post on Cam-sector with both pins in the groove, then do steps
  15–17. Keep the deck level and sweep about 24° each way by hand from the
  middle. Check the tail joints, the sliding rod and the gravity return.
- **Fish** — Use Fish-sector in place of Water-sector on the same Cam-sector.
  Fit set 1 using step 8. Center the narrow wedge on the wider wedge, with
  its guide in the groove. Sweep 30° each way by hand for a full cycle.

For the full build, set the shoulder 45° counterclockwise from the crank axis
and seat all five hanging pins in the groove. **The lower jaw goes on first. Fit the guard before the upper head.**
Secure all six screws. Install the plate 5 lifter with the rounded end down.
Then fit the upper head, hinge screw and reef. Turn slowly through two full crank turns each way.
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
and verify the Bambu plates separately. The exporter leaves the 3MF projects, the film
and PDF unchanged.

Both HTML pages use the same geometry. Assembly cameras, arrows and text live
in [steps.js](viewer/steps.js).
The [plate viewer](viewer/plates.js) reuses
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

## Repository and credits

Git LFS applies to `Reef-Run.mp4` only in this folder. For a Git checkout,
install Git LFS and run `git lfs pull --include="reef-run/Reef-Run.mp4"` from
the repository root if the film is a text pointer. The standalone download
includes the playable video.

Original work by nicholasjconn is covered by the [CC BY-NC 4.0 license](../LICENSE).
The bundled Three.js and OrbitControls code is distributed under the
[MIT license](viewer/THREE-LICENSE.txt).
