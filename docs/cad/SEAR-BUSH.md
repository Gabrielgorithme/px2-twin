# SEAR-BUSH: CAD change log (2026-12-16, session 2; twin re-read session 3)

The sear roller becomes a stock DIN 179 A 4 x 7 x 8 drill bush cut once to 6.0, on nine Ø1 x 5.8 needles as bought and
a Ø2 x 10.3 axle. The sear's cheeks are now the fork, and the trigger halves get the roller pocket regenerated for the
Ø7 bush. Applied in Gabriel's SolidWorks. Spec: run2/specs/SEAR-BUSH.md. Study and gates: docs/handoffs/SEAR-BUSH.md.
Record: data/cad_snapshots/2026-12-16_SEAR-BUSH.json.

**Backup** (made before the first save): `OneDrive\PX2\_backups\PX2_backup_2026-12-16_SEAR-BUSH_run2_round2.zip`.
It has 226 entries, testzip OK, and holds every file saved here. The new `Fasteners\M2\M2 Washer.SLDPRT` did not exist
before. Zip SHA-256 5a5948c9…a918.

**Frames.** Frame B = PX2. A. Slider: x_A = x_B − 141.3626.
- Sear sketches (u, v): x_B = −195.4327 + v, z_B = 9.5901 − u, at the old sear pose.
- TriggerLeft Sketch1: (X, Y) = M (x_B, z_B) + t at the CAD rest pose, with M = [[0.040735, −0.999170], [−0.999170,
  −0.040735]] and t = (14.789206, −215.463136). This was fitted on 135 points with a 1e-11 mm residual.

| File | Edit | Volume mm³ before → after | Checks |
|---|---|---|---|
| Sear | **Sketch1** (centre plate): the old R2.0 lug becomes construction circle Arc34, the axle at (8.9442, −6.4122) from the pivot. The tail ends in a concave R3.8 (Arc36) about the axle. Arc25 (the Ø2 axle hole in the centre plate) deleted. **Fork slot** feature deleted (ForkSlotSketch kept, unused, fully defined). **CheekSketch** (both cheeks): Line4 deleted, then a tail added: R1.05 corner, R2.0 lug about the axle (the old centre-plate outline), R0.1, R9.4, R0.1, and the Ø2 axle hole at (8.9442, −6.4122); dims D22–D31, fully defined. **Sketch_LobeStep**: D3 4.9099 → 4.571015, D6 1.492994 → 1.197957 (the close-stop trim swept 2.8° further) | 791.939 → 888.776 (6.177 → 6.932 g, 42CrMo4); steps 752.516 (fork gone), 892.504 (cheek tails) | inventory_diff body 0: plane 14 → 12, cylinder 21 → 18, concave R1.000 2 → 0, convex R2.000 2 → 0 (all intended). flat_mill z: 0 FAIL; WARNs R1.05 and R0.75 only. Sketch3 is the pre-existing suppressed sketch (CAD-D2) |
| SearRoller | OD 6 → 7, length 5.0 → 6.0; bore 4 and the R0.3 edges kept (DIN 179 A 4 x 7 x 8 cut to 6.0) | 77.828 → 154.676 | — |
| SearNeedle | length 4.8 → 5.8 (NRA 1 x 5.8 as bought) | 3.7699 → 4.555 | ×9 in A. Slider |
| SearRollerAxle | length 7.0 → 10.3 (rough cut from Ø2 dowel stock) | 21.9911 → 32.358 | — |
| M2 Washer (new) | ID 2.2, OD 5.0, 0.3 thick, Alloy Steel | 4.75 | ×2: side keepers between the bush and the cheeks |
| TriggerLeft | **Sketch1, the roller pocket**: Arc37 R0.357, Arc38 R1.1, Arc39 R3.343, Arc40 R3.406, Arc41 R3.336, Line14, Arc42 R11.779, Arc43 R1.1, Arc44 R3.343 and Arc45 R0.1 deleted. Line13 shortened 0.414 → 0.094. New Arc60 R3.821816, Arc61 R3.813225, Arc62 R10.770674 and Arc63 R3.792944, centres dimensioned from the sketch origin. Arc64 and Arc65: R1.1 tool corners where Arc61/Arc62 and Arc62/Arc63 meet at 2.9° and 4.0° inside kinks. The R5 top arc (Arc59) now starts at the new corner. sketch_define added 11 dims; fully defined | 3475.531 → 3444.882 | inventory_diff: plane 29 → 28, cylinder 61 → 58, the R3.336/3.343/3.406 pocket faces and the convex R0.357/R11.779 gone, convex R0.100 4 → 3 (all intended). flat_mill z: 0 FAIL, the 5 WARNs as before |
| TriggerRight | derived from TriggerLeft (Stock feature): follows | 3383.294 → 3352.645 | same diff; 0 FAIL |
| A. Slider | Concentric61 (axle) and Concentric62 (roller) re-pointed from the deleted centre-plate hole to the −y cheek hole, alignment 1 → 0. M2 Washer-1/-2 added, each concentric with the axle and coincident (anti-aligned) with a cheek's inner face. **Poses:** Parallel20 (sear at the old pose) deleted, Angle18 (anti-aligned) **2.7908°**: the rigid latch with the Ø7 bush, roller on the block at B(−198.8864, 0.084), axle at B(−202.2728, 0.9687). Angle3 (nut) 0.749 → 2.4793°. Angle4 (trigger) 1.5346 → 2.3346° (rest −0.80°). Angle15/16 (safety-stop bushes) flipped to the other branch and set to **22.8°** (offset 22.8° below the rear), bolt axis at B(−223.0811, 6.4225). Set by touch, below | — | 0 mate errors, What's Wrong empty; re-saved after PX2's rebuild (its own rebuild moves nothing) |
| PX2 | rebuilt in Load and Preload, saved; again after the bush angle | — | What's Wrong empty in both. Moved: the sear, nut and trigger groups by the poses above, the slider carriage by 0.44 µm (re-solve), then the bushes and bolt (bolt 0.0119 mm), the nine needles 0.869 mm (free roll about the axle) and fastener spins in A. Handles and A. Cam (0 mm) |

