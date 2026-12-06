# Audit CAD-CARW #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T21:45:31+01:00, branch `run2/CAD-CARW`.

I'm passing CAD-CARW with notes: it meets the acceptance lines except the UI drag, which the builder did not do and said so. Nothing I found would change a part, a margin or what gets built.

**What I checked**
- **Diff:** only four files changed, none under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. I did not re-run the targeted tests; the orchestrator had already passed them.
- **SolidWorks files:** I opened them from disk.
  - Dimensions are as stated: Sketch1 D10 0.4, D19 4.7, tooth D1 8.0.
  - Volumes match the doc: 959.966, 913.031 and 177.654 mm³, plus 114.49 for the new M2.5x16 screw. No feature errors.
  - A. Slider has no mate errors. The new screw mates and the re-pointed mates are present and unsuppressed. The travel limit mate is still 0.9…165.34.
  - PX2 in Preload and in Load: no mate errors, nothing listed in What's Wrong, and the frame subassemblies are fully constrained in both.
  - Both backup zips exist and open without errors.
  - I closed everything without saving; the poses I moved were put back exactly.
- **The main number, measured myself:** I moved each plate along the stroke and measured its gap to MidPlate2 directly in SolidWorks. This matches what the builder recorded:

| rear pin (B) | gap, both plates |
|---|---|
| −183.52 (rear stop) | 0.5493 mm |
| −183.3 | 0.6068 mm |
| −183.02 | 0.6914 mm |
| −182.0 | 1.1042 mm |
| −180.843 (full draw) | 1.7382 mm |

- **Hand checks:**
  - Plate wall around its rear bore: R4.70 − 4.98/2 = 2.21 mm, so ≥ 2.0 holds.
  - Screw head top 7.40 + 2.5 = |y| 9.90, which sits inside the plate face at 10.0. The tip is at |y| 8.60, and thread engagement is 4.7 mm.
  - The stow groove grows 66.1 / 58.2 = +13.6 %.
- **Decisions:** D1 to D7 are acceptable. D3 changes the plate rather than MidPlate2, whose pivot wall is already exactly 2.00 mm, so no margin is lowered. D4 (front tuck-in split off) has a valid reason: the groove would cut a bridge that CAR-W already found overstressed.

**Notes, none blocking**
1. **Stale numbers in the snapshot.** In `2026-12-05_CAD-CARW_carriage.json`, the `stroke_check` section still has the plate-to-MidPlate2 distances from before the R4.70 boss change: 0.4994 at the rear stop, 0.6413 half a millimetre before, and 1.6881 at full draw. The `midplate2_gap_mm` block in the same file has the right values, which I confirmed. A later task could pick up the stale 0.4994 and read it as below the 0.5 limit. Those entries should be re-measured or labelled as pre-change.
2. **The UI drag was not done.** That the carriage "can't be dragged further" past the stop is still unverified. The builder said so plainly and checked the stop by API instead. The limit mate did not change in this task. Gabriel or the next CAD task should still do the drag, which takes about 30 seconds.
3. **The carriage can't fold away yet.** Until the follow-up cuts the groove (after the bridge fix), each plate clashes with MidPlateV2 (46.96 mm³) and with FrontSpacer (46.18 mm³) in the stowed pose. That follow-up needs to be on the board.
4. **MidPlate2's wall at the nut pivot is exactly 2.00 mm**, right at the limit. It was already like that, and this task didn't touch MidPlate2.
5. **Rear-stop gap margin and sensitivity.** The rear-stop gap is 0.049 mm above its limit and shrinks about 0.29 mm per mm of over-travel; this is recorded. About 0.2 mm of over-travel would bring it to roughly 0.49, which is within the CNC tolerance.
6. **Thin edge under the string window.** It is now 0.40 mm, down from 0.50; whether that is a width or an edge length is unclear. It is not a load path for the string. Worth a look by Gabriel when he makes the part.
7. **Lock files in the backup.** The round-2 zip contains `~$` lock files. They are harmless and could be skipped next time.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Snapshot 2026-12-05_CAD-CARW_carriage.json: stroke_check plate-MidPlate2 distances are from before D19 (rear_stop 0.4994, rear_stop_-0.5 0.6413, full_draw 1.6881) and contradict midplate2_gap_mm (0.5493/0.6979/1.7381), which is right (re-measured: 0.5493 at -183.52, 1.7382 at full draw, both plates). Re-measure or label the stale entries so no later task reads 0.4994 < 0.5.",
    "Acceptance asked for a UI drag. It was not done (no desktop tool); the builder says so and checked by API. 'Can't be dragged further' stays open; the limit mate (0.9..165.34) is unchanged from CAD-GAB2. Gabriel or the next CAD task should do the 30 s drag.",
    "Stowed pose clashes until the groove follow-up: plate-MidPlateV2 46.96 mm3 and plate-FrontSpacer 46.18 mm3 per side. The split-off (D4, bridge overstress) is justified; the follow-up must be on the board.",
    "MidPlate2 nut-pivot wall is exactly 2.00 (pre-existing, untouched); rear-stop MidPlate2 margin is +0.049 at about 0.29 mm/mm over-travel, recorded.",
    "D3 leaves a 0.40 edge/lip under the string window (was 0.50); not a string load path, worth Gabriel's eye when making the part.",
    "Round-2 backup zip includes ~$ lock files (harmless)."
  ],
  "summary": "Checked the diff, the snapshot and both docs; in SolidWorks checked dims D10/D19/tooth, volumes, zero feature/mate errors, PX2 Preload and Load, backups, and measured the plate-MidPlate2 gap myself over the last mm of travel (0.5493 at the stop, 1.7382 at full draw), plus hand checks on the walls and the screw stack. PASS-WITH-NOTES: the numbers are right; the snapshot's stroke_check rows are stale and the UI drag is still open."
}
```
