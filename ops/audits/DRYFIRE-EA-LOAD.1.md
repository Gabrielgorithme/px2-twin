# Audit DRYFIRE-EA-LOAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T23:16:51+01:00, branch `run2/DRYFIRE-EA-LOAD`.

The dry-fire loads, the stiffening factor and the past-brace repair all hold up, so this passes with notes. I made no commit on the branch.

- **Repair:** the past-brace poses now start on the family's brace within 6e-10 mm, with 36 limb points on both sides. On the old build, the JSON shows DRY-LOADS' EA 222.5 row reproduced within 4e-6.
- **Loads:** the four required rows, and the recorded facts taken from them, match `ea_load.json`. Step and half step agree within 0.005 %, and no run leaves the solved poses.
- **Hand energy check (E 37):** the cord energy at the true peak, both sides, comes to about 9.0 J at EA 222.5 and 10.0 J at EA 1200. Both sit below the 16.3 J shot energy and vary little with EA, as they should.
- **Factor:**
  - Zhou's Table 1 gives the SK75 values quoted.
  - I read Russell's Fig. 8d myself: about 115 GPa at 1e-3 1/s and 131 GPa from 0.1 1/s up, so 1.14.
  - Zhou's power-law fit reached me only through an extracted summary, and I did not open sources S3 and S4.
- **E 35 label:** p2_sized loads at E 35, and TENSIONER-RESOLVE's `loads.py` ran it with no override. The correction to its E37 label is right.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "TENSIONER-FILLET-REJUDGE: use this task's true-peak cable loads (E 37: Ts 3005 / 3245 / 3481 N at EA 222.5 / 272 / 312.8), not TENSIONER-RESOLVE's scaled 2798 / 3117 N. At 3481 N the root 0.6 mm from the sharp edge is at u 0.95 against 460 MPa, over the 0.85 target, and the edge itself is higher."},
    {"severity": "follow_up", "text": "Once Gabriel picks the dry-fire load case (G3), re-judge the cam posts, CableKnob, limb/tip clamp, axle and riser mount (M4 screws) at the new true-peak loads. They are 4 to 9 % above the values used so far, and this task re-judged only the Tensioner."},
    {"severity": "follow_up", "text": "TENSIONER-RESOLVE's 190 gr shot load, Ts 1348.7 N, has the same wrong label: docs/tens_resolve/loads.py ran p2_sized at its preset E 35, not E 37. Recompute it at E 37 before using it for Tensioner fatigue. The crossing loads rise about 2 % from E 35 to E 37, so the wing's u 0.433 barely moves, but the root's fatigue margin should use the right load."},
    {"severity": "info", "text": "docs/dryfire/dry_loads_study.py, stop_study.py and stop_study2.py still pass cad.limb.free_length_mm (182) to fields_past_brace. On today's p2_sized (crown_tpu) it must be limb_frame_cad's 212, as the new docstring says; nothing enforces it."},
    {"severity": "info", "text": "Audit coverage of the factor: S2 Table 1 and S1 Fig. 8d were checked at the source. S2's Table 2 fit was seen only through an extracted summary, and S3 and S4 were not opened. The nominal 1.15 also stands on S1 alone (1.14)."}
  ],
  "summary": "Checked the diff, all JSON rows against the table and facts, S1/S2 at the source, the E35 label, Tensioner u values, and a hand energy balance (cord 9 to 10 J at peak against 16.3 J available).\nThe past-brace repair, four load rows and factor 1.15 (1.04-1.25) hold and meet the acceptance line: pass with notes, no commit made."
}
```
