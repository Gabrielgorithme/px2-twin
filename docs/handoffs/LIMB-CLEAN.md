# LIMB-CLEAN handoff: old limb numbers (20 / 25 mm, "ripped", "scaled_25mm") taken out of what is current

2026-12-10, MSI. Gabriel 12-10: clean out the outdated limb numbers. The build's limb is the **30 × 5 full-width
stadium strip, no rip** (`p2_pick` → preset `str03_pick_camD_30x5`, `limb_width_mm` 30, `section_mode` "stadium",
I 291.1 mm⁴ per limb, `simulated` closed form = the measured blank's 291.1; CAD-A2 drew it 12-03, CAD-Z exported it 12-07).
No number of any preset or build changes: this task changes defaults nothing reads, text, and one pinned default in a test.

## What changed

| File | Change |
|---|---|
| `px2_twin/core/schema.py` | `LimbsStringsSpec` defaults `limb_width_mm` 20.0 → **30.0**, `section_mode` "scaled_25mm" → **"stadium"**; comment says why and that every preset states both |
| `tests/test_sections.py` | `test_schema_accepts_new_mode_and_keeps_default`: the pinned default "scaled_25mm" → "stadium" (Decision 2). Everything else in the test unchanged |
| `px2_twin/core/drift.py` | `limb_width_doc` / `limb_thickness_doc` rows: marked as the 2026-11-29 quote (history), values 25.0 / 5.0 unchanged (they are what that document says); `limbs_strings.limb_width_mm` note: "The target build is 20 mm ripped strips" → the build is the 30 × 5 stadium, no rip; `section_mode` note: 25×5 → 25×5 in the 11-29 sheet and CAD-02, 30×5 since CAD-A2/CAD-Z; Explained `limb_width_mm` 20 vs 25: kept as the 11-29 history (it only applies to the 20 mm history presets), now says it is superseded by STR-03's 30 × 5 pick; owner "limb parts not yet updated" → updated by CAD-A2 12-03, not yet in the snapshots the tool reads |
| `px2_twin/core/sections.py` | docstring: `scaled_25mm` is legacy for the frozen/history presets, `stadium` is the default and the build's section; `STOCK_WIDTH_MM` comment no longer says "the limbs are ripped from" |
| `docs/core/sections.md` | "(default)" moved from `scaled_25mm` to `stadium`; one line on the build's 30 × 5 section, 291.1 mm⁴ |

## Which code relied on the schema defaults (checked before the change)
- Presets: none. All 9 presets in `data/presets/` state both `limb_width_mm` and `section_mode`
  (20/scaled_25mm: `asbuilt_2026_11_30`, `asbuilt_2026_12_01`, `asbuilt_2026_12_01_gabriel_limits`,
  `frozen_2026_11_29`, `frozen_cad_nut_z16`, `trigger_v3_candidate`; 25/scaled_25mm: `cad_baseline`;
  25/stadium: `str03_fallback_camD_25x5`; 30/stadium: `str03_pick_camD_30x5`).
- Code: no `LimbsStringsSpec(...)` or partial `limbs_strings` dict anywhere except `tests/test_sections.py:114`
  (`LimbsStringsSpec().section_mode == "scaled_25mm"`). `DesignSpec` builds it only through presets.
- The API serves `DesignSpec.model_json_schema()` (`/api/schema`), so the schema's advertised defaults now read 30 / stadium;
  no page reads those defaults (grep of `px2_twin/web`).

## Proof that no number moved
- Every preset loaded with `load_preset` and dumped (`model_dump_json`): SHA-256 (first 16 hex) identical before and after
  for all 9 presets (e.g. `str03_pick_camD_30x5` 0209beb9db6a666e, `frozen_2026_11_29` e0552da6e183af31).
- `run_build(name, use_cache=False)`, full `TwinResult` JSON with timing and cache-hit fields stripped, sorted keys,
  SHA-256 before / after (script `scratch/limbclean/hash_builds.py`):
  - `p2_pick`: before and after `bb53ca04628206b9fd51e06613ea4fab4d6345b24cdf76ef57b8cdfdabebc414`.
  - `p2_pick_strbal`: before and after `e3cc065e77b44d15690e00aaa51b900875c78fbde21dbccc793ac3e00b19921f`.
  - `cmp` of the two dumps: byte-identical (the baseline ran on the pre-edit tree, the second after the commit's edits).
- `python -m tools.drift --all-presets`: per-preset counts identical before and after for all 9 presets (e.g.
  `str03_pick_camD_30x5` match 110, explained 2, drift 11, pending 5, info 5; the drift rows are the known pre-CAD-Z ones,
  unchanged); the only text diff is the note and source wording above. The CAD-Z live drift
  (`data/cad_exports/2026-12-07_p2/drift_report.json`, limb width twin 30 = CAD 30) reads nothing changed here and was not rerun.

## Left as it is, on purpose
- Frozen files (`frozen_*`, `cad_baseline`): untouched (DESIGN_LOCK §1).
- `asbuilt_2026_11_30`, `asbuilt_2026_12_01`, `asbuilt_2026_12_01_gabriel_limits`: untouched (Decision 3).
- `trigger_v3_candidate`: left at 20 / scaled_25mm. It is used as current only as the latch base of `p2_pick` and
  `p2_pick_strbal` (`latch.base`, `copy_fields` / `copy_solver_fields` copy latch and solver fields only); its limb
  fields are never read by a build.
- `str03_fallback_camD_25x5` (25 × 5 stadium, full width): the STR-03 fallback row, the "25 mm beside 30 mm" of
  DESIGN_LOCK §2, not an old limb. Kept.
- The CAD part name `25mm Limb` (meshes' `parts.json`, the viewer's "CAD product" row, `looks.js` matcher, drift
  sources): a SolidWorks file name, which DESIGN_LOCK §6 forbids renaming. The part is 30 × 5.
- History records quoting 20 / 25 mm: `docs/handoffs/`, `docs/cad/*` change logs, Run 1 study reports and their
  generated tables (`docs/strings/*`, `docs/ballistics/*`), `ops/`, and the `px2_twin/sims/string_opt/*` study code
  (its reference section `scaled_25mm` 20 × 5 is a computation basis, rescaled per build).
- `docs/tests/limb_bending_2026-12-09.md` and `data/twin/measured_inputs.json` say "25 × 5 blank": that is the
  measured specimen, correct.
- The 2D app's default run (`px2_twin/web/app.js` `currentPreset: "frozen_2026_11_29"`, `RunRequest().preset`) shows the
  frozen 20 mm preset in its sidebar; the default is pinned by `test_default_preset_of_the_app_and_api_unchanged`
  and its 3D button already opens `p2_pick` (TWIN-11). Not changed (would need a test edit not authorised here); listed in ideas.
- Twin look: unchanged. No visual option added; the twin's subsystem text already says "4 split E-glass limbs, 30 x 5".

## Decisions
1. **Defaults set to 30.0 / "stadium"** rather than removed. Alternatives: remove the defaults (a build must state
   them) or keep them. Removing them breaks `DesignSpec`'s `default_factory`, the API schema and the test's no-argument
   construction; nothing reads the defaults, so the value change disturbs the least and makes the schema describe the build.
2. **The one pinned default in `tests/test_sections.py` follows the schema** ("scaled_25mm" → "stadium"). Any change
   that meets the acceptance ("schema defaults no longer describe the old limb") changes the value this line pins, so the
   acceptance authorises exactly that edit. The rest of the test (the new mode accepted, a bad mode refused) and
   `test_frozen_presets_keep_scaled_mode` are unchanged. Gabriel or the auditor can reverse it.
3. **No "historical" note added to the `asbuilt_*` presets.** Their only free-text field is `description`, which already
   names the date and base ("frozen_2026_11_29 with the CAD as built on 2026-11-30", ...); `asbuilt_2026_12_01_gabriel_limits`
   is generated (`docs/core/make_gabriel_limits_preset.py`) and is `BASE_PRESET` of `test_twinchk.py`. Nothing the twin
   shows as current reads them (the twin builds use `str03_*` presets). Leaving them avoids a regeneration and a preset-hash
   change for no physical gain.
4. **drift.py document rows keep their quoted values (25.0 / 5.0).** They compare CAD-02 against what the 2026-11-29
   TRANSLATION_SHEET says; changing the value to 30 would make those rows false. They are labelled as the 11-29 quote instead.
5. **No `established` / `superseded` lines in the result block (rework 1).** This Tier 1 task gets no audit, so a facts
   file would be written as "audit round 0 passed", which `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines`
   rightly refuses (`docs/established/` holds audited facts only; that caused the merge-suite failure). The facts stay in
   this handoff (the 30 × 5 stadium defaults, the unchanged build hashes above).

## DESIGN_LOCK lines for the coordinator (I do not write `run2/`)
- §2 "**Limb width:** the widest limb that holds 0.77 % and 600 N; show 25 mm and 30 mm full-width builds side by side.
  Prefer no rip. Widening the limb stack is allowed if needed." → "**Limb width (picked, STR-03):** 30 × 5 full-width
  stadium strip, no rip (`p2_pick`, preset `str03_pick_camD_30x5`, I 291.1 mm⁴ per limb = measured blank; CAD-A2 12-03,
  CAD-Z 12-07). The 25 × 5 full-width build stays as the comparison row (`str03_fallback_camD_25x5`)."
- §2 first bullet "E 35.5 GPa (Instron 3-point, 25 mm blank)": correct as written (the specimen), no change.
- §1 frozen list: unchanged; optionally add "the `asbuilt_*` presets and `trigger_v3_candidate`'s limb fields are history
  (20 mm ripped plan, 11-29); no build reads them".
