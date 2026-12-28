# Audit FRONT-SAFE #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T03:22:28+01:00, branch `run2/FRONT-SAFE`.

Both round 1 blockers are fixed, and nothing in the changes since then blocks the merge. The one real gap is that the M4 screw still has no clean two-mesh check, so that solve must be read before the M4 parts are cut.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Before cap_edit.py or cap_clamp_edit.py is applied or the M4 parts are cut, read the queued finer-mesh solve CS_477ef26671a3ae3d (m4:0.10:5295:4750:h1.7). At audit time its cache folder held only the .inp and mesh, no .frd. The existing finer mesh (0.78) was tightened to 4591 N, not 5209 N, so it hides a difference: at equal clamp force its pull (about 5700 N) with its higher bending (244 against 198 MPa) gives about 915 MPa, u about 0.83, by my hand estimate. That is still under yield and the 0.85 target, but with little room. If the solve lands above 0.85, revisit torque or shape."},
    {"severity": "follow_up", "text": "Add CAP-SCREWS to the queue: the handoff and both cap edit scripts wait for it, but no task or spec of that name exists on main or on this branch. Until Gabriel answers on the heads standing 4 mm out, today's M3x8 caps stay over yield in a dry fire (u 1.14 in 12.9, thread u 1.00), which breaks real limit row 28 ('One accidental dry fire: no yield, no fracture'). The task should also carry the M3x8 to M4x10 swap in 'A. Cam' and 'MirrorA. Cam', which has no script, and make BOW-EDITS-CAD depend on it."},
    {"severity": "info", "text": "The cushion fact's 1.38 mm in a dry fire covers solved instants only. For the instants the root model did not solve, cushion_gap.json gives a bound of 0.95 mm in a dry fire and 0.69 mm in a shot with one-piece clamps. The handoff table says so, the fact does not. No contact either way, and the screw is being removed."},
    {"severity": "info", "text": "The M3 figure is one mesh density although u is above 0.6. The conclusion does not depend on it: round 1's hand model gave 1.10 to 1.28, the c22 variant gives 1.15, and the decision is already to replace the screw."}
  ],
  "summary": "Checked both round 1 blockers: pull and bending now come from one contact solve, the combined u is in cap_joint.json, the 12.9 and 10.9 wording is corrected in the order lists, and an M4x10 fix is sized with edit scripts ready (never run in SolidWorks, as stated). By hand: cap force balance closes within 2 N for M3 and M4, and bending stress, thread share and M4 fatigue reproduce; no protected files or tests changed against main. Verdict: pass with notes; the M4 second mesh and the missing CAP-SCREWS task must be closed before the caps are cut."
}
```
