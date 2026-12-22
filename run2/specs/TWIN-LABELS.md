# TWIN-LABELS: the twin calls the sear 7075-T6 and Play's hand gauge marks the 120 N limit

## Why
Precut item 8 and ledger #22 (12-21): the twin still says 4140 steel for a sear that is 7075 (Gabriel 12-17), and Play's gauge marks 150 N as the limit while the lock's hand limit is 120 N.

## Inputs to use, not re-derive
- `data/twin/builds/{p2_sized,p2_pick,p2_pick_strbal}.json` `sear_material_name`; `tests/test_drift.py:50` `KNOWN_RED`; presets `data/presets/*.json`.
- `px2_twin/web/3d/toy/gauge.js:8` (150 N, `LimitsSpec.hand_force_limit_N`); `docs/core/limits.md:12`: 150 N is the twin's older fail limit and the hand model's cap.

## Lock lines
`run2/lock/3_trigger.md` ("Sear: all-7075", 12-17); `run2/lock/2_build.md` (hand force).

## Files
- Read: above
- Change: build labels, the gauge's mark and text, `KNOWN_RED` (sear entry only), the three dowel rows of `px2_twin/effort/rows.json` and a test that expects them, `docs/handoffs/TWIN-LABELS.md`
- Must not change: `frozen_*`, `cad_baseline`; the nut entry of `KNOWN_RED` (frozen part); the 150 N cap of the hand model; the gauge's look beyond the mark's place and number

## Numeric rules
- Ledger #22, real limit: hand force <= 120 N at the ArmSpacer grip

## Steps
1. Change the sear label in the live builds; a preset that must stay as merged gets a new preset or stays, with the reason. Output: old -> new.
2. Gauge: the limit mark reads 120 N; the model's 150 N cap stays and is named as such. Output: numbers read from the page.
3. Remove the sear entry from `KNOWN_RED` if the drift test then passes; otherwise say why it stays.
4. `px2_twin/effort/rows.json`: the rows `trigger_cheek_bearing`, `release_dowel_shear`, `release_dowel_bending` put the whole latch force on the dowel. Judge them with the seated load path of `docs/fe/trig_cheek/cheek_fe.json` (34 N on the dowel at the 600 N string), the way TRIG-CHEEK-REJUDGE did its own row: new active rows, old ones kept as inactive reference. Output: old and new u. Limits and allowables stay as they are.

## Done when
No live build says 4140 for the sear; the gauge's limit is 120 N; the drift test passes; the three dowel rows carry the seated load.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 20 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: light

## Depends on
- TRIG-CHEEK-REJUDGE: its load path and its row are the pattern for step 4.

## Out of scope; stop and park if
The label change re-keys a sim result (a number moves, not only a name; step 4's three rows are meant to move): stop and report.
