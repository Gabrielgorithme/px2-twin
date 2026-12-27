# Audit HANDLE-GRIP #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T10:07:21+01:00, branch `run2/HANDLE-GRIP`.

Both round 1 blockers are fixed, and I found no new C1 defect.

- **Support error:** I rebuilt the nodal forces from the cached displacements of the final solves. The lip now carries 852 to 853 N per half, against 863 N in the statics, and the moment at A0 is 0.
- **External force balance:** I summed pins A0 and B0, the key's front hold and the lip by hand. They match the applied (-187.9, -68.4) N per half.
- **Governing number:** the raw stress fields give 358 / 360 MPa for the tongue on two meshes, and 362 / 358 MPa with the final key. That is u 0.79, under 0.85.
- **Hand check on the tongue:** nominal bending plus direct stress in the stem is about 180 MPa. With a concentration factor of about 2 at the R1.2 root, that is consistent with about 360 MPa.
- **Old values:** the old 330 MPa, u 0.72 is gone from DESIGN.md, the handoff and P44, except where it is described as superseded.
- **Tests and protected files:** no protected file changed and no check was weakened. The three `tools/fe` tests I ran passed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Key's second bar, top round (R120 along, R30 sideways): its whole effect is about 0.05 mm of height, the same size as the mill's error. The solved flat top reached 409 MPa in the bones and 437 MPa in the key (u 0.95, still rising with the mesh). In the CAD and machining task, put the crown on the key's drawing as a checked feature (highest at |y| 5.9, about 0.05 mm lower beside the bones' inner face), and check it with marking blue in the slot before first use."},
    {"severity": "follow_up", "text": "Option 6's own tongue_down and lock_folded results (docs/handles/fold/option6/fe.json and DESIGN.md) used the same wrong supports, as this handoff says. Mark them not valid in option 6's own files, so no later task quotes them."},
    {"severity": "info", "text": "The 43.6 % 'equilibrium deviation' warning on tongue_down is a reporting effect. Forces rebuilt from the displacements balance: A0 (-239, -385), B0 (250, -377), key front (-58, 13) and lip (235, 819) N add up to the applied load of (-188, -68) N per half."},
    {"severity": "info", "text": "P44 says '362 MPa (simulated, two meshes)'. The two-mesh pair is 358 / 360 MPa with the R120 key; 362 MPa is the final key at one tongue density, and its spot-refined run gives 358. No effect on the margin."}
  ],
  "summary": "Rebuilt the nodal forces and read the raw stress fields of the final solves: lip 852 N per half against 863 in the statics, A0 moment 0, external forces balance, tongue 358-362 MPa u 0.79, key 265/253 and bones 261/261 MPa. A hand bending estimate of the tongue agrees.\nBoth round 1 blockers are fixed, DESIGN.md, handoff and P44 are corrected, no check was weakened and no protected file touched: pass with notes."
}
```
