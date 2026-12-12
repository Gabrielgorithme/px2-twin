# CAD-SYNC2 handoff: the cad_sync refusal backlog, classified (phase 1)

**Status: phase 1 stopped at `needs_human`.** `data/cad_sync/reference.json` is untouched (sha256 checked before and
after every run). The CAD is untouched: no SolidWorks document was saved. Only STEP copies of three parts went to
`scratch/` (`SaveAs3` with the Copy option).

## Why there is no fresh export record

`python -m tools.cad_sync cosmetic --no-mesh` stopped at its own safety check: **26 documents have been open in
SolidWorks with unsaved changes since 12-11 17:03** (PX2, A. Arm, A. Slider, A. Handles, A. Riser, A. Cam, MirrorA.
Cam, A. Strings, HandleLeft/Right, RiserLeft/Right, Front/RearLimbHolder, RiserClamp, LimbCushion, Bolt_B250, 25mm
Limb and fasteners). The tool never saves, so it asks for them to be closed or for `--discard-open`. I judged them to
be leftovers from an earlier CAD session: the lock files date from 12-11 17:03, the CAD on disk is what the audited
tasks saved, and the orchestrator backed it up at 05:25 (`_backups/PX2_backup_2026-12-12_CAD-SYNC2_run2.zip`).
The session's permission guard blocked `--discard-open` as a destructive action, so I did not retry it.

So the classification below uses CAD-GAB3's session-4 record (`2026-12-11_sync_s4.json`, 111 parts, read 12-11
13:42, copied to `scratch/rec/`, git-ignored), plus direct read-only reads of single parts. What changed in the CAD
after that record:
- **BOLT-VANES / BOLT-NOCK** (12-11): `Bolt_B250` and `BoltFletch` inserted in Load. They are now in the registry
  (`Bolt_B250` with `also: BoltFletch`), so the guard reports them as new, not as refused.
- **LIMB-CROWN2** (12-12): `TopCylLimbRetainer`, `BottomCylLimbRetainer` and `CylLimbRetainerStock` saved with the
  new crown. LIMB-CROWN2 passed its audit, so its accept is `--by LIMB-CROWN2` on the fresh record.

## Classification of every refusal (s4 record against reference.json)

