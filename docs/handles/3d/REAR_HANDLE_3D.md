# Rear handle in 3D: three concepts on the real bow (REAR-HANDLE-3D, 2026-12-13)

A study only: nothing here is applied to the CAD, the twin, a test or a limit. Each concept is a set of simple solids
with real dimensions, placed on the CAD export `data/cad_exports/2026-12-07_p2` (frame B, Load pose), with the cocking
arm turned to its rear stop and a right hand at the size of a 95th-percentile man (ANSUR II). All three use
REAR-HANDLE's maple grip (18°, 115 mm clear length, 32 × 42 mm oval, 76 mm reach to the trigger) and replace today's
swivel and lower cheeks (245 g of 6061).

In every picture: maple in wood colour, new aluminium parts light blue, steel pins dark grey, the cocking arm orange,
the bow grey, the hand see-through.

## How you use each one

- **A, rear fold.** To cock, pull the plunger knob on the left side with your thumb, swing the grip back over the top
  until it rests behind the bow, pull the arm all the way back and forward again, then swing the grip down until the
  plunger clicks in; to shoot, just hold the grip and pull the trigger.
- **C, side fold.** To cock, pull the plunger knob on the left, fold the grip a quarter turn to the right and hold it
  there like a side handle while your other hand pulls the arm back and forward, then fold it down until it clicks;
  to shoot, hold the grip and pull the trigger.
- **D, split grip (new).** To cock, pull the two wooden halves of the grip apart sideways (each slides 19 mm and clicks
  open), pull the arm back and forward through the gap between them, then squeeze them back together until they click;
  to shoot, hold the closed grip (your squeeze keeps it shut) and pull the trigger.

D is the new concept: the grip neither comes off nor folds. It opens down its middle like a pair of doors that slide,
and the arm passes between the halves.

## Pictures (all in this folder)

| | A rear fold | C side fold | D split grip |
|---|---|---|---|
| shooting, 3/4 | `A_shoot_34.png` | `C_shoot_34.png` | `D_shoot_34.png` |
| shooting, side (from the right) | `A_shoot_side.png` | `C_shoot_side.png` | `D_shoot_side.png` |
| cocking, 3/4 (arm at its rear stop) | `A_cock_34.png` | `C_cock_34.png` | `D_cock_34.png` |
| pivot and latch close-up | `A_closeup.png` | `C_closeup.png` | `D_closeup.png` |
| motion (grip out, arm back and forth, grip in) | `A_motion.gif` | `C_motion.gif` | `D_motion.gif` |

## Numbers

Clearances are 3D: the arm's sweep (its plates, the midarm and the dowels all sit inside |y| ≤ 16.9 mm) is taken as a
prism, the side area the arm sweeps from −7.0° to its −139.7° rear stop times |y| ≤ 16.9, and every point of each
part is measured to it. The rule is 2 mm (REAR-HANDLE, TWIN-UI4-C). Source: `rear_handle_3d_numbers.json`.

| | A rear fold | C side fold | D split grip |
|---|---|---|---|
| How it clears the arm | grip turns 130° back on a Ø6 pin at (x −332, z −34) | grip turns 90° to the right on a hinge along x at (y −23, z −28) | each half slides 18.9 mm out (open width 69.8 mm) |
| Grip to the arm when shooting (arm at rest) | 26.2 mm | 26.2 mm | 26.2 mm |
| Moved grip to the arm's sweep | 21.7 mm | 2.1 mm | 2.0 mm |
| Fixed new parts to the sweep | 2.0 mm (pin ears, latch lug) | 2.0 mm (knuckles, leaf, latch lug) | 2.5 mm (block) |
| Latch pin pulled out (11 mm), to the sweep | 2.1 mm | 2.1 mm | – (no plunger); open pins 4.2 mm, 7.1 mm still in the block |
| Hits on the bow's parts along the motion (3D vertex check every 5° or 1 mm) | none | none | none |
| Where it sits when moved | behind and above the TopHandle, to x −447, z +34 | to the right, out to y −140, z −67…−24 | halves at y ±18.9…±34.9 (ears to ±38.9) |
| Mass (maple + 6061 + steel + bought parts) | **153 g** (grip with tongue 115, ears + lug 19, pin 8, plunger 12) | **137 g** (grip 103, hinge leaf, knuckles + lug 15, pin 7, plunger 12) | **186 g** (halves with ears 125, block 30, four pins 23, detents and bushes 8) |
| Saved against today's 245 g | 92 g | 108 g | 59 g |
| Latch | Ø6 index plunger with pull knob in a 5 mm 6061 lug on the left cheek, into a bush in the grip's side; 85 N at the 100 N design load (wood bearing margin 5.7, REAR-HANDLE) | the same plunger and lug; 155 N at 100 N (margin 4.2, REAR-HANDLE); the hinge takes the main loads | a spring-ball detent in the block clicks into two grooves on one pin of each half (closed, open); about 15 N to open (assumed); the hand's squeeze keeps the grip shut |
| Pin / hinge load at 100 N | pivot pin as REAR-HANDLE | hinge pin as REAR-HANDLE | 243 N per Ø5 pin (100 N fore-aft at mid-grip on one half alone); in a Ø8 × 12 mm bush in maple 2.5 MPa, margin 4.0 against 10.1 MPa (HANDLES rule: 2) |

