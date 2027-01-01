# Audit TENS-TIP-CONFIG #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T13:53:38+01:00, branch `run2/TENS-TIP-CONFIG`.

The task passes: I found no blockers, and both new tips and today's bar check out on my own read of the saved part. PX2 was already open in SolidWorks with unsaved changes and the bar on `Tip B Fusion`. I left that document alone and worked from a renamed scratch copy.

- **Part:** the saved file opens as `Default` with 212 faces, 28 001.814 mm3 and 78.685 g. `Tip B clean` is 20 611.589 mm3 and 57.92 g, and `Tip B Fusion` is 17 228.869 mm3 and 48.41 g. Each is one body with 0 faults and 0 rebuild errors.
- **Mounting features:** the knob holes, screw seats and mount holes sit at the same coordinates in all three configurations.
- **Backup:** the zip test passes. The only CAD file that differs from the one on disk is `Tensioner.SLDPRT`, with the recorded earlier hash.
- **On the bow:** I recompared the builder's recorded rows for Load and Preload, handle down and folded; I did not repeat the swap. There are 0 errors, no new overlap, and the largest move is 0.00001 mm.
- **Twin:** only hashes were re-stamped, and `cad_stale` exits 0.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "During the audit, PX2 was open in SolidWorks with unsaved changes (A. Handles too) and the bar on 'Tip B Fusion'. If the bow is saved like that, PX2 / A. Handles will hold a tip whose strength is unchecked. Before the next CAD task, resync or export, read the bar's ReferencedConfiguration in A. Handles and PX2, and set it to 'Default' (or ask Gabriel), so no mesh, mass or outline is taken from a trial tip."},
    {"severity": "follow_up", "text": "If 'Tip B clean' is chosen, check its gap to screw M3x8-1 (0.50 mm, against 1.52 today) and to the moving trigger parts over the firing cycle. Sear-1 goes from 4.97 to 4.85 mm and NutV2-1 from 10.14 to 9.49 mm. The gaps were read only in the drawn Load and Preload states."},
    {"severity": "info", "text": "check.json is a condensed form of what check.py writes: it has largest_move_mm and errors instead of places, wrong and handles_wrong. The condensing step is not in the committed script, so the zero-move figure cannot be recomputed from the committed files."},
    {"severity": "info", "text": "The sketch_quality, edit_test and patch_audit results are in CHANGE_LOG.md, and the handoff points to them. The first edit_test miss (Sleeve_D) and the one patch_audit 'yes' row are both explained and follow from the method the spec asked for."}
  ],
  "summary": "On a renamed copy of the saved Tensioner I re-read all three configurations: Default active and unchanged at 212 faces / 28001.814 mm3 / 78.685 g, both new tips one body with 0 faults and 0 errors, knob and mount holes in the same places. The backup zip tests good and only Tensioner differs from disk; the builder's recorded bow rows show no new overlap and no moved part (swap not repeated, his PX2 was open with unsaved changes); twin edits are hash-only and cad_stale exits 0. Pass with notes."
}
```
