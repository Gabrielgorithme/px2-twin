# Audit FIELDS-TODAY #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T16:21:10+01:00, branch `run2/FIELDS-TODAY`.

FIELDS-TODAY passes with notes. The geometry, loads and peaks check out, and no test was weakened.

- **Holder caveat:** the holder's u of 0.81 assumes the M4 joint does not slip in a dry fire, although earlier tasks found that it does. The glued corners also read over yield in this model. The builder disclosed the corners. I put both points in a follow-up.
- **Guard flag, `test_fe_pick`:** the removed assert said the sear must be marked "older shape". The branch now asserts it carries no mark, which is what the task asks for.
- **Guard flag, `test_fe_trig`:** the fixed solve key is now read from today's results. A 5 % two-mesh check on all 22 sear spots and a check on the carried peak were added.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Rear limb holder in a dry fire (docs/fe/fields_today/solve.py, FE-RISER's model): re-judge it with contact and slip at the riser joint instead of a bonded face. The 224 MPa / u 0.81 and the masked corners both rest on the glued joint, but the push is 3920 N against about 2100 N of friction from the three M4 (assumed 0.2 x 3 x 3.5 kN, FE-RISER), and DRYFIRE-REJUDGE says the M4 slip in every dry fire. In the cached solves the two glued-face corners (B about -342, +-61.9, z 30.0 and 16.8) read 368 to 391 MPa against 276 yield, on only 15 to 19 nodes. The two meshes were not refined at those corners, so 'artefact' is plausible but not shown. A contact solve, with the holder bearing on the screw shanks, would settle whether it yields there."},
    {"severity": "info", "text": "The established holder fact (224 MPa, u 0.81) should be read with 'bonded M4 joint assumed, glued-face corners masked'. The handoff and the manifest say so; the one-line fact does not."},
    {"severity": "info", "text": "bore_wall in tools/fe/twin.py is acceptable: opt-in, used by the sear only, limited to 1.0 mm reach and 0.05 mm from the surface, never lowers a value, and records the 246 MPa it lifted from. The picture shows 270.5 MPa at the hole rim, 0.63 mm from where the solve has it."},
    {"severity": "info", "text": "Guard flags checked, neither is a weakening. test_fe_pick now asserts the sear has no accuracy mark, which the task requires. test_fe_trig reads the sear key from today's results and adds a two-mesh check under 5 % on all 22 spots plus a check of the carried peak."},
    {"severity": "info", "text": "The test runs the handoff left open were mostly done in this audit: test_fe_trig 7, test_fe_pick 2, test_fe_riser 13, test_fe_export 97, tools/fe/test_fe.py 57 and test_view_mesh 5, all passed. test_fe_tex.py and test_toy_fe.py were not run here."}
  ],
  "summary": "Checked the STEP volumes against the CAD record (within 0.002 %), the 3920 N load against ledger #28, equilibrium, and the two-mesh changes (holder dry fire +3.0 % / +2.8 %, sear peak -0.1 %, trigger +1.3 %). Read the holder's cached fields directly; the old-load value of 216.7 MPa agrees with DRYFIRE-GAINS' 218.\nThe test edits are justified and the tests the builder left un-run pass, apart from two files not run. Verdict: pass, with one follow-up on the holder's bonded-joint assumption in a dry fire."
}
```
