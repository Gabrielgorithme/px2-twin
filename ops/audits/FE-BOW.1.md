# Audit FE-BOW #1 — PASS
Run 2, 2026-12-07T16:22:02+01:00, branch `run2/FE-BOW`.

Checked Round 2 delta `a3b8aa8a..HEAD` — merge commit `e3e30e32` (`Merge main (CAD-Z, FE-DMESH) into run2/FE-BOW`) across all 9 conflict-resolved files:

- **Exporter & committed fields ([twin.py](file:///C:/PX2work/wt2/w1/tools/fe/twin.py#L925-L984), [manifest.json](file:///C:/PX2work/wt2/w1/data/fe_fields/manifest.json#L35-L158)):** `want_dmesh = bool(display_mesh) and (sym_y is None) and (not allow_cad_mismatch)` is applied consistently in `map_to_twin` and `_is_up_to_date`, keeping `FE-DMESH`'s `0.5 %` area / `0.1 mm` corner / `0` open-edge self-checks intact. Independently verified `twin.build_display_surface` on `LimbClamp#1` fails the `0.5 %` gate (`full +3.727 %`, `lite +3.589 %` vs `px2_2026-12-04/px2.glb`), confirming `display_mesh: false` is the right non-weakening choice until the twin moves to `2026-12-07_p2`. Copying `data/fe_fields/` and running `fe.export_all` skips `9/9` (`0` exported), and a fresh `fe.export_all` reproduces every committed file in `data/fe_fields/` byte-for-byte. `/api/fe_fields` serves all `9` non-stale fields (`2` `MidPlateV2` with `px2.fe_dmesh` v1.0 at `455 MPa`, `3` `Tensioner#1` + `4` `LimbClamp` v1.1 at `503 MPa`).
- **Tests & viewer checks ([fe_check.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws_v/a/fe_check.js#L474-L477), [test_fe_tex.py](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/test_fe_tex.py#L291), [test_fe_dmesh.py](file:///C:/PX2work/wt2/w1/tests/test_fe_dmesh.py#L36-L39), [test_fe.py](file:///C:/PX2work/wt2/w1/tools/fe/test_fe.py#L178-L196)):** Because [fe_stress.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/fe_stress.js#L739-L745) compiles `flatShading: true` for dmesh parts and `flatShading: false` for v1.1 fallback parts, rendering both looks with both part types active requires `2 looks x 2 shading modes = 4` programs — within [TWIN-GPU.md](file:///C:/PX2work/wt2/w1/run2/specs/TWIN-GPU.md#L520)'s hard `<= 4` gate while keeping `<= 2` when all active FE parts share one shading mode. Updating `test_fe_dmesh.py` to derive `expected_n >= 2` from `manifest.json` and filtering `dmesh_*` in `test_fe.py` weakens no assertions. All `60/60` tests in `tests/test_fe_dmesh.py`, `tools/fe/test_fe.py`, and non-browser `px2_twin/web/3d/test_fe_tex.py` pass.
- **Docs, hygiene & recorded facts ([FE-BOW.md](file:///C:/PX2work/wt2/w1/docs/handoffs/FE-BOW.md#L90-L91)):** Decisions #6 and #7 accurately record the merge choices under `DESIGN_LOCK.md` section 0 without lowering any margin or hard limit. All 9 merge-touched files use LF line endings, `git diff --name-status main...HEAD -- run2 CLAUDE.md .gitattributes ops` is empty, working tree is clean, and all 5 recorded facts match their cited files.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Verified merge commit e3e30e32 (main CAD-Z + FE-DMESH into run2/FE-BOW) across all 9 resolved files: byte-for-byte export_all cache match & 9/9 idempotency, LimbClamp +3.59%/+3.73% area check, /api/fe_fields 9-field catalogue, <= 2*fe_shading_modes (<= 4) program gate, LF endings, protected paths, and 60/60 tests in test_fe_dmesh.py + tools/fe/test_fe.py + non-browser test_fe_tex.py. No C1 blockers; verdict PASS."
}
```
