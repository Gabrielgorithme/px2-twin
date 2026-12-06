# Audit FE-TEX #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T16:56:49+01:00, branch `run2/FE-TEX`.

Audited branch `run2/FE-TEX` (`92da2a8f`) against `main` in `C:\PX2work\wt2\w3` across all acceptance lines, diffed files, recorded facts, and decisions.

### Verification summary
- **Protected paths & git hygiene:** `git diff main...HEAD -- run2/ CLAUDE.md .gitattributes ops/` is empty; worktree clean; superseded 6061-T6 demo field moved to `data/fe_fields/SliderBody_MidPlateV2/_archive/`.
- **Read-only endpoint & path guard:** Verified [server.py](file:///C:/PX2work/wt2/w3/px2_twin/api/server.py#L291-L355) and [fe_fields.py](file:///C:/PX2work/wt2/w3/px2_twin/twin/fe_fields.py#L43-L136) auto-discover `px2.fe_field` files, skip `_archive`/hidden dirs, flag `glb_sha256` staleness, and reject traversal, backslashes, encoded `..`, symlinks outside `data/fe_fields/`, and non-`.json`/`.f16` suffixes.
- **Repeatable `manifest.json` + `export-all` & mirror mapping:** Verified [manifest.json](file:///C:/PX2work/wt2/w3/data/fe_fields/manifest.json), [twin.py](file:///C:/PX2work/wt2/w3/tools/fe/twin.py#L232-L418), and [CALCULIX.md](file:///C:/PX2work/wt2/w3/docs/fe/CALCULIX.md#L44-L63). Independently ran `fe.export_all` to a temporary directory twice: bit-for-bit identical across all 6 committed files (`.json`, `.vm.f16`, `.u.f16` for `SliderBody_MidPlateV2#1` and `MirrorSliderBody_MidPlateV2#1`), second run skips both, and `tools/fe/test_fe.py -k test_fe_field_demo_export` passes.
- **Independent physics & number sanity checks:**
  - `fe.load("a1c13faeb28921f8")`: force equilibrium `|applied + reactions| = 4.6e-6 N`; `applied = [-16.205, 0, -81.027] N` matches `f_front + f_rear` from [mid_br_inputs.json](file:///C:/PX2work/wt2/w3/docs/fe/crosscheck/inputs/mid_br_inputs.json#L4-L21).
  - Checked `slot_front_N` convention in `p2_pick` (`SERVICE.timeline`): `slot_front_N` is total `|N1|` (`125.015 N` at `string_x_B = -129.37 mm` E35, scaling to `0.8316x` against `ref_load_N = 150.323 N` E40 with `ratio_check` passing at `3.45 % < 15 %`, and flagging `ratio_drift` at peak `356.09 N` where `N2/N1` shifts to `0.312`), confirming no factor-of-2 mismatch.
  - Across all 2,684 vertices on both plates: `max |u - vm/455| = 1.75e-4` (float16 precision), sorted `vm` mirror symmetry diff `0.0 MPa`, and governing peak `108.03 MPa` (`u = 0.2374`, `-2.55 %` vs FE `110.85 MPa`) matches `MID-BR D1` allowable `455 MPa` ([MID-BR.md](file:///C:/PX2work/wt2/w3/docs/handoffs/MID-BR.md#L48-L50)).
- **Viewer, live scaling, guards & decisions:** Verified [fe_stress.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/fe_stress.js), [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js), [looks.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/looks.js#L220-L227), [va_look.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/va_look.js), [fe_check.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/fe_check.js), and [test_fe_tex.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/test_fe_tex.py). Confirmed `msedge.exe` is present so `test_fe_tex_browser_selftest` executed under the orchestrator (not skipped). All 5 recorded facts and all 5 decisions in [FE-TEX.md](file:///C:/PX2work/wt2/w3/docs/handoffs/FE-TEX.md) are consistent with the code and `DESIGN_LOCK.md` section 0.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "tools/fe/twin.py:_is_up_to_date does not compare not_converged (editing only not_converged in manifest.json needs --force), and for future superposition entries that omit tensor_f16 in manifest.json the auto-populated tensor_f16 key in meta['scaling'] will cause a re-export on rerun unless ignored in the equality check.",
    "tools/fe/twin.py:map_to_twin superposition export with mirror_y=True reflects node coordinates without flipping shear tensor signs (sxy, syz); harmless for symmetric von Mises combinations, but worth negating bstress[:, [3, 4]] if asymmetric tensor superposition is added later.",
    "docs/handoffs/FE-TEX.md honestly notes that desktop/375 px phone frame times were not recorded inline due to sandboxed Chromium limits, and test_fe_tex_browser_selftest checks desktop 1600x1000 only (within the one-browser-selftest acceptance cap) with paint_ms < 5.0 CI headroom."
  ],
  "summary": "Verified FE-TEX endpoints, path confinement, bit-for-bit manifest/export-all reproducibility, live linear scaling + honesty guards, FE equilibrium/unit consistency (slot_front_N = total |N1|, u = vm/455 to 1.75e-4, exact mirror symmetry), recorded facts, and decisions. No C1 defects; PASS-WITH-NOTES."
}
```
