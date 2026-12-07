# Audit CAD-Z #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T11:36:39+01:00, branch `run2/CAD-Z`.

### Round 2 Audit — `run2/CAD-Z` (`83c2773a..f3360c3a`)

Previous round (`83c2773a`) passed with zero blockers. Round 2 scope covers only commit `f3360c3a` (`run2(CAD-Z): rename mass_properties.json to mass_properties_load.json per TWIN-1C Decision 1`), Decision 4, and the three recorded facts.

#### Verification Summary
- **Rename & cross-references (`f3360c3a`):**
  - `data/cad_exports/2026-12-07_p2/mass_properties.json` was renamed verbatim (100% similarity, 180,319 bytes) to [mass_properties_load.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/mass_properties_load.json).
  - All references across [README.md](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/README.md), [manifest.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/manifest.json), [build_cadz.py](file:///C:/PX2work/wt2/w3/data/cad_exports/tools/build_cadz.py) (syntax-checked via `py_compile`), [classification.json](file:///C:/PX2work/wt2/w3/data/cad_snapshots/classification.json), [docs/cad/CAD-Z.md](file:///C:/PX2work/wt2/w3/docs/cad/CAD-Z.md), and [docs/handoffs/CAD-Z.md](file:///C:/PX2work/wt2/w3/docs/handoffs/CAD-Z.md) were updated consistently. Zero stale path references to `2026-12-07_p2/mass_properties.json` remain in any file on the branch (the 10 remaining mentions of `mass_properties.json` are explicit explanations or `2026-11-30_v1` entries).
- **Independent checks on auto-discovery & validation:**
  - `px2_twin.sims.shot_energy.masses.latest_cad_export()` returns `2026-11-30_v1`.
  - `px2_twin.core.validation.cad_input_files("shot_energy")` (102 files) and `cad_input_files("bolt")` (103 files) show `added: []`, `removed: []`, `changed: []` against the registry, and `validation.evaluate()` leaves `shot_energy` `audited` with `[]` reasons (zero CAD-input regressions on `bolt`).
  - `px2_twin/twin/test_build.py -k test_cad01_export_untouched` passes.
- **Decision 4 ([docs/handoffs/CAD-Z.md](file:///C:/PX2work/wt2/w3/docs/handoffs/CAD-Z.md#L30-L32)):** Directly follows the established TWIN-1C Decision 1 precedent ([docs/handoffs/TWIN-1C.md](file:///C:/PX2work/wt2/w3/docs/handoffs/TWIN-1C.md#L110-L115)), keeps all Load mass data intact without disturbing twin sims or lowering any safety margin/hard limit.
- **Recorded facts:**
  1. Load mass numbers (`1990.4141 g` SW, `1988.5884 g` STL, `-0.0917 %`, `assumed`) match [mass_properties_load.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/mass_properties_load.json) and [checks.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/checks.json); Preload mass numbers (`1990.4053 g` SW, `1988.6051 g` STL, `-0.0904 %`) are exact in sibling [mass_properties_preload.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/mass_properties_preload.json) and [README.md](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/README.md#L58-L59) (minor citation note only).
  2. Rename rationale matches [docs/handoffs/CAD-Z.md](file:///C:/PX2work/wt2/w3/docs/handoffs/CAD-Z.md#L30-L32) and verified `latest_cad_export()` output.
  3. `PlateMidarmV2-2` / `PlateMidarmV2_M-1` vs `NutV2-1` clash (`1.8867 mm3/side` at `th_twin = -4.58 deg`, blocking at `+0.84 deg`, `simulated/CAD pose audit`) matches [pose_interference.json](file:///C:/PX2work/wt2/w3/data/cad_exports/2026-12-07_p2/pose_interference.json).
- **Hygiene:** All 7 files modified in `f3360c3a` use LF line endings (`CRLF: False`), zero protected paths (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`) were touched across `main...HEAD`, and the working tree is clean.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 1 cites data/cad_exports/2026-12-07_p2/mass_properties_load.json for both Load and Preload visible masses; the Preload figures (1990.4053 g vs 1988.6051 g, -0.0904 %) are accurate and verified in sibling mass_properties_preload.json and README.md section 3 rather than inside mass_properties_load.json."
  ],
  "summary": "Verified commit f3360c3a (rename to mass_properties_load.json across 7 files, Decision 4, LF line endings, and zero stale refs) and confirmed latest_cad_export() returns 2026-11-30_v1 with zero CAD-input drift in validation.py and passing test_cad01_export_untouched. No C1 defects; verdict PASS-WITH-NOTES."
}
```
