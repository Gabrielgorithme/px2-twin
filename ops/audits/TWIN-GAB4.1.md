# Audit TWIN-GAB4 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T19:16:44+01:00, branch `run2/TWIN-GAB4`.

I recommend **PASS-WITH-NOTES** for TWIN-GAB4. I found no wrong number, weakened check or unsafe mechanism. There are two small issues: the twin shows the sear as unloaded in 3 latch frames where it is physically loaded, and the perf checks no longer cover the FE view with its mesh. Neither changes a pass/fail.

**What I checked by hand:**
- **Release block allowables (7075-T6).** I redid the fatigue chain and got the same numbers: 255.9 MPa from the Basquin curve, 214.6 MPa after the machined-surface factor (0.838), and 303.4 MPa with SWT, the lower of SWT and Goodman (312.1 MPa). FE-TRIG's 172.6 MPa uses 34 % of the 503 MPa static limit. At 517 N the stress is 148.7 MPa, which uses 49 % of the fatigue limit, and 600 N against the fatigue limit uses 57 %.
- **Limb colour at 0.78 %.** It changes the colour only. The strain of 0.7440 % reads u 0.966 against 0.77 and 0.954 against 0.78. The judged allowable stays 0.77 everywhere (rows file, margin, FE limb fields). The 0.78 factor reaches all 25 limb FE fields.
- **Knob eye.** A 7.479 mm radius with the throat at 14 mm gives a 244.6° wrap and a 55.60 mm loop, which matches the CAD's 55.596 mm. The cam wraps imply about 33 mm radius for the string track and 10.6 mm for the cable track, both plausible. The drawn length is within 0.02 mm of the model, well inside the 0.5 mm limit.
- **Sear before the fix.** The old bug painted the sear at its full 1012 N reference after the shot. The latched value is correct: 0.698 × 0.497 = 0.347.
- **Branch hygiene.** No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. No test or threshold was edited.

**My own probe** (p2_sized, 326 samples, through the twin's FE scaling): after the fix no sample in the draw, catch, launch, after-shot or return phases keeps a non-zero latch value. The probe also found the display gap below.

**Notes (none blocking):**
1. **3-frame sear display gap.** In latch frames 127–129 the nut already holds the string, but the latch simulation doesn't compute the sear forces yet. `cycle_adapters.py` says the sear reaction exists physically there. The fix now shows those frames as unloaded (rest colour), where the old code overstated them at 0.698. The handoff line "before the latch closes the nut is open" and the reason text "sear not holding the nut" are wrong for those frames. It is display only, and the sear's peak over the cycle (0.352) is unaffected.
2. **Perf coverage.** The FE and perf self-check pages now hold the mesh off. Their budgets (including the 1.15 FE on/off frame ratio) therefore measure the FE colours alone, not the FE view people now see by default with the mesh on. `test_view_mesh.py` reports the mesh's frame cost but doesn't assert a limit. No limit was loosened. Watch `test_perf` at merge.
3. **Fallback wait 2 s → 10 s.** This only gives the server more time to answer; the gate itself (exactly one call, match below 1e-6) is unchanged.
4. **Twin block field still judged at 1000 MPa** (the old O1/D2 steel value) though the block is now 7075. Its colour reads u 0.074 instead of 0.146, in the low bands either way. Fixing it needs a re-export and an authorised test edit, and the handoff discloses this.
5. **Cable post 11 mm from the knob.** The twin's cable post sits about 11 mm from the CAD knob the eye is drawn round. The handoff discloses this and lists it in ideas.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Item 4: at p2_sized latch samples 127-129 the string holder is the nut but latch_contact does not evaluate N_ns_N/N_st_N there; the sear/trigger/block fields now show 0 'unloaded', while cycle_adapters.py says the sear reaction exists physically there. The reason text 'sear not holding the nut' and the handoff line 'before the latch closes the nut is open' are wrong for those 3 frames. Display only, no pass/fail effect (cycle peak 0.352 unchanged).",
    "D12: fe_check/perf_check hold the mesh off, so ratio_fe_on_vs_off_max 1.15 no longer covers the FE view as people now see it (mesh on by default), and test_view_mesh reports the mesh frame ratio without asserting it. No limit loosened; watch test_perf at merge.",
    "D15: fallback scale wait 2 s -> 10 s is harness time only; the gate (one call, diff < 1e-6) is unchanged.",
    "D6: the twin's TriggerReleaseBlock field still judges allowable_MPa 1000 (O1/D2) though the block is 7075. The colour u is 0.074 instead of 0.146, low bands either way. Re-export with an authorised test_fe_trig edit later.",
    "Twin cable post (draw_force secondary_post_B) sits about 11 mm from the CAD knob the eye is drawn round. Disclosed and listed in ideas."
  ],
  "summary": "Hand-checked the 7075 fatigue allowable (Basquin/Marin/SWT 303.4, Goodman 312.1) and the 34/49/57 % uses, the 0.77/0.78 limb factor and where it applies (all 25 limb FE fields, checks still on 0.77), the knob eye geometry (244.6 deg, 55.60 mm), and the latch loads per sample in a probe over p2_sized; no test, threshold or locked file changed. PASS-WITH-NOTES: a 3-frame latch display gap and a perf-coverage note, neither changes a pass/fail."
}
```
