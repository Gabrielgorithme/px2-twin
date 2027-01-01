# Audit SCREW-HEADS-CAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T19:59:56+01:00, branch `run2/SCREW-HEADS-CAD`.

The sunk screw heads are right in Gabriel's CAD and the lists match, so this passes with notes. I checked his saved files directly and left them unsaved and unchanged.

- **Files:** all 15 changed or new files match the recorded hashes. The backup zip tests good with 264 files. Since this task, only the two handle side woods differ as well. They were saved at 19:38, after this task's commit and the KNURL-REAL backup.
- **Heads and pins:** heads and pins sit at 0.00 from their surface and cushion studs at -0.05. The body screw's tip is 0.10 under. This holds in both configurations.
- **Rebuild:** PX2 shows no messages, either as opened or after a rebuild.
- **Body plate edge:** hole to edge measures 3.70 mm and the countersink radius is 3.10 mm, which leaves 0.60 mm of metal.
- **Thread overlaps:** my hand sums give 29.3 mm³ for the M4 and 9.72 mm³ for the M3, the same as the builder's.
- **Not re-run:** I did not repeat the whole-bow clash check, the key-reach check or the strength solves.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Next CAD resync: the twin still shows the old holders, riser front holes, outer body plates and screw heads. Register the three new screw files (M3x10 Countersunk, M3x25 Countersunk, M4x10 LowHead) and re-read the meshes and rows of the changed parts, so later studies do not use the old geometry."},
    {"severity": "follow_up", "text": "Before cutting the front limb holders and countersinking the left outer body plate, measure the first bought M3 countersunk screws (head diameter, height, socket depth). Head sizes are assumed catalogue values. By the handoff a tall head could stand 0.16 mm out at the front holder and 0.26 mm at the body, and filing that off also shortens the 2 mm hex socket. Check that the key still grips at 1.5 and 1.0 N.m."},
    {"severity": "info", "text": "Strength figures (front holder u 0.73, rear 0.72 and 0.67, body edge 0.61 by hand) are carried over from SCREW-HEADS and were not solved again, as the handoff says. The saved geometry matches the sizes they were made for."},
    {"severity": "info", "text": "keys.py checks the key's path on the twin's earlier meshes with the old screws and the handle folded, not on the new CAD. The screw axes did not move and the heads are lower, so the conclusion stands."},
    {"severity": "info", "text": "riser_asm.py and slider_asm.py load asm_lib.py from the hard-coded path C:/PX2work/wt2/w2, so a replay from another worktree would need that path changed."},
    {"severity": "info", "text": "sketch_quality read again: the new sketches and the rear holder's two are editable and meet the agent standard. Sketch2 and Sketch9 are fully defined and editable but keep some old default names, as the handoff says. The handoff gives sketch_quality, edit_test and patch_audit as prose, not as a table."}
  ],
  "summary": "Read his saved CAD in SolidWorks without saving: 15 file hashes, backup zip, volumes, hole and countersink sizes, head, pin and stud levels in both configurations, 0 rebuild messages, body edge 3.70 mm with 0.60 left; hand check of thread overlaps and list totals agrees.\nClash, key-reach and strength results were reviewed from the builder's records, not re-run. PASS-WITH-NOTES, no blockers."
}
```
