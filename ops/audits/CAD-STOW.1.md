# Audit CAD-STOW #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T23:10:58+01:00, branch `run2/CAD-STOW`.

### Round 2 Audit — `run2/CAD-STOW`

- **Previous round & diff since `952d0a73`:**
  - Round 1 ended `PASS-WITH-NOTES` with zero C1 blockers.
  - Only one commit sits above `952d0a73`: `127c64f8` (`Merge branch 'main' into run2/CAD-STOW`), which resolved the single conflict in [classification.json](file:///C:/PX2work/wt2/w2/data/cad_snapshots/classification.json#L46-L47) by retaining both `2026-12-06_CAD-E_bolt_guide.json` and `2026-12-06_CAD-STOW_stow.json`. The JSON parses cleanly (43 snapshot entries), `git diff --check main...HEAD` is clean, and none of the CAD-STOW docs, scripts, or snapshot changed.
  - `git diff main...HEAD --name-only` touches only the 11 expected CAD-STOW files plus [classification.json](file:///C:/PX2work/wt2/w2/data/cad_snapshots/classification.json); zero forbidden files (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`) are modified.

- **Live SolidWorks, backup & STEP verification (post-`CAD-E`):**
  - Rebuilt and checked live in SolidWorks 33.5.0 (read-only):
    - `SliderBody_MidPlateV2` & `MirrorSliderBody_MidPlateV2`: `clean=True`, `whats_wrong=[]`, `7075-T6, Plate (SS)`, `Cut-StowGroove`, `Cut-StowStep1`, `Cut-StowStep2`, and `Cut-MidPocket` all intact (`12688.921 mm³`, incorporating `CAD-E`'s subsequent `Sketch18` dog-bones on top of CAD-STOW's `12688.150 mm³`).
    - `FrontSpacer` (`455.030 mm³`, `StowNotch`/`Cut-StowNotch`), `IgliCoating` (`1286.057 mm³`, `Cut-MidPocket`), and `SliderBody_SlotMaster` (`MidPocket`): all `clean=True`, `whats_wrong=[]`, exact volumes matching [CAD-STOW.md](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW.md#L20-L26).
    - `PlateSliderV3` (`959.966 mm³`, `Chamfer1` & `Fillet8` intact) and `PlateSliderV3_M` (`913.031 mm³`): `clean=True`, `whats_wrong=[]`, exact unchanged volumes (their newer 20:48 timestamps/hashes reflect `CAD-E`'s later assembly save, not geometry edits).
    - `PX2.SLDASM`: both `Load` and `Preload` rebuild with `whats_wrong=[]` and `mate_errors=[]` across all 31 top-level mates.
  - Pre-edit backup zip (`PX2_backup_2026-12-06_CAD-STOW_run2.zip`, 69.6 MB) and all four AP214 STEPs in `OneDrive\PX2\STEP\` are present.

- **Recorded facts:** All three facts match their cited sources and labels in [bridge_fe_verify.json](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/bridge_fe_verify.json#L303-L336) and [CAD-STOW.md](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW.md#L28-L109).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Carried forward from Round 1 (unchanged since 952d0a73): exact_cad_midpocket() in docs/cad/CAD-STOW/bridge_fe_verify.py has a 0.0003 mm endpoint mismatch at P_A7_L5 and omits the 0.013 mm2 StowStep1 sliver at layer 0 (verified in Round 1 to change reported stresses/SFs by <= ~2-3%), and docs/handoffs/CAD-STOW.md D3 refers to the removed Chamfer-StowEdge as '0.55 mm x 45 deg' (cosmetic).",
    "Post-CAD-E on-disk state: SliderBody_MidPlateV2/MirrorSliderBody_MidPlateV2 (and their STEPs) now include CAD-E's Sketch18 dog-bones (12688.921 mm3) with all CAD-STOW features intact, and PlateSliderV3/_M were re-saved during CAD-E with identical geometry/volumes (959.966 / 913.031 mm3)."
  ],
  "summary": "Verified the Round 2 merge delta (127c64f8, clean classification.json conflict resolution only), forbidden-file boundary, recorded facts, backup zip/STEPs, and live SolidWorks rebuilds across all CAD-STOW parts, untouched carriage plates, and PX2.SLDASM (Load/Preload, 0 rebuild or mate errors). No C1 blockers: PASS-WITH-NOTES."
}
```
