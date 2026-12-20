# FE-LIVE-TEST-1220: point test_fe_live's rewrite test at the field json the build reads (coordinator 12-20)

Housekeeping test edit. Main is red on `tests/test_fe_live.py` (`run2_state/MAIN_RED.md`, 12-20 02:28).

## Failure
`tests/test_fe_live.py::test_rewriting_field_json_invalidates_signature_and_block` fails at line 241,
`assert b["fe_scales"] != a["fe_scales"]`: rewriting the field json does not change the FE block.

## Cause (diagnosed by the coordinator)
Since TWIN-FE-PICK (ded33971, 12-19), the `p2_pick` build (mesh set `px2_2026-12-14`) reads its MidPlateV2 field from the
mesh-set variant `data/fe_fields/SliderBody_MidPlateV2/px2_2026-12-14/L1_cocking_MID_BR_pick_7075.json`
(`discover_fe_fields` returns it as `meta_rel`; `fe_fields.py` around line 1094 opens `base / summary["meta_rel"]`).
The test still rewrites the top-level `SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json`, which is now the
`px2_2026-12-17` field that `p2_pick` does not read, so the block stays the same. The signature check passes because
`fields_signature` sees every json in the folder; only the block check fails.

It surfaced only now because every test of the file is on the run's auto slow list
(`run2_state/slow_tests_auto.txt`), so the merge train's quick runs skip it; the background full suite caught it.

## Fix
In the test only: find the json to rewrite through the same lookup the build uses, not a hard-coded path. For
example, `F.discover_fe_fields(build="p2_pick", base_dir=fe_copy)` (or the mesh set the service's `p2_pick` answer
reports), pick the field `SliderBody_MidPlateV2` / `L1_cocking_MID_BR_pick_7075`, and rewrite `fe_copy / meta_rel`
(falling back to `<part_dir>/<case_id>.json` when there is no `meta_rel`, as `fe_fields.py` does). Then the test
follows the next mesh-set change on its own. Use the field id the block actually reports for line 244's lookup if it
differs; the asserted value `999.0` stays.

The test's intent stays: rewriting the field json a build reads must invalidate the signature and the FE block.
Keep every assertion (signature memo, fresh signature differs, `fe_scales` differs, gz bytes differ,
`ref_load_N == 999.0`). Loosen, remove or skip nothing; no expected number, threshold or timeout changes. Leave
`_make_15_fields` and the other tests alone unless they fail for this same cause (then the same lookup, said in the
handoff). No change to `px2_twin/` or `tools/` code: the server behaves correctly.

## Authority
A housekeeping test edit under Gabriel's 12-12 rule (COORDINATOR.md, the rule `run2/lock/5_test_edits.md` builds on):
"You can change stuff like that if it doesn't change the safety/intent of the project". Its examples include a
renamed data set; this is the same kind (the build reads a mesh-set variant now). No pinned number, limit or check
changes, so nothing here needs his word. Put the quote in a comment next to the edit and in the commit message.

## Tests
`tests/test_fe_live.py` is slow (all its tests are on the auto slow list); run it whole, alone, once at the end.
While iterating, run just the one test.

## Acceptance
- The whole of `tests/test_fe_live.py` passes alone on the branch, with no assertion, number, threshold or marker
  changed.
- The negative check: with the lookup kept but the rewrite of the read json removed (scratch copy, never committed),
  the test fails at the `fe_scales` assertion. Show the command and the failure line in the handoff.
- `docs/handoffs/FE-LIVE-TEST-1220.md`: a plain summary first (cause, fix), the negative check, and `## Decisions`.
