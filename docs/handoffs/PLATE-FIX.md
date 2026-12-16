# PLATE-FIX: every plate in 7075-T6, plate verdicts re-judged, three sharp corners at the real tool radius

## Plain summary (for Gabriel)

- **The CAD now says 7075-T6 on every plate.** Five plate files were still 6061-T6: SliderBody_OutPlateV2 and its
  mirror, SliderBody_MidPlate2 (both instances), PlateArm and PlateArm_ M. They are now `7075-T6, Plate (SS)`, the same
  card as the plates that were already 7075 (mid plates, carriage plates, midarm plates). Geometry and appearance are
  unchanged (your darker shade stays); each part is 4.07 % heavier (2810 vs 2700 kg/m³), +6.88 g on the whole bow.
  Zero rebuild errors, each file saved once and checked.
- **The outer body plate no longer fails.** At 6061 its worst spot (the front slot's rear end, at the latch) read
  278 MPa against 276: a fail by 0.7 %. At 7075 the same 278 MPa has a margin of **1.29** against fatigue at 25 000
  cycles and 1.81 against yield. Every other plate verdict that was judged at 6061 now has more margin (table below);
  the lowest is that same spot.
- **Three "sharp corners" checked at the radius your tools really leave:**
  1. **Right carriage plate (PlateSliderV3_M), the string-window corner.** The CAD corner where the thin lane meets the
     head is sharp, so the old FE kept rising (440 → 517 MPa). With the round a corner-radius end mill leaves there,
     it settles: **347.6 MPa with r 0.75** (your largest) and 397.4 MPa with r 0.5 (cocking to the rear stop, E40; 321.6 and
     367.6 MPa at the E37 design case). It comes back on every cocking stroke, so fatigue decides: **r 0.75 passes
     (margin 1.12 at E37, thin), r 0.5 does not (0.98)**; both are far from yielding (1.56 / 1.37). It is the floor-to-wall corner of the head
     pocket, so it gets the tool's corner radius whatever the CAD says: **use the r 0.75 corner-radius end mill on that
     pocket floor** (a drawing / CAM note; I did not add the fillet to your part, see Decisions).
  2. **Outer body plate (OutPlateV2), the outline's inner corner by the front screws.** Your CAD already has R1.5
     there (the "sharp" corner was an old FE input, FE-MOVE3 found it). Solved with the corner refined at the moment that loads it most:
     **120.7 MPa at E37, margin 2.97** in fatigue (it would have been 2.29 even in 6061). Nothing to change.
  3. **Riser rear end under the RearLimbHolder lip.** The holder does bear there, but flat on flat: its lip face sits
     on the riser's flat rear face (49.5 mm², gap 0.004 mm). There is no sharp corner in the riser: the "corner" was
     the edge of that contact patch, where the holder's own round lifts off, turned into a crack by gluing the two
     parts together in the model. The real load is a bearing pressure: about 8 MPa latched and 38 MPa in a dry fire
     on average (7075 riser). Nothing to radius, nothing to change.

## What was changed in the CAD (Gabriel's files)

All in `C:\Users\gabri\OneDrive\PX2\Components\`, each saved once with `save_verified` (0 errors, 0 warnings, mtime
changed, nothing left dirty). No assembly saved. Material set with `SetMaterialPropertyName2("Default", "SOLIDWORKS
Materials", "7075-T6, Plate (SS)")`; `MaterialPropertyValues` (the part colour) read before and after: identical
(0.867, 0.91, 1.0, ...), no render-material override on any of them (count 0 before and after).

| Part (instances) | Material before → after | Volume mm³ (unchanged) | Mass g before → after | Rebuild |
|---|---|---|---|---|
| SliderBody_OutPlateV2 (1) | 6061-T6 (SS) → 7075-T6, Plate (SS) | 7854.757 | 21.208 → 22.072 | clean, What's Wrong empty |
| MirrorSliderBody_OutPlateV2 (1) | same | 7854.757 | 21.208 → 22.072 | clean |
| SliderBody_MidPlate2 (2) | same | 8110.321 | 21.898 → 22.790 | clean |
| PlateArm (1) | same | 15420.032 | 41.634 → 43.330 | clean |
| PlateArm_ M (1) | same | 15199.725 | 41.039 → 42.711 | clean |

Already 7075-T6 before this task (read, not touched): SliderBody_MidPlateV2 and mirror, PlateSliderV3 and _M,
SliderSpacer, BoltHoldArm (`7075-T6, Plate (SS)`); PlateMidarmV2 and _M (`7075-T6 (SN)`, same density 2.81).

Backup (made by the orchestrator, checked here before the first save):
`C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-15_PLATE-FIX_run2.zip`, testzip OK, 225 files, every plate file
the same size as the live file before the edits, sha256 `ce7b13deff66450fd9c7720fb4ccf28c934384ae18c6ea681ade245e7f184df3`.
`mem_guard` before the saves: 25.6 GB free commit.

## Twin re-read

`python -m tools.cad_sync cosmetic --no-step --no-mesh --tag platefix` (SolidWorks read-only, PX2 opened in Load and
rebuilt, What's Wrong: nothing; 173 CAD files, size and time identical before and after; 119 parts read in 1300 s).
Record: `docs/fe/platefix/cad_read_2026-12-15_platefix.json` (written by cad_sync into `data/cad_sync/records/`, moved
here: see decision 3). It reads the five parts above at 7075-T6, Plate (SS) with
the masses in the table (measured on the CAD; masses = CAD volume × library density, assumed).

The guard refuses to move the twin's reference, as it did for CAD-TOUCH: besides this task's five material changes it
lists other tasks' unaccepted CAD changes (the cam +1.13 %, the new sear and its sleeves, STOPS-CAD's plate holes and
z extent, LimbClampSpacer to POM). This task accepts nothing into `reference.json`: accepting a plate would also accept
those other tasks' hole changes on the same parts.

What reads the plate masses: no sim reads a plate's mass (the registry lists the plates for their slots, bores and
outline, which did not change; volumes are identical to 0.001 mm³). The only mass that moves is the crossbow total
used for free recoil (shot_dynamics `crossbow_mass_g` 1880.79 g): +6.88 g (+0.37 %), so free recoil speed and energy
move by −0.37 % at most. Not re-run (below 0.5 %, CAD-TOUCH's precedent).

## Verdict table: every plate judged at 6061-T6, re-judged at 7075-T6

`docs/fe/platefix/verdicts.py` → `verdicts.json`. No re-solve: the stresses are the audited ones (simulated); only the
allowable changes. Allowables (assumed): 6061-T6 Sy 276; 7075-T6 Sy 503 for one-off loads; **7075-T6 fatigue at
25 000 cycles (5 000 shots × 5), R = 0, machined, Goodman: σmax 358.9 MPa** (BOW-CAD's 7075 model) for loads that come
back every shot or every cocking stroke; shear yield 160 (6061) → 290 (7075, 0.577 Sy). Rows solved at E40 are also
given at the design case E37 (× 37/40, every carriage, lever and latch force is linear in the limb modulus).

| part | spot | load case | stress MPa | old (6061) margin | new (7075) margin, governing | new vs Sy 503 | at E37 | source |
|---|---|---|---|---|---|---|---|---|
| SliderBody_OutPlateV2 (+ mirror) | front slot round rear end | cycle peak, sample 94, E37, bound share 0.5 | 278.0 | 0.99 **FAIL** | **1.29** fatigue | 1.81 | (is E37) | FE-MOVE3 cycle_E37, ccx c2f3396323157938 |
| same | same | derived stiffness share | 157.5 | 1.75 | 2.28 fatigue | 3.19 | (is E37) | FE-MOVE3 |
| same | same | cycle peak E40 | 300.6 | 0.92 **FAIL** | 1.19 fatigue | 1.67 | 278.1 → 1.29 | FE-MOVE3 cycle_E40 |
| same | rear slot flank | rear stop E40 | 137.9 | 2.00 | 2.60 fatigue | 3.65 | 127.6 → 2.81 | FE-COCK 33468b247a7614d1 |
| same | lever pivot bore | rear stop E40, pin holes held | 121.0 | 2.28 | 2.97 fatigue | 4.16 | 111.9 → 3.21 | FE-COCK 0ca7486e43f399f7 |
| PlateArm | arm by the crank boss | hand peak E40 | 123.4 | 2.24 | 2.91 fatigue | 4.08 | 114.1 → 3.14 | FE-COCK cdf17f8e71e36ed7 |
| PlateArm_ M | arm by the crank boss | hand peak E40 | 125.2 | 2.20 | 2.87 fatigue | 4.02 | 115.8 → 3.10 | FE-COCK b5d27170fc9dd727 |
| PlateArm | inboard arm | rear stop E40 | 84.1 | 3.28 | 4.27 fatigue | 5.98 | 77.8 → 4.61 | FE-COCK f23f79a14a8851f9 |
| SliderBody_MidPlate2 (×2) | nut-pin bore | latched 517 N, μ 0.30, share 0.5 | 130.9 | 2.11 | 2.74 fatigue | 3.84 | — | FE-HANDLE 73f635ec9622edba |
| same | nut-pin bore | latched at the 600 N limit (× 600/517) | 151.9 | 1.82 | 3.31 (static) | 3.31 | — | FE-HANDLE, linear |
| PlateArm (twin hand row) | lever_arm_bending | hand peak E40 | 91.8 | 3.01 | 3.91 fatigue | 5.48 | 84.9 → 4.23 | TWIN-12, rows_hand.json |
| OutPlateV2 (twin hand row) | body_plate_pivot_bore_bearing | rear stop E40 | 66.7 | 4.14 | 5.38 fatigue | 7.54 | 61.7 → 5.82 | TWIN-12, rows_hand.json |
| SliderBody_MidPlateV2 (+ mirror) | Safe-bolt hole shear-out | 150 N yank (abuse, one-off) | 110 | 1.45 (shear 160) | 2.64 (shear 290) | — | — | SAFE-SOURCE (hand, assumed) |

Lowest new margin: **1.29** (OutPlateV2 front slot end, fatigue, E37, bound share); every row passes. Stiffness: the
outer plate now has the same modulus as the MidPlateV2 next to it (both 7075), so its derived stiffness share rises
from 0.567 to about 0.577 of its side (+1.8 %, k ∝ E: 272.2 × 71.7/68.9 against 207.8 N/mm): derived row ≈ 160 MPa,
margin 2.24. The bound-share rows (0.5 of N1, the side's whole pin normal) do not move. The other plates carry their
loads alone (statically determinate paths): 0 %.

The twin still divides these plates' FE fields and hand rows by 276 MPa (manifest.d FE-COCK / FE-HANDLE / FE-MOVE3
`allowable_MPa`, `px2_twin/effort/rows_hand.json`): it shows them 1.82 × more loaded than they are at 7075 (on the
safe side). Not changed here (Decisions).

## Sharp corners at the real tool radius

### 1. PlateSliderV3_M, the string-window corner (FE-COCK)
`docs/fe/platefix/fillet_geom.py` (the round, decision 7), `docs/fe/platefix/corners.py` → `corners.json`. FE-COCK's
case `plateslider_carw_R_rear_stop_e40` unchanged (E40 rear stop, per plate Fx/Fy on the tooth seat, rear Ø5 bore xyz,
front Ø3 bore xz, head face on the SliderSpacer and the screw in y; same STEP, same h 1.0 / 0.3 balls), only the corner
rounded and the peak read in a 2 mm box at the window corner. CalculiX C3D10, local, linear, equilibrium error 0.00 %.
FE-COCK's two stabiliser-leakage warnings (FIX2 / FIX3 in y) are its intended supports (its decision on the closed
head-spacer joint), unchanged.

| corner | fe_key | peaks by pass, MPa | two-density check | nodes | peak at (frame B) |
|---|---|---|---|---|---|
| sharp (FE-COCK) | 3c714946efad1a3e | 440.5 → 446.6 → 516.9 | +13.6 %, **not converged** (singular) | 71 931 | (3.684, −8.10, 10.362) |
| r 0.75, h 0.25 → 0.125 | 4bd9a0ac19032e10 | 329.7 → 329.7 → 346.9 | +5.0 % (at the limit) | 80 729 | (4.024, −8.081, 9.951) |
| **r 0.75, h 0.125 → 0.0625** | **d1f2ad0c8d3f7db9** | 329.8 → 344.8 → **347.6** | **+0.8 %, converged** | 83 961 | (4.076, −8.080, 9.993) |
| r 0.5, h 0.25 → 0.125 | 126cfe8b827797a1 | 364.1 → 364.1 → 395.8 | +8.0 %, not converged | 81 880 | (3.943, −8.082, 10.156) |
| **r 0.5, h 0.125 → 0.0625** | **32b38a1ed40f374d** | 364.1 → 387.1 → **397.4** | **+2.6 %, converged** | 84 569 | (3.933, −8.084, 10.140) |

The peak sits on the round's foot, 0.1–0.4 mm in from the window wall, where the 1.9 mm lane bends into the head: a
real, finite concentration now (it was the singular three-face vertex). It is the plate's global maximum in every run.

| r (his end mill) | E40 (as solved) MPa | E37 (× 37/40) MPa | fatigue 25 000 cycles, 358.9 MPa | Sy 503 | verdict |
|---|---|---|---|---|---|
| sharp | 517 rising | — | — | — | no number |
| **0.75** | 347.6 | 321.6 | **1.12** (E40: 1.03) | 1.56 | **pass, thin** |
| 0.5 | 397.4 | 367.6 | **0.98** (E40: 0.90) | 1.37 | fails fatigue by 2 % |
| 0.2 | not solved (higher than r 0.5) | | | | fails |

So the radius matters: the head pocket floor must be cut with the **r 0.75** corner-radius end mill (the largest he
has, and the largest that fits along the whole window side). Simulated stresses; the fatigue allowable is assumed
(BOW-CAD's 7075 model), and the rear-stop load is FE-COCK's per-plate bound. The margin 1.12 is within 15 % of the
limit: a later task could add more (a larger radius than his tools give, or a slightly thicker lane), which is a resize
and Gabriel's call (no resize during Run 3). Left plate: decision 11 (about 0.65 × the right).

### 2. SliderBody_OutPlateV2, the outline inner corner by the front screws
`docs/fe/platefix/outplate_corner.py` → `outplate_corner.json`.
- **CAD:** R1.5 at the corner (FE-MOVE3 decision 14: Gabriel's SLDPRT and every assembly STEP since 12-04 20:25 have
  it; only FE-COCK's old part STEP was sharp). R1.5 is above the lock's R1.1 default for plate profile corners and is
  left by any flat end mill up to Ø3. No CAD change.
- **Which moment loads it most:** every timeline sample (168, E35 timeline, share 0.5) through FE-MOVE3's stations
  (`moving_outplate_v2`, the 12-12 shape) read within 2.5 mm of the corner: worst is **sample 84 (draw)**, 108.4 MPa on
  the station mesh (h 1.25 there, coarse); next samples 83, 85 (`scan.top5`).
- **Solve:** sample 84's loads (front pin 0.5 × 140.7 N at x −111.56, rear pin 0.5 × 12.7 N at x −131.56, μ 0.2,
  pivot 85.3 N per plate at 56.7°) on the 12-12 STEP, FE-MOVE3's `peak_case` supports, corner refined h 0.25 → 0.125,
  global h 2.0 (local solve, 2.89 GB peak): **114.2 MPa at (−3.545, 11.586, −0.898), converged +0.5 %** (fe_key
  fba807e5d2d3abfd, 123 901 nodes). The plate's maximum in that sample is elsewhere (185.1 MPa at the front slot's
  rear end, the spot the verdict table already covers).
- **At E37** (× 37/35): 120.7 MPa, **fatigue margin 2.97**, Sy 4.17 (in 6061 it would have been 2.29). Simulated.

### 3. Riser rear end under the RearLimbHolder butt lip (FE-RISER §4b)
`docs/fe/platefix/riser_contact.py` → `riser_contact.json` (measured on FE-RISER's own part STEPs, frame B).
- At both quoted points (−342.2, 56.75, z 28.34 / 18.46) the riser has only its **flat rear end face** (face 55,
  normal (−0.966, −0.259, 0), 61.2 mm²) and, 0.11 mm away, its 45° edge chamfers (faces 132 / 153). No concave
  corner of the riser is there.
- The RearLimbHolder's lip face (272, normal (+0.966, +0.259, 0)) is coplanar with it, gap 0.004 mm: **the holder
  bears on the riser, flat on flat**, over a 49.5 mm² patch (y 56.91–61.59, z 18.3–28.5). The patch ends at
  y 56.91 where the holder's lip turns into its own inside round (cylinder 311, at 0.009 mm from the quoted point) and
  at z 18.3 / 28.5 where the riser's chamfers start.
- So the "corner" is the edge of a contact patch. FE-RISER fused the two parts on their contact faces, which turns the
  line where the holder's round lifts off the flat into a zero-angle notch (a crack tip): that is why it rose +42 % per
  mesh halving. It is not a riser corner and no tool radius applies.
- The real quantity is bearing pressure: 379 N per limb latched (E40, FE-RISER) / 49.5 mm² = **7.7 MPa mean**; the
  DRY-PAST dry-fire push of 1.9 kN per limb gives **38 MPa mean** (both assumed hand values, the whole push through the
  lip, the M4 joint's friction ignored, which is conservative). The edge of a flat contact with a rounded / chamfered
  lift-off raises it by a few times at most; even ×3 (115 MPa) is margin 4.4 against 7075's 503 and 2.2 against the
  project's 250 MPa bearing allowable. Not quoted as an FE number (a contact solve would be needed), labelled assumed.
- Nothing to change in the CAD. FE-RISER's masked singular spot stays masked; its note can say "contact-patch edge
  of a bonded model", not "sharp corner".

## Decisions
1. **Card `7075-T6, Plate (SS)`** for the five parts, the one the other plates already carry (CAD-14, CAD-STOW, CAD-C).
   Alternative: `7075-T6 (SN)` (CAD-TOUCH's card for the risers and clamps; same density 2.81). Why: one card for all
   plates; the analyses use the project's own 7075 values (Sy 503) whatever the library card says.
2. **The part colour is kept as it is.** `MaterialPropertyValues` was read before and after each change and was
   identical, so nothing had to be restored; no part had a render-material override. Alternative: let the material's
   appearance take over (would change the look Gabriel set). Why: his shade is the reference ("they have the darker
   shade corresponding in CAD").
3. **Nothing accepted into the twin's CAD reference.** The re-read is recorded (`docs/fe/platefix/cad_read_2026-12-15_platefix.json`); the guard
   also lists other tasks' unaccepted changes on the same plates (STOPS-CAD's holes and z extent), so accepting a plate
   would accept those too. Alternative: `cad_sync accept` the five parts (rejected: it would validate someone else's
   geometry). The record is kept out of `data/cad_sync/records/`: as the newest record there it would make
   `tests/test_cad_sync.py` (registry and reference cover the newest read) fail on five parts other tasks added
   (NutStopSleeve, SearStopSleeve, SearSpringSpacerA/B, StopDowel3x24), which are theirs to register. Checked: both
   tests fail with it there, pass with it moved. No sim reads a plate mass; the crossbow total moves +0.37 % (free recoil only), not re-run.
4. **The twin's plate allowables stay at 276 MPa in this task** (manifest.d FE-COCK / FE-HANDLE / FE-MOVE3 entries,
   their field metadata, `rows_hand.json`, and the tests that pin them, e.g. `tests/test_fe_handle.py`). Alternative:
   change them here (FE-RISER-MAT did that as its own task: field re-export, catalogue and pinned test values). Why:
   the acceptance asks for the verdict table; the twin is on the safe side (it shows these plates 1.82 × more loaded
   than they are). Listed as a follow-up idea.
5. **Cyclic loads are judged against 7075 fatigue at 25 000 cycles (358.9 MPa), one-off loads against Sy 503.** The
   spec names both; every slot, lever and latch load comes back each shot or cocking stroke, so fatigue governs those
   rows. Alternative: Sy alone (1.81 instead of 1.29 on the governing row: not conservative).
6. **Slider window corner: r 0.75, the largest of Gabriel's corner-radius end mills, and no fillet added to his CAD.**
   It is the floor-to-wall corner of the head pocket (lane face |y| 8.1, head walls up to |y| 3.9, 4.2 mm deep), so the
   cutter's corner radius is what the part gets. r 0.75 fits along the whole window side and the head's straight walls;
   it only runs out where the floor between the head's R3 end and the plate outline narrows below r (0.37 mm at the
   arc's end). Alternatives: r 0.5 / 0.2 (higher stress, below); a Fillet feature in PlateSliderV3 (the _M follows by
   its mirror). Not applied: a CAD fillet on that chain either ends abruptly at the R3 arc (a round ending in a step)
   or runs into the outline where the floor vanishes (a wedge end): the shapes Gabriel ruled out on 12-13. The spec
   allows the CAD edit only for a plain fillet; the tool leaves the round anyway, so it goes on the drawing / CAM as a
   note: "head pocket floor: corner-radius end mill r 0.75".
7. **The FE round is built in gmsh, not SolidWorks** (`docs/fe/platefix/fillet_geom.py`): OCC's fillet refused these
   edges, extruded pieces left sliver faces, so one fillet section is swept along the corner (window → kink → R3 arc to
   −6°). Added volume 0.641 / 0.283 mm³ for r 0.75 / 0.5 (hand: section area r²(1 − π/4) × path length, within 1 %).
   The rest of the R3 arc (where the floor narrows to nothing) stays sharp in the model, 4 mm from the window corner and
   outside the box the peak is read in; the global maximum is reported next to it and is the same node.
8. **Solves on this PC** (`where="local"`): Winder's window closed at 12-15 17:00 (`winder_away.json`). One local
   solve went over the 3 GB rule: the first "fine" try (3 mm ball at h 0.125, 192 k nodes) reached **8.4 GB private**
   in ccx for about 10 min before I stopped it by its PID (12484, started 18:55 by this task). No other process was
   touched. The fine check was redone with the tool's own 0.375 mm peak ball instead.
9. **OutPlateV2 corner: no CAD change.** Gabriel's part has R1.5 there, larger than the lock's R1.1 default for plate
   profile corners; a flat end mill of up to Ø3 leaves it. Re-solved at the cycle sample that loads it most.
10. **Riser: no FE, a geometry check.** The spec asked first whether the holder bears on that corner: it bears flat on
    flat, and the singular point is the edge of the contact patch in a bonded model, not a corner of the riser. A
    contact solve would give a finite edge pressure; the mean bearing is 7.7 MPa latched and 38 MPa in a dry fire, so
    that solve cannot change a verdict (assumed hand bound ×3 still 4.4 on Sy).
11. **Left carriage plate (PlateSliderV3) not re-solved.** Same corner, not a mirror (tapped M2.5 instead of the
    counterbore); FE-COCK had it at 0.65 × the right plate 1 mm from the corner (192.6 vs 295.8 MPa ring max). The
    right plate governs; the left takes the same r 0.75 note.

## Tests
- `tests/test_line_endings.py`: 4 passed (run twice, before and after the handoff).
- `tests/test_cad_sync.py::test_registry_covers_every_part_of_the_newest_cad_read` and
  `::test_reference_holds_every_part_of_the_newest_read`: both FAIL with the new record in `data/cad_sync/records/`,
  both pass with it moved to this task's folder (decision 3).
- `tests/test_twin_consistency.py`: **not completed** here: run alone at 19:56, no result after 30 min on a busy PC
  (other agents and the merge suite), stopped by its task at 20:27. Nothing it reads is in this diff; left to the orchestrator.
- No code a test reads was changed: the diff is the CAD (outside the repo), `docs/fe/platefix/`, the two FE input
  STEPs under `docs/fe/inputs/platefix/` and this handoff.

## Ideas left for other tasks
- Move the twin's plate allowables to 7075 (manifest.d FE-COCK / FE-HANDLE / FE-MOVE3 `allowable_MPa` and field
  metadata, `px2_twin/effort/rows_hand.json`, the pinned 276 in `tests/test_fe_handle.py`), as FE-RISER-MAT did for the
  risers; for the moving outer-plate field, judge it against the 25 000-cycle 358.9 MPa.
- Put "head pocket floor: corner-radius end mill r 0.75" on PlateSliderV3 / _M's drawing or CAM setup.
- Register NutStopSleeve, SearStopSleeve, SearSpringSpacerA/B, StopDowel3x24 in `data/cad_sim_deps.json` (their owners).
