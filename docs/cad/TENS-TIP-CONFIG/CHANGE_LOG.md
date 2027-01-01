# TENS-TIP-CONFIG change log: two more configurations of the cable bar (Tensioner), 2027-01-01

Approval: Gabriel, 1 January 2027, "Make both in cad in sw and have a config to swap temporarily".
Backup: `OneDrive/PX2/_backups/PX2_backup_2027-01-01_PLATE-TRIM-CAD_run2_round2.zip`. Zip test passed; its 239 CAD files equalled his CAD on disk just before the edit.
Rehearsed on a full copy of the CAD, then the same `edit.py` run once on his file, with the same volumes.

| File | Before | After |
|---|---|---|
| `Components/Tensioner.SLDPRT` | b31c12b51b85 | 417cdd8490d8 |

Every other CAD file kept its hash. No assembly was saved and no mate was touched.

## Tree
His features stay first, in the same order and state. New, after them, all suppressed in `Default`:

| Feature | Works in | What |
|---|---|---|
| `Sketch_KeepOld`, `Cut_KeepOld` | both new | keeps of his metal the mount with its holes, and a 15.2 mm round sleeve at each knob hole: every face a mate holds |
| `Import_Tip_B_clean`, `Join_Tip_B_clean` | `Tip B clean` | imported solid `clean_full.step`, joined to his metal |
| `Import_Tip_B_Fusion`, `Join_Tip_B_Fusion` | `Tip B Fusion` | imported solid `fusion_full.step`, joined the same way |

SolidWorks also added its configuration comments folder.

Checks run on the rehearsal copy:
- `sketch_quality`, `Sketch_KeepOld`: fully defined, editable yes, agent standard yes, 10 named dimensions, none odd.
- `edit_test`, first set: **not ok**, because `Sleeve_D` 15.2 -> 15.4 moved no shape (the imported metal already fills there). `Mount_X` and `Nose_X` were ok. Second set ok: `Mount_X` 24.5 -> 24.3, `Bridge_X` 33 -> 32.8, `Nose_X` 36.6 -> 36.5.
- `patch_audit`: one "yes" row of this task, `Import_Tip_B_clean` fills 95 % of what `Cut_KeepOld` removed. It is the method the spec asks for (his metal kept where mates hold, the rest imported). The five "look" rows are older features.

## The two shapes
- **Clean** (20 612 mm3, 150 faces, 1 body, 0 faults): TENS-TOPO's `swell` drawn again by its own script with true planes and cylinders. Corner points equal the original's within 1e-9 mm. SolidWorks solid against its source: 99 % within 0.016 mm, 0.08 at most.
- **Fusion** (17 229 mm3, 186 faces, 1 body, 0 faults): one smooth spline skin through Fusion's mesh, not a faceted copy. Mesh to solid: median 0.05 mm, 99 % within 0.23, worst 0.38. Solid to mesh: 99 % within 0.32, worst 0.66, at the top rim, where Fusion's mesh is rounded and this solid is sharp. The arm behind is TENS-TOPO's "tie", joined 20.9 mm behind the knob's axis.

## Undo
Put `Tensioner.SLDPRT` back from the zip, or delete the two configurations and the six features.

## Files
`edit.py` (as run), `check.py` / `check.json` (the bow), `readback.json` (today's shape before and after), `record.py` (hashes), `shots.py` / `card.py` (picture), `shape/` (how the two solids were made; a record, run from `scratch/` with TENS-TOPO's files of commit 3ed660dbd).
