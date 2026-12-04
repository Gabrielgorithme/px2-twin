# Audit TWIN-1C #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T10:24:18+01:00, branch `run2/TWIN-1C`.

**Verdict: PASS-WITH-NOTES.** I found no C1 defect; all three acceptance lines are met.

**What I checked**
- **The CAD record holds together.** Volume 6170.655 mm³ × 2.81 g/cm³ gives 17.3395 g. The inertia about the axle, from the inertia about the CoM plus m·r², comes to 6556.9 g·mm². Applying the Load transform to the part-frame CoM gives the frame-B CoM in the record (−58.822, …). The LeftCam rotation is a plain turn about z (z row (0,0,1), φ 174.609°), with no flip. So using the part-frame CoM xy directly as the model's `cam_com_local` is valid. CAD-A also says it drew cam D in the LeftCam part frame, which is STR-14's cam frame. MirrorLeftCam agrees to about 1 ppm.
- **The model uses the inertia correctly.** `masses.py` treats `cam_I_axle` as the inertia about the axle and subtracts m·|c|² to get the inertia about the CoM. The override hands it the about-origin value 6556.9, which is the right input. `tip_assembly_total` is the CAD-01 total minus the old cam plus cam D, so the rest of A. Cam is unchanged.
- **Every number in the handoff reproduces.** I ran `p2_pick_strbal` and `p2_pick` myself. Bolt speeds, dry-fire nock speed, Tp/Ts/axle/clamp peaks and E_shot 15.068 J all match the tables. Hand check: 154 gr is 9.979 g, and ½·m·v² at 50.315 m/s is 12.632 J, as reported.
- **The STR-03/BAL-04 tests are intact.** They now run on `p2_pick_strbal`, with the thresholds `REL_STATIC` and `REL_SHOT` unchanged. Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and the CAD-01 export is untouched.
- **SolidWorks was only read.** `LeftCam.SLDPRT` and `MirrorLeftCam.SLDPRT` were last saved at 03:24, before this task's spec was written at 04:45. Nothing was saved, so a backup zip and change log don't apply.

**Notes, none blocking**
1. Two load peaks moved but are missing from the handoff. `limb_end_peak_N` rises 1654 → 1740 N in dry fire (+5.2 %) and 1309 → 1353 N at 154 gr (+3.4 %). `cam_load_peak_N` rises 2335 → 2384 N (+2.1 %). Nothing established is sized on the limb-end peak, so no margin changes, but the acceptance asks for "loads".
2. The Tensioner's EA 361 kN and the EA-band "largest EA" figures were not recomputed, although dry-fire Ts rises 2.85 %. The handoff says so; a later task should redo them.
3. TWIN-4's `docs/twin/hand_rows.py` reads `p2_pick`, so its outputs now sit on cam D. Any committed effort tables still show the frozen-cam values. The handoff estimates the cam-post u at 1.029 → 1.033 in dry fire.
4. Decision 2 has a stated side effect: `shot_energy`'s BAL-02 rows stay on the frozen cam. That makes `shot_dynamics_vs_energy_balance` compare two different cams (1.54 % against a 5 % limit). This is acceptable, but it's worth closing when shot_energy gets mass overrides.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff section 2 omits two shot loads that move: limb_end_peak_N dry fire 1654 -> 1740 N (+5.2 %), 154 gr 1309 -> 1353 N (+3.4 %); cam_load_peak_N dry 2335 -> 2384 N (+2.1 %). No established sizing uses limb_end_peak, so no margin changes; add them for completeness.",
    "Tensioner EA 361 kN and the EA-band 'largest EA' values were not recomputed although dry-fire Ts rises 2.85 % (the handoff says so): a follow-up should redo them on p2_pick.",
    "docs/twin/hand_rows.py (TWIN-4 effort rows) reads p2_pick, so its outputs move to cam D; any committed effort tables still show the frozen-cam values (handoff estimates cam_post_root u 1.029 -> 1.033 in dry fire).",
    "Decision 2 seam: shot_energy's BAL-02 rows stay on the frozen cam, so shot_dynamics_vs_energy_balance compares two cams (1.54 % vs 5 %). Acceptable; close it when shot_energy gets mass overrides.",
    "SolidWorks: read-only. LeftCam/MirrorLeftCam.SLDPRT last saved 03:24, before the TWIN-1C spec (04:45), so no save was made; backup zip and change log do not apply."
  ],
  "summary": "Checked the cam record by hand (volume x density, parallel axis, Load transform -> frame-B CoM, no z flip so part frame = model cam frame, as CAD-A states); traced the overrides through masses.py; re-ran p2_pick_strbal and p2_pick and every speed, load and E_shot in the handoff reproduces; strbal tests keep their thresholds; no protected path touched. PASS-WITH-NOTES: two unreported load peaks (limb_end +5.2 %, cam_load +2.1 %) and the stated not-recomputed follow-ups, none of which moves a margin or verdict."
}
```