| part(s) | guard line | class | evidence (values read) | verdict |
|---|---|---|---|---|
| LoadCableP_ext, LoadCableM_ext, LoadPrimaryString_ext | mass −34.6 / −34.7 % | cosmetic | registry `no_sim_use`: drawn FROM the sims (STR-MODEL-CAD sized cords Ø2.673); the twin draws strings from the sims | accept |
| FrontSpacer | mass 1.507 → 1.229 g (−18.5 %) | cosmetic | registry `no_sim_use` (no model); CAD-GAB2 item 7: inset flush, same bolt holes, same R5.8 inner; CAD-STOW stow sweep clears it by ≥ 0.5148 mm | accept |
| ArmSpacer, PlateArm / `PlateArm_ M`, PlateSliderV3 / _M | placement moved 0.0001–0.0007 mm, rotation 4.5e-6–6.6e-6 rad | cosmetic | translation ≤ 0.0007 mm and rotation × 120 mm ≤ 0.0008 mm, both under drift's 0.01 mm; the guard refuses on its 1e-6 rad rotation test alone; bores unchanged | accept |
| M4x14 (8 instances) | rotation 2.02e-3 rad, moved 0.0000 mm | cosmetic | the rotation is about the screw's own axis: the part z axis (the screw axis, cylinders r 2.0 / 3.5 along z) keeps dot 1.000000009 with its old direction; position unchanged. A screw turned on its axis: CAD-GAB2B's stack and TIP-PIN read nothing new | accept |
| SearNeedle (9 instances in A. Slider) | each moved 0.1137–0.1288 mm | cosmetic | the 9 needles turned as a ring about the roller axle: ring centre B (−201.8643, 0, 0.6511) and radius 1.500 mm identical before and after (to 1e-4 mm), mass 0.029 g unchanged. The sear pivot (drift `sear_pivot`) is the ring centre | accept |
| TriggerReleaseBlock | material 90MnCrV8 → 7075-T6, 0.305 → 0.111 g | re-validated (TRIG-NOBLOCK, audited 12-10) | same profile, so the pull and safety geometry are unchanged; contact 906 MPa < 1162 MPa shakedown at 600 N (`assumed` model); block mass enters no sim | accept `--by TRIG-NOBLOCK` |
| SliderBody_MidPlateV2 + mirror | material 6061-T6 → 7075-T6, 34.783 → 35.656 g | re-validated (CAD-STOW, audited 12-06) | no cylinder, box or position finding: slots and plate levels unchanged; CAD-STOW: stow bridge SF 3.61 (E40), abuse 2.62, fatigue 2.158 in 7075 | accept `--by CAD-STOW` |
| 3x27 Dowel | mass 1.830 → 1.470 g; r 3.0 cylinder gone (2 → 1) | re-validated (CAD-GAB3, TWIN-12's row) | the remaining cylinder is the Ø3 shank r 1.5 on the same axis; the lost r 3.0 was the modelled E-clip. TWIN-12's row uses Ø3 simply supported over 27 mm: k = 0.9007 MPa/N unchanged, dowel row u = 0.447 at the E40 rear stop (581 / 1300 MPa) | accept `--by CAD-GAB3` |
| 2x10 Dowel, BoltHoldArm, BoltHoldBracket, BoltHoldSpring | new, not in the registry | registry gap filled | registered as `BoltHoldArm` (also Bracket, Spring, 2x10 Dowel): BOLT-G retention (foot 1.54 N, lift 5.25 mm, push 3.1 N) and BOLT-VANES' 2.133 mm fletch gap read them; drawn by CAD-E to BOLT-G | accept `--by CAD-E` (reference entry) |
| DIN6799_EClip_2mm, M2x4 SetScrew | new, not in the registry | registry gap filled | `no_sim_use`: standard hold hardware, no sizing row | accept |
| Bolt_B250, BoltFletch (after s4) | new | registry gap filled | registered (bolt seat, fletch gaps, fletch 0.690 g PLA) | accept `--by BOLT-VANES` |
| LimbClampSpacer + mirror | material 6061 → PLA, 1.696 → 0.779 g | re-validated, **with one open check** | auto recipe `tip_mass`, record-only: tip assembly 71.27 → 69.44 g per side, inside the shot model's 55–70 g band (assumed 63 g): **PASS**. Its TO DO line stays: no model checks a PLA spacer under the M4 clamp preload (≈ 60 MPa at a usual 3.7 kN M4 8.8 preload vs PLA ≈ 50 MPa, both `assumed`) | accept `--by CAD-GAB2` for the twin; preload check = new task (ideas) |
| BoltGuide | mass 9.339 → 8.498 g (−9.0 %) | re-validated by CAD-E, **one gap** | CAD-E drew BOLT-G option R, clearances read in CAD: Load string +0.402 mm, Preload +0.300, mid-shot +0.237 (Ø3) (`cad_read`/`simulated`); BOLT-VANES: fletch gap 1.716 mm. But the s4 volume is 3147.4 mm³ and CAD-E recorded 3062.3 mm³ (+85 mm³, origin not found in the docs) | re-read on the fresh record; if the volume is still 3147, re-measure the string clearance on the new mesh before accepting `--by CAD-E` |
| TopCylLimbRetainer (and Bottom on the fresh read) | mass −2.21 % (s4), changed again 12-12 | re-validated (LIMB-CROWN2, audited 12-12) | LIMB-CROWN2: compression face ≤ 0.70 % at full draw, worst −0.695 %, drawn in CAD | accept `--by LIMB-CROWN2` on the fresh record |
| PlateMidarmV2 / _M | mass −4.27 / −4.45 %; M3 tie hole moved (38.44, 2.57) → (37.07, 4.22), 2.14 mm; placement 0.0003 mm | re-validated (section scan, this task) | TWIN-12 shank f +0.71 / +0.79 %; drift's bores, L and levels unchanged (section below) | accept `--by CAD-SYNC2-midarm-scan` |
| **Tensioner** | mass 44.249 → 43.690 g (−1.26 %) | **re-validation FAILS** | Gabriel's 12-04 reshape. `Tensioner.SLDPRT` has not been saved since 12-04 19:54. Today's copy reads 43.690 g, 15548.158 mm³: the same part CAD-SYNC ran on 12-05/06. Its `sim Tensioner` (TENS-ROOT2 FE, L0–L2): root peaks 580–623 MPa, **margin 0.81–0.87**, +31–36 % per mesh halving (not converging) at one sharp edge B(−217.67, 10.5, 17.99). That is where a new ~1 mm chamfer crosses the take-up-leg root fillet. CAD-A3's shape: 445 MPa, margin 1.13, converged (docs/handoffs/CAD-SYNC.md, docs/cad/CAD-SYNC/fe_summary.json) | **needs_human** (no recorded decision since 12-06) |

The Tensioner FE was started on today's STEP copy and stopped by me after the identity check above: an 80-min
repeat of a run on the same geometry would buy nothing.

## Midarm reliefs (PlateMidarmV2 pair): TWIN-12's shank row re-run

TWIN-12's `midarm_shank` row is `σ = C/n · max_s (1/A + |e| c / I)` over stations normal to the crank→rear pin
line. I re-ran that scan with one method on both shapes:
- **before:** the 12-07 twin mesh, mapped into the part frame with the reference placement (bounding boxes agree to
  0.02 mm);
- **after:** STEP copies of today's parts (volumes 7775.004 / 7575.706 mm³, as CAD-GAB3 recorded).

Script: `docs/cad/CAD-SYNC2/midarm_old2.py`. Numbers: `docs/cad/CAD-SYNC2/midarm_before_after.json` (simulated,
geometry from CAD).

| plate | worst f before (1/mm²) | after | change | least area before → after (mm²) |
|---|---|---|---|---|
| PlateMidarmV2 | 0.3141 at s 105.25 | 0.3164 at s 105.35 | **+0.71 %** | 38.49 → 34.30 at s 120.6 (the reshaped lobe under the rear eye; f there 0.068) |
| PlateMidarmV2_M | 0.3139 at s 105.15 | 0.3164 at s 105.35 | **+0.79 %** | 36.06 → 25.91 at s 33 (the moved M3 counterbored tie hole; f there 0.118) |

- On the same old geometry, my absolute f is 1.89 × TWIN-12's 0.1663. TWIN-12 scanned the 11-30 slab outline;
  this scan runs on the full mesh. So I use only the ratio.
- With the ratio, TWIN-12's E40 rear-stop row goes u 0.1066 → **0.107** (margin 9.3).
- Bound case, if my absolute f were the right one: u = 0.1066 × 0.3164 / 0.1663 = **0.203**, margin 4.9.
- Either way the shank passes by a wide margin. The rear-eye rows are unaffected: the eye ring is uncut, smallest
  loaded wall 2.20 mm (CAD-GAB3 3.1).
- Drift keys are unaffected:
  - `midarm_L` (D14): no dims finding.
  - `midarm_attach_offset` and `midarm_rear_bore_d`: they read the rear bore r 2.55 at (−54.916, 3.4556), unchanged.
  - Plate levels: z −0.95…5.5, unchanged.
  - The hole that moved, (38.44, 2.57) → (37.07, 4.22), is the M3 tie screw between the plates. No sim reads it.
- **Verdict: re-validated, PASS.**

## Accept commands for the coordinator (phase 1 → phase 2)

Run them on the **fresh** record once SolidWorks can export, e.g. `--record data/cad_sync/records/<date>_sync.json`.
Do not run them on the s4 record: it predates BOLT-VANES and LIMB-CROWN2.

```
python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext LoadPrimaryString_ext FrontSpacer DIN6799_EClip_2mm "M2x4 SetScrew" --by CAD-SYNC2-cosmetic
python -m tools.cad_sync accept ArmSpacer PlateArm PlateSliderV3 M4x14 SearNeedle --by CAD-SYNC2-placement
python -m tools.cad_sync accept TriggerReleaseBlock --by TRIG-NOBLOCK
python -m tools.cad_sync accept SliderBody_MidPlateV2 --by CAD-STOW
python -m tools.cad_sync accept "3x27 Dowel" --by CAD-GAB3
python -m tools.cad_sync accept BoltHoldArm --by CAD-E
python -m tools.cad_sync accept Bolt_B250 --by BOLT-VANES
python -m tools.cad_sync accept LimbClampSpacer --by CAD-GAB2
python -m tools.cad_sync accept TopCylLimbRetainer BottomCylLimbRetainer --by LIMB-CROWN2
python -m tools.cad_sync accept PlateMidarmV2 --by CAD-SYNC2-midarm-scan
```
Reasons, one line each:
1. Cosmetic: no sim reads them (strings drawn from the sims, FrontSpacer with no model, standard hold hardware).
2. Placement noise: ≤ 0.0008 mm, a screw spun on its axis, a needle ring turned on its own axle.
3. Steel to 7075 block, re-validated by TRIG-NOBLOCK (audited).
4. MidPlateV2 pair in 7075, slots unchanged, re-validated by CAD-STOW (audited).
5. Plain ISO 8734 pin, same Ø3 shank: TWIN-12's crank pin row unchanged (u 0.447).
6. CAD-E's bolt hold, designed and checked by BOLT-G.
7. Bolt and fletch drawn by BOLT-VANES/BOLT-NOCK (audited).
8. PLA spacer: tip mass PASS (69.44 g in 55–70 g); the preload check is a separate open item.
9. Retainer crown re-validated by LIMB-CROWN2 (audited).
10. Midarm reliefs: TWIN-12's shank scan +0.7 % (u 0.107 at E40), drift keys unchanged (section above).

**Not on the list:** BoltGuide (re-measure the string clearance on the fresh read, see the table) and the
**Tensioner** (FAIL: Gabriel decides).

## Decisions

1. **Classified on CAD-GAB3's 12-11 record, not a fresh export.** The fresh export needs the 26 unsaved SolidWorks
   documents dropped (`--discard-open`), and the permission guard refused that. Other options: save them (never
   allowed: they are not this task's edits), or wait. Kept: the s4 record covers every refusal except the post-12-11
   BOLT-VANES and LIMB-CROWN2 parts, which both have audited re-validations. The Tensioner and midarm parts were
   re-read directly: STEP copies from the open, unmodified part documents, volumes equal to the record.
2. **Tensioner not re-run.** The part is byte-for-byte the one CAD-SYNC failed: same SLDPRT save time (12-04
   19:54) and the same volume to 0.001 mm³. The FAIL stands. Fixing the chamfer is Gabriel's call: it is his part,
   and CAD-SYNC's coordinator note of 12-06 02:10 already reserved it for him.
3. **Registry entries for the bolt hold and bolt as `needs a task`, not `no_sim_use`.** BOLT-G's retention numbers
   and BOLT-VANES' gaps read their geometry. Alternative `no_sim_use`: rejected, because it would let a reshaped
   arm through the guard unchecked. The E-clip and set screw are `no_sim_use`, like the other standard fasteners.
4. **Placement-noise refusals called cosmetic from the read values,** not by changing the guard's 1e-6 rad
   rotation test (no threshold changes).
5. **Accept commands are grouped by reason, and they name product names**, so a registry `also` group does not
   pull in a part that should stay out. Example: `TriggerReleaseBlock` alone, not `TriggerLeft`.

## Next steps (phase 2, after the coordinator's unblock note)

1. Close the 26 open SolidWorks documents without saving, or allow `--discard-open`. Then run
   `python -m tools.cad_sync cosmetic --no-mesh --discard-open --tag sync`. That writes
   `data/cad_sync/records/<date>_sync.json` and a new STEP. The registry is complete for every part of the s4 read
   plus `Bolt_B250` / `BoltFletch`: check with `python -m tools.cad_sync registry`.
2. On the fresh record: confirm that only the lines above refuse (plus the new retainer crown). Re-check the
   BoltGuide volume (3147.4 vs CAD-E's 3062.3 mm³) and its string clearance on the new mesh.
3. Coordinator: run the accept commands above, with `--record` set to the fresh record.
4. Tensioner: per Gabriel's choice (decision card).
   - (a) He fixes the root chamfer: re-run `sim Tensioner` (about 80 min, 3 GB).
   - (b) He reverts to CAD-A3: re-export.
   Until then the guard keeps refusing the Tensioner, and the mesh set cannot be updated without it.
5. `python -m tools.cad_sync cosmetic --record <fresh record>`: mesh set, part map, viewer. Then the twin checks by
   numbers: left cam tilt, cables in the knob grooves, midarm and handle reliefs, release block 7075 in `parts.json`.
   Then commit the record and the set.

Scratch, git-ignored, reusable:
- `scratch/rec/2026-12-11_sync_s4.json` (CAD-GAB3's s4 read);
- `scratch/Tensioner_2026-12-12.step`, `scratch/PlateMidarmV2*_2026-12-12.step` (read-only copies of today's
  parts).