**Trigger rest against the safety-stop bolt.** The rest is where the trigger first touches the bolt. Overlap volume at
trigger −0.800° 0, −0.805° 0, −0.810° 0.00034, −0.820° 0.00186 and −0.830° 0.00404 mm³. V^(2/3) is linear in the angle,
so first contact is at −0.805°: a 0.005° gap at the −0.80° pose and no overlap. 26.22° bushes gave −0.909° and 21.9°
gave −0.778°. TRIG-HW's formula 1.585·sin β asks 30.3° for −0.80°, so the CAD's slot, bolt and trigger nose sit about
0.03 mm off that formula. The bench sets the bush by the trigger, not by a mark (see the handoff).

**The pocket.** Its four arcs are fitted to the TRIG-FIX generator's regenerated trigger outline for the design
(`st_roller_clear`: every roller pose over sear −42…2° × trigger 0…16° that does not touch the block, + 0.3). The
outline is `profiles_rel_B.trigger` of `docs/sear_bush/searbush_asbuilt_spec.json`, at the rest −0.80°. Each arc's
radius is set so that the CAD cut contains the twin's cut.
- Frame B centres: R3.82182 at (−202.27249, 0.99408); R3.81322 at (−202.57142, 1.21812); R10.77067 at
  (−216.30892, 6.10328); R3.79294 at (−201.78431, 5.07231).
- Deviation from the twin's outline: 0.0099 mm at most, at the rigid, 331, 517 and 600 N specs alike. The largest
  deviation is the twin's R0.25 edge break where the line meets the pocket, left sharp here.
- Roller-to-pocket clearance: 0.296 at the latch pose and 0.306 at the close stop (2D, CAD poses).
- It replaces SEAR-BEARING §5.3's planned "outline of od7_spec.json", which was for B2.

**STEP** (after the last save): Sear, SearRoller, SearNeedle, SearRollerAxle, M2 Washer, TriggerLeft and TriggerRight,
one `.step` each, in `OneDrive\PX2\STEP`. Assembly STEP `PX2_2026-12-16.STEP` by cad_sync in session 3 (below).

**Interference** (IInterferenceDetectionMgr on the 51 components of the trigger area, coincidence not counted):
- **First check, cocked pose, before the pocket:** SearRoller against TriggerLeft and TriggerRight, 7.4833 mm³ each,
  at x −205.8…−201.4, z −2.5…3.4. Their pocket was made for the Ø6 tire. After the pocket: **none**.
