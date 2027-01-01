# Audit HANDLE-SKIN-CAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T18:05:39+01:00, branch `run2/HANDLE-SKIN-CAD`.

The skin in Gabriel's saved files matches the approved shape, and I found nothing that would give a wrong part. The misses on the bow piece's bevel and foot round are real, but small and openly reported.

**Files**
- The backup zip tests clean.
- Only the six named files differ from the backup, and their hashes match the change record. `NutV2` is unchanged.
- All six open with 0 messages and one body each, and their volumes match the record.

**Shape, from my own exports of the saved files**
- **Upper woods:** no spot is more than 0.05 mm off the target.
- **Metal strip:** the drawn part has no spot over 0.05 mm. The larger readings all sit on target faces with no material on either side, and the volumes agree within 0.03 mm³.
- **Bow piece:**

| Area | Most off target, mm | Spots over 0.05 mm |
|---|---|---|
| Skin faces | 0.105, at the rim | 0.1 to 0.2 % |
| Bevel | 0.15 | about half |
| Foot round, drawn to target | 0.44 | most |
| Foot round, target to drawn | 0.54 | most |

**Fold, posed in SolidWorks without saving**
- At 6, 34, 62, 91 and 119 degrees there were 0 messages.
- The bow piece touches none of the links, grip halves or left upper wood. Its least gap is 0.0025 mm, at the short link's stop when folded, as before.

**Editing**
- On a copy, `Half_W@Boss_Plate` works at 9.15 and 9.3. At 9.1 only `Fillet_LowFoot` fails, as recorded.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 0.05 mm metal line is not met on the bow piece's 1.0 bevel (0.15) and R2 foot round (0.44 drawn to target, 0.54 target to drawn), re-measured on a fresh export. Not a blocker: the named sizes are the approved ones, the fold is clear, and no load path, clearance or choice changes. The handoff says so openly."},
    {"severity": "info", "text": "The foot round's 0.53 from the target's side comes from bow_split.json's sampling; compare.json's whole-part figure is 0.542. The difference is below the lock's precision."},
    {"severity": "info", "text": "bow_split.py only counts a spot as skin if it is already within 0.02 of the skin sheet, so its '11 of 2 280 spots' is partly circular. Measured by face instead: 0.1 to 0.2 % of the drawn skin faces' spots are over 0.05, at most 0.105, with the worst spot at the rim. The conclusion holds."},
    {"severity": "info", "text": "The five fold angles with 0 messages had no file behind them; px2_read.py only covers the Down and Folded configurations. Repeated in this audit at 6, 34.2, 62.4, 90.6 and 118.75 degrees: 0 messages, and no clash of the bow piece with the links, grip halves or left upper wood."},
    {"severity": "info", "text": "The CAD scripts name the worktree C:/PX2work/wt2/w4 by full path, and the way to replace the skin is marked 'Not tried'. Whoever changes the skin later must fix the paths and rehearse on copies first."}
  ],
  "summary": "Checked his saved files: hashes and backup (only the six parts differ, NutV2 the same), 0 messages in all six, fresh exports measured against the targets, fold posed at five angles in SolidWorks, and the Half_W limit repeated on a copy.\nWoods, metal strip and bow piece skin match the approved shape; the bevel and foot round misses are real, small and reported. Pass with notes, no change made to the branch."
}
```
