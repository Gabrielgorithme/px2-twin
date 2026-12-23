# Audit KNOB-M6X20-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T10:34:44+01:00, branch `run2/KNOB-M6X20-CAD`.

Both screws read back as M6x20 with 5.0 mm in the nut, and I found nothing that blocks the merge.

- **Read-back in SolidWorks:** both screws in `A. Handles` and PX2 span z 2.5 to 22.5 mm, and both nuts span 3.9 to 8.9 mm. That gives 5.0 mm in the nut and the tip 1.4 mm below it. What's Wrong is empty, no mate errors show, and no M6x16 countersunk is left. `A. Handles` has 64 mates, one of them suppressed; the builder's comparison with the backup shows no mate changed.
- **Files changed:** I compared the backup zip with the live folder. Of its 230 files, only `A. Handles.SLDASM` differs. Its before and after hashes match the change log, and so does the new screw file's hash.
- **Gap to the Tensioner:** its underside is at z 10.4 and the added length starts at z 6.5, which gives 3.9 mm by hand, the same as reported.
- **Gap to moving parts:** carriage and arm parts at this height stay within about |y| 21.7 in the builder's read, and the screw starts at |y| 34.6. The bowstring runs at z 24.1 to 26.8, above the screw head.
- **Branch scope:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no test was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Next CAD-RESYNC: accept 'M6x16 Countersunk' (removed) and 'M6x20 Countersunk' (new) with the command in docs/handoffs/KNOB-M6X20-CAD.md. Until then the twin's CAD reference still shows the M6x16 at the CableKnob."},
    {"severity": "follow_up", "text": "Before the next SolidWorks task: PX2, A. Handles and the scratch copies are still open in SolidWorks and flagged unsaved. Close them WITHOUT saving; the files on disk are correct (A. Handles 7ca3d73b...). A later 'save all' would write unintended changes into his CAD."},
    {"severity": "info", "text": "One of the 64 mates in A. Handles (Coincident13) is suppressed. The builder's comparison with the backup reports no mate changed, so 'all 64 mates intact' means unchanged, not all active."},
    {"severity": "info", "text": "Limbs and cables were checked only in the Load and Preload poses, as the handoff says. The added length has 12 mm to the cable, and the bowstring at z 24.1-26.8 runs above the screw head, so this decides nothing."}
  ],
  "summary": "Read both screws back in the open SolidWorks documents (z 2.5-22.5, nut 3.9-8.9, so 5.0 mm in the nut and tip 1.4 mm below; no rebuild errors), and compared the backup zip with the live CAD: only A. Handles.SLDASM differs, plus the new screw file, with hashes as logged.\nThe 3.9 mm Tensioner gap checks by hand and moving parts stay clear of the knob slot; no test or protected file was touched. PASS with two housekeeping follow-ups."
}
```
