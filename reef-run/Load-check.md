# Reef Run · Integrated crank prototype

**For adult prototype evaluation.** No physical retention, fatigue or impact tests have been performed. The production film shows an earlier design. The stepped rim and screws are new and still need a physical fit check.

## Guard retention

A stepped seat locates the cover horizontally. Six independent, right-hand
thumbscrews carry upward loads through broad heads and threaded pads. Each
head is about 25 mm across. The shank has a 12.8 mm root diameter around
a 5.2 mm axial bore. The resulting annulus has about 107 mm² of nominal
section, versus about 9 mm² at a former 3.4 mm peg. These areas alone
cannot predict pull strength. The screws still have layer boundaries normal
to their axes. Threads can strip and the head-to-shank joint can separate
if over-tightened.

The orange starfish pattern is flush with the ivory screw head. The five rounded
lobes leave at least 10.9 mm from the screw axis to the outside of the head.
The thread, bore and seating height are unchanged.

The revised circular guard has an 88.7 mm opening radius around the 88 mm
water disk. The shark reached 87.84 mm in the nominal motion check. The guard
now overlaps less of the large gear. It still covers the tooth tips and a
narrow continuous band at the tooth roots. Check for wheel lift and rubbing
through a full turn on a physical assembly. Use the matching wheel and guard.

The pitch is 3.8 mm. The socket profile has 0.38 mm of radial clearance.
The CAD check sampled the helical withdrawal every 10 degrees through 3½
turns. Direct lifting with the screws installed contacts the heads.
The fit sample and production G-code both have four paths around the bore
and four around the outside, with gap fill between them at the sampled
13 mm layer. The sample is a fit test. It cannot establish vibration
resistance or the strength of the full guard.

[Inspect the cross-section](viewer/lock.svg) · [Print one joint](print/Guard-fit.3mf)

## What the slicer shows

The previous snap crank has two 1.6 × 8 mm springs. Four filament paths run along each spring where it bends sideways for installation. A simplified cantilever calculation estimated roughly 1% surface strain during seating. This does not establish a pull-off force, a fatigue life or a margin against cracking at the roots.

The candidate removes both springs. A continuous disk connects the crank to the small gear. A 17.3 mm flange captures the rotating grip. The assembly fits through the larger dial opening down to the gear teeth, which the guard overlaps. The 0.45 mm radial bearing gap still requires a check on a real print.

The new H2D slice uses four wall loops throughout. On a sample through the 11.6 mm grip spindle, the wall path centers lie at radii of 4.38, 4.79, 5.20 and 5.59 mm. On the previous 9 mm spindle, the two radii were 3.90 and 4.29 mm.

## Illustrative load comparison

The following are nominal bending stresses. The comparison imposes a sideways load of 10 N at a 30 mm lever on both spindles. This is an example for comparing designs. It is neither a measured use force nor a pass threshold.

| Spindle | Outer diameter | Approximate inner diameter of walls | Stress |
| --- | ---: | ---: | ---: |
| Previous | 9.0 mm | 7.34 mm | 7.5 MPa |
| Integrated drive | 11.6 mm | 8.32 mm | 2.7 MPa |

The estimate treats the walls as a continuous hollow circle with an empty core, using 32 M D / (π (D⁴ − d⁴)) with M in N·mm. The inner boundary is the innermost wall path radius less half its nominal 0.45 mm width. Voids, seams, layer adhesion, local stress concentrations, joint play, impacts and wear can change the actual result. The ratio is useful for comparing geometry only.

## Remaining concerns

- **Guard.** Carry the unit by its base. Periodically check all six screws for loosening or thread damage. Stop if any head lifts or a joint opens. The design has no child-resistant certification.
- **Fish.** The twin 3.3 mm upright pegs on each slider are supported by the wake and fish sockets after assembly. Side loads on a fish can concentrate at a single root. Do not pull on the fish. Inspect the pegs before and after assembly.
- **Other parts.** The 3.6 mm hinge pin is supported on two cheeks. The longer 5.4 mm rear follower can bend if a wheel is forced down with its pins outside the channel. The thin fins and coral tips are decorative. Support parts at the hub or base, away from the tips.

## Before use

Print the crank first to check that the grip spins and stays captive. Check the smaller pins, the six threaded sockets and the seating faces. Assemble with the base level and stop at any unexpected resistance. With the guard seated, turn slowly for a full lap, then check for rubbing, guard lift, looseness, stress whitening or cracks. Keep small pieces away from children. Keep this prototype out of play until physical retention and durability have been assessed.
