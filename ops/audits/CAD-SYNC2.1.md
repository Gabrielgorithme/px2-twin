# Audit CAD-SYNC2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T14:02:18+01:00, branch `run2/CAD-SYNC2`.

**Verdict: PASS-WITH-NOTES.** I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

- **Protected files and tests:** the branch touches nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`, and no test file. No threshold or guard tolerance was changed.
- **Who wrote `data/cad_sync/reference.json`:** only the two coordinator accept commits (17556c62, 7a7e70ce) change it. Both carry the same git author as every other commit, so I'm going on their commit messages here.
- **CAD files unchanged:** in the OneDrive PX2 folder, the only SolidWorks file saved after 11:00 on 12-12 is Gabriel's own `Components/Tensioner.SLDPRT` (11:13). The task saved no CAD, so backup zip, change log and snapshot don't apply.
- **Tensioner, recomputed:** I worked out every L2p row myself (stress per kN × load, then 503 MPa yield ÷ stress). All 16 rows match `tens_fe_1113.json` to rounding. The worst row is c leg2 brace root, 471 MPa, margin 1.068, and all 16 rows change less than 5 % on the finer mesh. The part is 7075-T6 in the sync2 record.
- **Load coverage:** TWIN-FIX4's handoff gives 1404 N at the shot peak and 1457 N in a dry fire. Against the loads the FE used (1708.4 and 1701 N) that is 0.82 and 0.86, as the handoff says.
- **Twin by numbers:** I re-ran `phase2_mesh_checks.py` on the committed GLB and got the handoff's table back exactly:
  - midarm reliefs −347.6 / −352.6 mm³;
  - handle crank reliefs −274.9 / −268.4 mm³;
  - limb retainers +627 mm³;
  - cam tilt 0.029 / 0.047°;
  - cable knobs moved 0.0000 mm, cable loop r 6.0–8.958 mm, z 18.53–21.47 mm.

  Every part I checked is within 1 % of its CAD volume.
- **Release block and bolt looks:** the 7075 release block (Gabriel 12-11) and the realistic-look rules for the block and the bolt are consistent with the design lock.

Notes:
1. The spec asks for "the twin shows the new CAD", but the default view (`builds.p2_pick`) is left on `px2_2026-12-07_final`. Moving it would put FE stresses from the old shapes onto the new parts, and `tests/test_fe_export.py` pins the default. The builder says this openly in Decision 12 and the decision card. The coordinator still has to decide on refitting three FE studies and the one-line test change before the default can move.
2. The mesh volumes come from meshes that aren't fully closed. They still agree with CAD to within 1 %, so only the before/after differences should be read as exact.
3. The dry-fire string-stiffness limit on the Tensioner's (c) brace root is 378 kN, below the design lock's EA 1200 kN worst case. It is unchanged from the CAD-A3 shape, and the lock says no resizing for now. Worth keeping visible for when Gabriel reconsiders resizing.
4. `BoltGuide.SLDPRT` was saved at 12-06 20:49 and no task records that save. It was re-validated and passes; only the source of the save is unexplained.
5. The PLA LimbClampSpacer under the M4 clamp preload has no check yet (both values are assumed). The handoff lists it as a new task.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The twin's default (builds.p2_pick) stays on px2_2026-12-07_final although the spec says 'the twin shows the new CAD'. Reasoned in Decision 12 (FE fields from the old shapes; test_fe_export pins the default). The coordinator must still decide on the FE refit of FE-COCK's midarm pair, the 5 limb-retainer studies and FE-TRIG's release block, plus the FINAL constant, before the default moves.",
    "phase2_mesh_checks volumes come from GLB meshes that are not closed; they agree with CAD within 1 %, so read only the before/after differences as exact.",
    "Tensioner dry fire: largest_EA_kN_7075 is 378 kN at the (c) brace root, below DESIGN_LOCK's EA 1200 kN band end. Unchanged from CAD-A3 and no resize under Gabriel 12-08; keep it visible for the post-twin resize review.",
    "BoltGuide.SLDPRT 12-06 20:49 save is not recorded by any task; re-validated PASS, only the source is unexplained.",
    "The PLA LimbClampSpacer under the M4 clamp preload has no check yet (both values assumed); listed as a new task in the handoff."
  ],
  "summary": "Checked the diff (no protected files, no tests touched), recomputed all 16 Tensioner L2p rows (worst margin 1.068 at 471 MPa vs 7075 yield 503, all under 5 % at the last mesh halving) and the TWIN-FIX4 load-coverage ratios, re-ran phase2_mesh_checks on the committed GLB (reliefs, retainers, cam tilt, knobs, cable loop all match the handoff), and confirmed the only CAD save after 11:00 is Gabriel's 11:13 Tensioner. PASS-WITH-NOTES: the default view stays on 12-07_final pending the coordinator's FE-refit decision."
}
```
