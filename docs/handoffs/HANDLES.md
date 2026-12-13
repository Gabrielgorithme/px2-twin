# HANDLES: what the handles carry, wood or not, and a Tensioner that doesn't need the side handles

Frame B, mm, N, MPa. Study only: nothing changed in the CAD, the twin, a test or a limit, and none of Gabriel's files
were touched. Scripts and data: `docs/handles/handles_calc.py` → `handles_calc.json` (hand calculations),
`docs/handles/tens_mount_fe.py` → `tens_mount_fe.jsonl` (quick FE). Geometry comes from the CAD export pack
`data/cad_exports/2026-12-07_p2` (meshes on their Load transforms, sectioned in scratch). Loads are
DRY-LOADS / BAL-04 / FE-COCK values (`simulated`). The wood figures are clear-wood means from the USDA Wood Handbook
FPL-GTR-190 (2010), Tables 5-3a, 5-6 and 5-7, at 12 % moisture. The rear handle sketches were moved to their own
task, REAR-HANDLE (coordinator 12:47, Gabriel: "rear handle should be a separate task from tensioner and wood
handles"). This file only says which part the rear handle is and what it carries.

## Plain summary (for Gabriel)

- **The side handles do carry load in the CAD, but only because of one screw.** The Tensioner is held two ways at
  once: by the two M4 countersunk screws that already go down through the riser's front lip into it, and by the
  M4x30 cross screw through the thin front tips of HandleLeft and HandleRight. Those tips are only 2 mm thick beside
  that screw. If they took the cable load they would tear out in an unstopped dry fire even in 6061 (margin 0.84),
  and wood there is hopeless (margin 0.1 in a normal shot). Your prototype works because the riser screws do the job.
- **The riser screws alone are enough (recommended Tensioner mount, option B).** The two M4x12 countersunk screws
  into the riser lip carry the whole cable load: margin 2.5 in a normal shot and 1.26 in the worst dry fire with
  ordinary 8.8 screws, 2.16 with 12.9 screws. The lip itself has margins of 3.6 or more. So: **drop the M4x30 front
  cross screw, fit 12.9 countersunk screws, and trim the side handles' front tips back about 3 mm.** The Tensioner
  is then independent of the side handles. It also gets room for a larger round at its root, the spot DRY-FIX could
  not fix (FE below). This also removes the screw that SAFE-NEW said had to move for its plunger.
- **Your idea (a tongue clamped between the riser and HandleMiddle) works but needs more.** A 3 mm tongue has to go
  full width, so HandleMiddle's top and both MidPlate2 plates lose 3 mm over 41 mm. Friction holds it in a normal
  shot (1.23) but not in a dry fire (0.61), so it would also need two dowels into the riser. It ties the Tensioner to
  HandleMiddle, and it does nothing for the root. Kept as the second option.
- **Wood, part by part** (after option B):
  - **HandleLeft and HandleRight: yes, with changes.** Grain along the grip, the cross bolts in steel sleeves or with
    16 mm washers (wood crushes under small washers), no screw tip at the front. About 76-87 g instead of 334 g.
  - **HandleSwivel (the rear grip): yes.** It carries only your hand, at most 120 N. About 22-25 g instead of 96 g.
    Its new shape is REAR-HANDLE's job.
  - **TopHandle: yes.** It carries no load (the swivel's stop and a cover). About 19-21 g instead of 82 g.
  - **HandleMiddle: no, keep it aluminium.** It sets the spacing of the trigger plates: the nut has 0.19 mm of
    side clearance, and 15 mm of wood swells or shrinks about 0.3 mm with the seasons. It also holds the four riser
    screw threads and passes the latched 600 N to the riser.
  - Total saved with walnut: about 410 g of the bow's 1.99 kg.

## 1. What each handle carries

### 1.1 Parts and load path (CAD, measured on the export meshes)

| part | what it is | how it is held | in the load path of |
|---|---|---|---|
| HandleLeft / HandleRight (6061, 169.5 / 164.1 g) | side cheeks: top block z -14..23 beside the plate stack, a grip skin 8.3 mm thick down to z -126, front tip to x -220.9 | 4 M4x30 cross bolts (x -272.6/-279.3/-290.3/-305.0) through the stack; outer riser M4x18 at y ±13.5 (left out on Gabriel's prototype); M4x30-7 at x -226.4 through the 2.0 mm front tips and the Tensioner block | the Tensioner (via M4x30-7, see 1.3), the plate stack's share, the hand |
| HandleMiddle (6061, 94.2 g) | centre block y ±7.45 between the two SliderBody_MidPlate2 | the inner four riser M4x18 (y ±4.45) thread into it; the cross bolts | everything that goes from the plate stack and the cheeks to the riser |
| HandleSwivel (6061, 95.7 g) | **the rear handle**: the grip core, 30 mm wide, z -30..-126, between the cheeks' grip skins, on the M4x30-6 pivot (x -304.7, z -36.9); swings back to let the arm pass while cocking (TWIN-UI4-C) | pivot bolt only (free hinge in the CAD) | the hand only |
| TopHandle (6061, 81.7 g) | rear cover, 90 mm wide, x -378..-306 | 3 M6x16 into the rear faces of HandleLeft / Middle / Right | nothing (swivel stop, slider guide) |
| HandleStock | the hidden master body the cheeks are cut from (ExcludeFromBOM): not a part | | |

**Which part is the rear handle.** HandleSwivel. HandleStock is not a physical part (hidden master body, excluded
from the BOM). HandleSwivel is the only hand-held part never made: Gabriel's prototype has the side handles and the
middle block. Its grip is 86-96 mm long (z -30..-126) and 36-40 mm fore-aft inside a 47 mm wide sandwich with the
cheeks. That fits his "too small". REAR-HANDLE measures it against hand data.

### 1.2 Forces per handle (`handles_calc.json` `loads_by_case`; hand calculation on simulated loads)

The cables pull the Tensioner forward by 2·dx·Ts, where dx is the x part of the cable direction at the knob (0.770 at
C, root2.py). Their sideways parts cancel through the Tensioner plate. The nut force and the cocking lever reaction
enter the plate stack (FE-HANDLE). Everything that enters the handle stack leaves it to the riser through the riser
M4x18 screws.

| case | Ts per cable | Tensioner forward pull | plate stack (nut / lever pivot) | grip (hand) | riser-to-handle joint today (bound: Tensioner through the cheeks) | same, Tensioner on the riser (option B) |
|---|---|---|---|---|---|---|
| holding | 0 | 0 | 0 | 19.5 (bow weight, 1.99 kg) | 0 | 0 |
| latched, E40 limit | 573 (E35 501.5 x 40/35, assumed linear) | 1070 | 600 | 19.5 | 1670 | 600 |
| cocking, E40 rear stop | 573 | 1070 | 628 | **120** (hand cap, bound) | 1698 | 628 |
| shot 154 gr, C E40 | 1659 | 2556 | 0 | ~20 | 2556 | 0 |
| unstopped dry fire, C E40 EA 270.2 | 3343 | 5150 | 0 | ~20 | 5150 | 0 |

Per handle (today's CAD, bounds):
- **HandleLeft / HandleRight:** up to half the Tensioner pull each through the front tips (1278 N shot, 2575 N dry
  fire), plus half the plate-stack load (300 N latched, 314 N cocking), plus the hand on the grip (120 N cocking,
  about 20 N holding). The Tensioner share is **statically indeterminate**. The riser screws and the cross screw act
  in parallel, and the split depends on hole clearances. The riser path is the stiffer one: countersunk heads
  self-centre, while the cross screw sits in thin, counterbored tips. So the side handles probably carry much less
  than the bound. Gabriel's prototype runs without the outer riser screws, which agrees.
- **HandleMiddle:** the whole riser joint on Gabriel's prototype: 600-628 N from the plate stack, plus whatever
  Tensioner load reaches the cheeks (0-2556 N shot, 0-5150 N dry fire), through the four inner M4x18. With 8.8 screws
  preloaded to about 3.9 kN each and μ 0.2 (assumed), friction holds 3.1 kN.
- **HandleSwivel:** the hand only. Up to 120 N while cocking (the holding hand reacts the pull on the lever; a bound,
  since a braced bow takes less) and about 20 N holding. On the M4 pivot that is 1.0 MPa in 30 mm of bearing.
- **TopHandle:** no load from any simulation (FE-HANDLE).

### 1.3 The Tensioner's two paths today (`tensioner_paths`, per side, hand calculation)

| per side | shot C E40 (1278 N) | dry fire C E40 EA 270 (2575 N) |
|---|---|---|
| cheek tip 6061 (2.0 thick, 3.4 ligament), bearing / tear-out margin, if it took all | 2.59 / **1.69** | 1.29 / **0.84** |
| cheek tip in wood, tear-out margin (maple / walnut / birch) | 0.17 / 0.10 / 0.14 | 0.09 / 0.05 / 0.07 |
| riser lip 7075 (4 mm, 4.0 ligament), bearing / tear-out margin, if it took all | 9.45 / 7.27 | 4.69 / 3.61 |
| M4 countersunk screw in shear (yield), 8.8 / 12.9 | 2.54 / 4.36 | **1.26** / **2.16** |

Margin = allowable / stress. Allowables (assumed): 6061 Sy 276, 7075 Sy 503, τy = 0.577 Sy, bearing yield 1.5 Sy;
screw Rp 640 (8.8) / 1100 (12.9) on As 8.78 mm². At b E35 EA 222.5 (the nominal string) the cheek tip is at 1.05
and the 8.8 screw at 1.57.

## 2. Wood, handle by handle

Wood figures: Wood Handbook FPL-GTR-190 Table 5-3a, 12 % MC means (MOR / compression ⊥ / shear ∥ / tension ⊥ MPa;
density at 12 %): **hard (sugar) maple** 109 / 10.1 / 16.1 / - (no value in the table), 706 kg/m³; **black walnut**
101 / 7.0 / 9.4 / 4.8, 616 kg/m³; **yellow birch** 114 / 6.7 / 13.0 / 6.3, 694 kg/m³; compression ∥ 54.0 / 52.3 /
56.3. Coefficients of variation (Table 5-6): MOR 16 %, compression ⊥ 28 %, shear 14 %. Hence the rule of a margin
of 2 or more on the mean. Birch plywood: no clean sourced design table was found this session (EN 12369-2 is
paywalled). It is not used for a verdict; it remains a good choice for the L-shaped cheeks because it has no
weak cross-grain direction.

Checks with the Tensioner on the riser (option B), `wood_checks` (hand calculation):

| check | load | maple | walnut | birch |
|---|---|---|---|---|
| cheek neck bending (z -35, 2 x 49 x 13), 120 N at the grip bottom | 1.05 MPa | 104 along / - across | 96 / 4.6 | 109 / 6.0 |
| plate-stack bolt bearing in a cheek, ⊥ grain: 314 N on one bolt / shared by four | 6.0 / 1.5 MPa | 1.67 / 6.7 | 1.16 / 4.6 | 1.11 / 4.4 |
| M4 cross-bolt preload at half compression ⊥ under a Ø9 / Ø16 washer | | 248 / 942 N | 172 / 653 N | 164 / 625 N |
| swivel pivot M4 in 30 mm, 120 N | 1.0 MPa | 10.1 | 7.0 | 6.7 |
| seasonal movement across the grain, 6 % MC swing (0.0035 /% assumed, tangential) | 13 mm cheek 0.27 mm; 14.9 mm middle 0.31 mm, against 0.19 mm nut side clearance | | | |

| part | wood? | why | changes it needs | mass 6061 → walnut / maple |
|---|---|---|---|---|
| HandleLeft, HandleRight | **yes, with changes** | with the Tensioner on the riser it carries the plate share (≤ 314 N), the hand (≤ 120 N) and the clamp: all margins ≥ 4.4 when the four bolts share. One bolt alone gives 1.1-1.7, hence the sleeves. | (1) Tensioner on the riser (option B): no screw in the front tip, tip trimmed; (2) the four cross bolts in steel sleeves Ø6/Ø4 (or 16 mm washers) and lock nuts / spring washers, since preload under a small washer is limited to about 170-250 N and drops when the wood shrinks; (3) grain along the grip axis (or birch plywood); (4) the outer riser M4x18 left out (as on the prototype) or in M4 inserts; (5) the TopHandle M6 in a threaded insert (no load). | 333.6 g → 76 / 87 g |
| HandleSwivel (rear grip) | **yes** | hand only (≤ 120 N), pivot bearing margin ≥ 6.7 | brass or steel sleeve in the pivot hole for wear; grain along the grip; the shape comes from REAR-HANDLE | 95.7 → 22 / 25 g |
| TopHandle | **yes** | no load from any simulation; swivel stop | through holes for its 3 M6 (unchanged); grain across its 90 mm width | 81.7 → 19 / 21 g |
| HandleMiddle | **no** (keep 6061) | sets the rear spacing of the trigger plate pair (nut side clearance 0.19 mm against about 0.3 mm of seasonal movement); holds the four riser M4 threads; passes 600-628 N to the riser | none | 94.2 g (would be 22-25 g) |

**Inserts.** Use through bolts with nuts wherever the parts allow it: the four plate-stack cross bolts and the swivel
pivot already do. Threaded inserts are only for screws that carry no load: the TopHandle's M6 into the cheeks'
rear faces (an M6 knife-thread or hex-drive brass insert, OD about 8-10 mm, set in a pilot drilled to the
maker's size), and the outer riser M4x18 if Gabriel wants them (M4 insert, OD about 6-8 mm). Insert pull-out values
were not sourced. No verdict above depends on an insert.

**Crushing.** The only real crushing risk is cross-bolt preload. Under a Ø9 washer the wood takes about 170-250 N
at half its compression ⊥ strength, so use steel sleeves (the clamp then bears metal on metal through the stack) or
16 mm washers (650-940 N). Under the riser the cheeks see no screw head, because the riser screws' heads sit on the
aluminium RiserClamp.

**Saved mass** (walnut): cheeks 258 g, swivel 74 g, TopHandle 63 g, total about 395 g with HandleMiddle kept in
aluminium (about 380 g in maple).

## 3. A Tensioner that doesn't need the side handles

FE_PLACEHOLDER

## Decisions

- **Rear handle = HandleSwivel** (not HandleStock, which is a hidden master body excluded from the BOM; not
  TopHandle, which is a cover and carries nothing). Sketches dropped from this task: the coordinator moved them to
  REAR-HANDLE at 12:47 (Gabriel's words). Main's spec 8a553ee9 says the same.
- **Today's Tensioner load split is reported as two bounds, not solved.** The riser screws and the cross screw act in
  parallel and the split depends on hole clearances nobody has measured. Each path is checked as if it carried
  everything. That is the conservative answer for each part, and enough to pick the mount.
- **Recommended mount: option B (riser lip only), over Gabriel's tongue (option A).** B needs no new geometry for
  the strength path: the screws are already there. It frees the root corner and removes the screw SAFE-NEW had to
  move. A needs pockets in HandleMiddle and both MidPlate2, and dowels for a dry fire. Both keep the knob's slot and
  take-up. B is the least disturbance (section 0).
- **HandleMiddle stays aluminium.** It is the datum of the trigger plate spacing, and wood's seasonal movement (about
  0.3 mm) is larger than the nut's side clearance (0.19 mm). The 22 g saving is not worth a stack that changes with
  the weather.
- **Quick FE in the TENS-ROOT2 / DRY-FIX in-house TET10 model, not CalculiX.** The spec asked for one quick FE on
  this PC. Using the same model and mesh rules as DRY-FIX's T5 rows makes the riser-only support compare one to one
  with today's handle-cheek support. The model's audited convergence carries over, and the two-density check is
  repeated on the best option.
- **Wood verdicts on Wood Handbook clear-wood means with margin ≥ 2** (spec). Seasonal movement uses an assumed
  0.0035 /% MC tangential coefficient: Table 4-3 was not readable this session. That coefficient decides only
  HandleMiddle, where even half of it (0.16 mm) leaves the nut's 0.19 mm side clearance nearly used up.