- **Pre-existing or designed at the cocked pose:**
  - TriggerLeft vs M3x6-1, 8.10 mm³ (screw thread in the tap drill);
  - StopDowel3x24-1 vs SearStopSleeve-1, 3.87 (the TPU sleeve on its dowel);
  - Sear vs SearSpring, 0.10 (leg S1 preload, STOPS-CAD's "always" 0.09-0.92);
  - Sear vs 3x10 Dowel-1, 0.002 (nose dowel in its hole).
- **New, open:** DetentWire-1 vs EccentricBush-1, 0.312 + 0.044 mm³, and vs SafetyStopBolt-1, 0.038 (it was a designed
  0.10), at the final 22.8° bushes.
  - Cause: the bushes are turned 22.8° for the −0.80° rest, and the wire leg at z 8.35 crosses the bush rim.
  - Bush-1 at its nominal 0°: nothing. At 6.2°: 0.0001 mm³. At 16.2°: 0.189 mm³. At 21.9°: 0.300 + 0.042. At 26.22°:
    0.351 + 0.054.
  - The rim notch therefore clears the wire only within about ±6° of nominal. TRIG-HW's ±90° range and TRIG-HOLD's 12°
    have the same conflict. See the handoff.
- **Close stop:** first contact between +4.70° (nothing) and +4.75° (0.0006 mm³). Design: +4.768°.
- **Opening stop:** first contact between −33.9° (nothing) and −34.0° (0.18 mm³). Spec: −33.9 ± 0.5.
- **Fired, sear −34° / trigger +20.51°:** no sear–trigger contact.
  - The trigger meets the safety-stop bolt (0.55 mm³ at the 22.8° bushes). The overtravel stop moved with the bushes:
    +19.80° nothing, +20.00° 0.054 mm³, first contact about +19.86°. It was past 20.51° at the nominal bush angle and
    is still above the pocket sweep's 16°.
  - The plunger "in" the bolt (10.3 mm³) is the plunger compressed in its bore: it is locked to the trigger in the CAD.
- **Static release combinations:** sear 0…−34° with the trigger held at +3.4° or at rest put the roller through the
  steel block (5.7-26 mm³). Those poses cannot be reached: past the break the roller drives the trigger forward on the
  release arc. The coupled release path is the twin's 2D check, and the CAD pocket reproduces its outline to 0.010 mm.

**Twin re-read (session 3, 2026-12-16).** Session 2 could not run it: after PX2's rebuild, 13 documents of untouched
parts were flagged modified (rebuild re-solves), and it was not allowed to discard them. Gabriel agreed on 12-16 to
close them without saving and restart SolidWorks. At this session's start SolidWorks had been restarted (11:19, no
document open), so nothing was saved: the only SolidWorks files written on 12-16 are the nine this task saved (Sear,
SearRoller, SearNeedle, SearRollerAxle, M2 Washer, TriggerLeft, TriggerRight, A. Slider, PX2; file times 09:33-10:47).
The backup for this session, `PX2_backup_2026-12-16_SEAR-BUSH_run2_round4.zip`, has 357 entries, testzip OK, and holds
those nine files as saved.
- `python -m tools.cad_sync cosmetic --tag searbush --no-mesh`: PX2 opened from disk in Load and rebuilt, What's Wrong
  empty; 120 parts (241 instances) read in 22 min; assembly STEP `OneDrive\PX2\STEP\PX2_2026-12-16.STEP` (17.7 MB,
  sha256 da874823…); the 175 CAD files had the same size and time before and after.
- Record: `audit_out/sear_bush/2026-12-16_searbush.json` (git-ignored, log beside it). It is not left in
  `data/cad_sync/records/`: as the newest record there it would fail `tests/test_cad_sync.py` (its new parts, such as
  the M2 Washer and STOPS-CAD's, are not in the reference), as for STOPS-CAD.
- **Geometry against the latch spec** (`docs/sear_bush/reread_check.py` → `reread_check.json`, all 19 checks match):
  the sear's Ø2 axle bore turned back to the reference pose sits at B(−201.8449, 0.6459), 0.0001 mm from the spec; the
  sear is saved at 2.7908° (Angle18); roller radii 2.0 / 3.5 and length 6.0; axle Ø2 × 10.3 on the bore's axis; nine
  needles 5.8 long; two washers; every saved part's volume equals this log's; sear, trigger and nut pivots on the
  spec's. The record holds full bores only, so the trigger pocket's arcs are not in it (checked in the CAD above).
- **Guard: refuse, as expected.** Against STOPS-CAD's read of 12-15 (`audit_out/sear_bush/guard_vs_stopscad.log`)
  this task changed: the Sear (+12.2 % mass, axle bore moved, pose 2.79°), SearRoller, SearNeedle, SearRollerAxle, the
  sear's nose dowel (3x10 Dowel-1 in A. Slider, which moves with the sear; the guard files it under TIP-PIN's limb-tip
  pins by part name), NutV2 (Angle3), the trigger group turned 0.80° (rest), both EccentricBush (22.8°) and the
  SafetyStopBolt (0.093 mm), and the new M2 Washer (no sim use). The plate and arm material changes, M2x10,
  StopPin2x24, the TriggerBlockDowel mass and the A. Cam M4x14 spins come from other tasks. The reference is not
  accepted here (handoff, Decision 18).
