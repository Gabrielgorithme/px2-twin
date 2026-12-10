# Spec for LIMB-CLEAN: take out the old limb numbers (20 / 25 mm, "ripped", "scaled_25mm")

Added 2026-12-10 by the coordinator. Gabriel asked in a side chat whether the limbs' R2.5 rounded edges are in the
sims. They are, for the picked build. He wants the outdated numbers cleaned out.

## Established (read-only check by the side chat, 12-10)
- `p2_pick` uses preset `str03_pick_camD_30x5`: `limb_width_mm` 30, `section_mode` "stadium".
  `core/sections.py` gives I = 291.1 mm⁴ per limb, the same as Gabriel's 291.1 from the measured 30 × 5 blank
  (`docs/tests/limb_bending_2026-12-09.md`).
- FE-LIMB solves the 30 × 5 stadium. CAD-Z drift: limb width twin 30 = CAD 30.

## Outdated, to clean
1. `px2_twin/core/schema.py` (about l.106, l.113): the defaults are `limb_width_mm` 20.0 and `section_mode`
   "scaled_25mm", from the old 20 mm ripped plan.
   - Make them 30 / "stadium", or remove the defaults so a build must state them. Pick whichever disturbs least.
   - First check which tests and presets rely on the defaults, and state it.
2. Presets on `scaled_25mm` or a 20 mm width: `asbuilt_2026_11_30`, `asbuilt_2026_12_01`,
   `asbuilt_2026_12_01_gabriel_limits`, `cad_baseline`, `frozen_2026_11_29`, `frozen_cad_nut_z16`,
   `trigger_v3_candidate`.
   - **Frozen files stay frozen** (DESIGN_LOCK §1): `frozen_*` and `cad_baseline` are never edited.
   - The `asbuilt_*` ones are historical records. Leave their values, and add a "historical" note only if the
     preset format has a field for it.
   - Instead, make sure **nothing the twin shows as current** reads them, and that the twin's build list or labels
     don't present them as the current limb.
   - `asbuilt_2026_12_01_gabriel_limits` is generated: if it must change, change the generator input and regenerate,
     never hand-edit.
   - `trigger_v3_candidate`: move it to 30 / stadium only if it is used as current anywhere. Otherwise leave it and
     say so.
3. `px2_twin/core/drift.py` (about l.1060–1061, l.1142, l.1306): docstrings still say "25mm Limb, stadium 25x5" and
   "the target build is 20 mm ripped". Update them to the 30 × 5 stadium (CAD-Z, 12-07).
4. Grep the docs, specs, the twin's subsystems text and the panels for the 20 / 25 mm limb or "ripped" quoted as
   current, and fix those. Leave history (handoffs, audits, `ops/`) as it is.
   - DESIGN_LOCK and `run2/` are read-only for you: list there what the coordinator should update (e.g. §2 "Limb
     width ... show 25 mm and 30 mm side by side" → "picked: 30 × 5 stadium").

## Rules
- **No number in the pick changes.** `p2_pick` (and `p2_pick_strbal`) results must be byte-identical before and
  after. Drift is still all-match.
- Any other preset the twin uses that changes a number must be stated with before/after.
- Twin look unchanged (DESIGN_LOCK §1, tag `twin-look-2026-12-09`) except where a label wrongly says 20/25 mm.

## Acceptance
- The schema defaults no longer describe the old limb.
- `drift.py` docs match the 30 × 5 stadium.
- Nothing current shows 20/25 mm or ripped. Frozen and history files are untouched.
- `p2_pick` byte-identical before/after, by a stated hash or diff.
- `docs/handoffs/LIMB-CLEAN.md` with `## Decisions` and the list of DESIGN_LOCK lines for the coordinator.
