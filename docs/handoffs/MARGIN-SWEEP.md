# MARGIN-SWEEP handoff

## Plain summary

Nine checks sit at 90 % or more of their limit at the 190 gr design bolt (`docs/margin_sweep/REPORT.md`,
chart `docs/margin_sweep/summary.png`). **None of them has a CHEAP fix**: no single fillet, chamfer or <= 1 mm local
thickening on one part helps without touching an interface. So `docs/margin_sweep/proposed_tasks.json` is an empty
list, and nothing goes to the queue.
- **Two INVOLVED fixes for Gabriel**, one card (`docs/cards/MARGIN-SWEEP_involved.png`):
  1. **Cam floor end** (the most loaded corner of the cam, next to the string track). Fatigue u 0.94 at the 190 gr
     shot (simulated), and the string clearance there is also close (1.03 mm vs 1.0 mm, u 0.97). A bigger step radius
     (R0.2 -> R0.5) would take it to about u 0.64 (estimate), but it costs about 0.24 mm of string clearance (estimate),
     so the floor end has to be re-shaped as FE-1212's option A (a ramped floor end). That is a cam CAD + Winder FE
     study, not a fillet.
  2. **Cam bearing.** The bought SKF HK0608 is at u 1.00 of its static rating at the shot (axle 1728.6 N, simulated;
     C0 1730 N). The Koyo HK0608 already "wanted" on the shopping list gives u 0.89. Same part size, no design change.
- **Three sear-stop rows are SEAR-MARGIN's**: stop energy ratio u 0.95, spring cocking balance u 0.92 (1.01 at the
  worst corner), lug gap to the nut sweep u 0.92. That task is already re-shaping the stop. No second task on the Sear.
- **Two limb rows are design points**: limb strain u 0.95-0.99, compression under the crown u 0.90. Only a thinner limb
  or a shorter draw lowers them, and both cost stored energy. No geometry fix proposed.
- His CAD is untouched: the SHA-256 inventory of 204 CAD files is identical before and after. Every kept row's part
  hash matches the hash recorded when its number was made, and `python -m px2_twin.cad_stale` reports nothing stale.
  The Tensioner's FE rows were on an older shape; TENSIONER-FIELD replaced them on 12-22 (REPORT.md, "Tensioner rows
  re-solved").

## How the numbers were made

- **Effort rows:** the twin's own p2_sized cycle at 190 gr and the dry fire at EA 222.5 kN, effort block, max over the
  cycle (`scratch/ms/run_twin.py`, not committed; about 40 s). Today's 190 gr loads are Ts 1348.7, Tp 615.5, axle
  1728.6 N (simulated). They are lower than BOLT-190's 1404.3 / 639.0 / 1799.6 N because LIMB-TWIN's root model came in
  after BOLT-190. Both are named in the report.
- **Cam:** FE-1212 trial 13's converged spot table (Ts 1404 N basis), scaled by 0.9606, against BOW-CAD's 358.9 MPa at
  25 000 cycles (the rule of bolt_190 F1). Note: bolt_190 F1 calls its spot the "H1 boss root", but its value
  (352.8 MPa) is the part max, which is at the floor-end R0.2 step. The H1 root R0.5 itself is 0.895.
- **Inventory:** `scratch/ms/inv.py` (hashes of `*.SLDPRT/SLDASM/SLDDRW` under `OneDrive\PX2`, `_archive` and
  `_backups` left out), before and after: `cmp` identical.

## Decisions

1. **No CHEAP fix is proposed; proposed_tasks.json = [].** Each candidate failed a CHEAP condition. Cam floor end:
   string-track interface and a tool change. Bearing: a bought part. Sear lug gap: SEAR-MARGIN is re-shaping that
   lug right now. Limbs: the energy goal. The alternative was to propose the lug edge break as a task after
   SEAR-MARGIN. Rejected: its gain depends on which corner sweeps closest, which only SEAR-MARGIN's new lug will fix,
   and a guessed number is not a re-check.
2. **Today's twin loads are used, not BOLT-190's.** The rule is "newest source at the design case". The older, 4 %
   higher numbers are kept beside them in the report.
3. **The cam spots are scaled by the cable-load ratio (0.9606), not the primary ratio (0.944).** Taking the larger
   ratio is the conservative choice when it is not known which string drives the spot.
4. **For a gap, u = minimum / actual gap.** This is the spec's required-over-actual form. Gaps with no stated minimum
   above zero (nock tab 0.31 mm, nut string 0.02 mm upper band) have no u and are not counted.
5. **The limb rows are design points, not INVOLVED fixes on the card.** Moving them changes stored energy, which is
   Gabriel's goal under DESIGN_LOCK 0. The 0.77 % rule is set and the limb was sized to it on purpose (STR-03 pick).
   They are listed, so he sees them.
6. **The read-back used recorded hashes, not a SolidWorks session.** DESIGN_LOCK allows it ("or a recorded CAD hash
   that still matches"). Every kept part's hash matched, so there was nothing to re-read.

## Open for Gabriel

Coordinator 12-20 04:40: the sweep is accepted as is (no CHEAP fix, `proposed_tasks.json` = []). The coordinator asks
Gabriel this question directly, outside this task. No CAD and no shopping-list change was made here.

Picture: `docs/cards/MARGIN-SWEEP_involved.png` (before/after for each fix, margins written on it).

**Plain:** Two spots on the crossbow sit right at their limit at the 190 gr shot, and neither can be fixed with a
small fillet. (1) The cam's most loaded corner, where the floor of the string track ends, is at 94 % of its fatigue
limit (simulated), and the string passes it with only 1.03 mm clearance where 1.0 mm is the minimum. (2) The cam's
needle bearing (SKF HK0608) is loaded to 100 % of its static rating at the shot (simulated).

**Question:** (1) Should the cam floor end be re-shaped (a ramped floor end, FE-1212's option A) as part of the cam
study already queued (CAM-H1-OVAL), or kept as it is? (2) Should the Koyo HK0608, same size, replace the SKF one?

**Options:**
- (a) Re-shape the cam floor end in the queued cam study (CAD + Winder FE): about u 0.64 after (estimate), string
  clearance re-checked in that study; and buy the Koyo HK0608: u 0.89 (simulated load / catalogue rating).
- (b) Keep the cam as it is (u 0.945 fatigue, clearance u 0.97) and only switch the bearing to Koyo.
- (c) Keep both as they are: both stay at their limit, no margin left for a heavier shot or load error.

**Recommendation:** (a): the bearing swap is free (same size, already on the list as "wanted"), and the cam is
being re-worked anyway, so the floor end costs little to add to that study.
