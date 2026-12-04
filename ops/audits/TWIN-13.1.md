# Audit TWIN-13 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T16:26:01+01:00, branch `run2/TWIN-13`.

The verdict on `run2/TWIN-13` is **PASS-WITH-NOTES**: nothing found would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked myself**
- **Protected paths:** the branch changes 15 files and none is under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **STEP file:** `OneDrive\PX2\STEP\PX2_2026-12-04.STEP` exists. Its sha256 (`52f4360a…a418e`) matches the one in the mesh manifest.
- **Pipeline and part map:** the served mesh copy is in sync. Re-running the part map in check mode gives "up to date" for both meshes: the 2026-12-04 one (with `--build p2_pick` and the committed cam faces) and the 2026-11-15 one. So the new rows and the changed rear-pin rule leave the old mesh's poses unchanged, and that set stays selectable.
- **Hand check of the main result:** I re-ran the `p2_pick` simulation. At full draw (140.99 mm) the draw-force sim puts the cam axle at (−65.0811, 84.9657). That is 0.006 mm from the mesh axle (−65.0865, 84.963). The handoff reports 0.033 mm, taken from a different frame of the viewer's data. Both are far inside the 1.0 mm limit.
- **Frame check:** the mesh axle is 0.0001 mm from the axle measured in SolidWorks, against an unchanged 0.05 mm tolerance. The check was not loosened.
- **File sizes:** the largest committed file is `px2.glb` at 7.8 MB, under the 50 MB limit.

**Builder's decisions**
- **Trigger left static:** its 1.566 mm residual is over the 0.5 mm tolerance. The acceptance allows this ("or listed with the reason") and the tolerance was not raised.
- **Viewer index default:** keeping the default on the 2026-11-15 set is the option that disturbs the least.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance asks for zero rebuild errors; the export went ahead with one: LoadPrimaryString^PX2-1, a string sweep that was already failing before this task and that the coordinator assigned to CAD-A3. Its only effect is that the primary string tube borrows the cable diameter measured in the mesh (2.993 mm), and that is labelled in the map. CAD-STR has since rebuilt the strings as external parts, so the how-to's re-run after CAD-A3 / CAD-Z should give a clean rebuild.",
    "Independent pose check: the p2_pick draw_force sim at full draw (140.99 mm) puts the cam axle at (-65.0811, 84.9657). That is 0.006 mm from the mesh axle. The handoff's 0.033 mm comes from the viewer's contract frame, which is a different sample. Both are far inside the 1.0 mm limit.",
    "Trigger static (residual 1.566 mm against the unchanged 0.5 mm tolerance) is listed with its reason, as the acceptance allows. The sim trigger profile (p2_pick_latch_spec) and the CAD-D3/D5 halves need reconciling before the trigger can be animated. The ?build=p2_pick anim self-test reports pass=false on rigid_parts 9 < 10. This is disclosed and not under pytest.",
    "Static-trigger finger arrow (decision 8): drawn on the blade at its CAD pose. The sim and CAD pivots agree within 0.003 mm, so this is right for display. The force value is unchanged and the label says the trigger is not animated.",
    "The how-to's step 2 uses CloseAllDocuments(True), which throws away unsaved SolidWorks work. This run threw away about 100 in-memory dirty documents left by an earlier session. Files on disk are unchanged per the before/after listing, and the how-to says to ask Gabriel first. It would be worth stating that more prominently.",
    "No backup zip, change log or snapshot apply: the task is a read-only export. The CAD file sizes and mtimes are identical before and after; the folder mtimes moved because of SolidWorks lock files. Both are recorded in the handoff. I could not re-check SolidWorks itself: CAD-STR has since changed the assembly.",
    "The 'Previous round' box of this round-1 prompt held leftover audit text; I ignored it."
  ],
  "summary": "Checked the diff (no protected paths); recomputed the STEP sha256 (matches); re-ran --check-mirror and twin_partmap --check on both meshes (up to date); re-ran p2_pick to hand-check the full-draw axle (0.006 to 0.033 mm against the 1.0 mm limit); confirmed all files are under 50 MB. PASS-WITH-NOTES: the only rebuild error is the known string sweep scoped to CAD-A3, and the trigger stays static with its reason."
}
```