Labels: geometry CAD; the arm sweep simulated geometry (CAD arm turned about its pivot); the hand sourced (ANSUR II
95th % male, schematic); the 100 N design load, the maple density (0.706 g/cm³, Wood Handbook) and the bought-part
masses (plunger 12 g, detents and bushes 8 g) assumed.

**Sensitivity (each input moved once).** One input matters: how far the arm can swing past its rear stop. The arm
stops where the carriage meets its rear stop (crank 139.7°, capped at 140° in the linkage), so D's fixed block is
drawn 2 mm clear of the sweep at 140.2° (0.5° past): 2.5 mm at the stop, 2.0 at 140.2°, 1.1 at 140.7°. A and C do not
move with it (2.0 / 2.1 mm stay). Arm plates 0.5 mm wider on each side (tolerance, wobble) take 0.5 mm off every
clearance set by the band (A's ears and lug 1.5, C's folded grip 1.6, D's open halves 1.5); D's block does not move
with it. Nothing else is within 10 % of a limit. The 2 mm clearances of C and D (and A's ears and lug) are the rule
itself, chosen when placing the parts, not luck: they are where each part was put.

## How each one is made (3-axis mill, band saw, drill press)

- **The maple grip (all three):** a 45 × 95 × 125 mm hard-maple blank, grain along the grip. Side profile on the band
  saw, the oval with a router (round-over) and a rasp, finished by hand. Steel bushes for every pin are glued in.
- **A:** the grip keeps a 19 mm tongue at the back; its two faces are milled from each side (two setups, the grip
  clamped on its flat top) and the Ø6 cross hole drilled from the side in the same setup. The two pin ears are 6 mm
  6061 plate, profile-milled from the top with the r 0.5 corner-radius end mill, hole drilled in the same setup, and
  screwed under the TopHandle and the cheeks' rear ends. The latch lug is 5 mm 6061, profile-milled, with a threaded
  hole for a bought index plunger. The cheeks are cut flat at z −28 from below.
- **C:** a bought stainless hinge (or a 3-knuckle hinge: 6061 leaf and knuckles milled from bar, Ø5 hole drilled from
  the end) screwed under HandleRight's outer half, the grip's knuckle on a short flange screwed to its top; the same
  latch lug and plunger as A.
- **D:** shape the whole grip as one, then split it: glue two 16 mm maple boards with paper in the joint, shape the
  grip, and split it along the paper (the woodturners' split-blank trick), so the halves match exactly. With the halves
  clamped on the block, drill the four Ø5 pin holes through all three in one setup from the side, then ream the block
  for the bushes. The block is 14 mm 6061, profile-milled from the side face with the r 0.5 end mill, with two tapped
  M4 holes from the top into HandleMiddle's underside. The pins are Ø5 × 38 ground steel, pressed 12 mm into their own
  half; two have the detent grooves turned in.

## What each one is good and bad at

| | Good | Less good |
|---|---|---|
| A | one motion, the grip stays on the bow centred; the beavertail seats the web of the hand; far from the arm (21.7 mm) | folded, it stands up 34 mm behind the TopHandle and sticks out 69 mm behind it; the latch takes the rearward pull |
| C | folded, it is a handle to hold the bow while cocking; the hinge takes the loads | asymmetric; sticks out 140 mm to the right; 2.1 mm from the arm when folded |
| D | nothing folds or comes off; the bow stays symmetric and compact (70 mm wide open); grip force closes it; no plunger | two parts to move instead of one; a split line runs down the middle of the grip; the beavertail ears are 40 mm wide; the block's clearance depends on the arm's rear stop (2.0 mm at 0.5° past it); the heaviest of the three |

None of them is picked here: the choice, or a mix, is Gabriel's.

## Reproduce

```
C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/3d/rear_handle_3d.py   # solids, checks, numbers
C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/3d/render_3d.py        # stills and GIFs (headless Edge)
```

The renderer is the twin's three.js in headless Edge (VTK is blocked on this PC by application control); the scene
goes to `scratch/rh3d/` (not in git).
