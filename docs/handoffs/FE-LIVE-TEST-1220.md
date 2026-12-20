# FE-LIVE-TEST-1220: test_fe_live's rewrite test follows the json p2_pick reads

## Summary
Main was red on `tests/test_fe_live.py::test_rewriting_field_json_invalidates_signature_and_block` at
`assert b["fe_scales"] != a["fe_scales"]`. Cause: since TWIN-FE-PICK the `p2_pick` build (mesh set
`px2_2026-12-14`) reads its MidPlateV2 field from the mesh-set variant
`SliderBody_MidPlateV2/px2_2026-12-14/L1_cocking_MID_BR_pick_7075.json` (`discover_fe_fields` reports it as
`meta_rel`), while the test still rewrote the top-level `SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json`
(now the `px2_2026-12-17` field). The folder signature changed, the FE block did not.

Fix (test only): the test finds the json to rewrite with `F.discover_fe_fields(build="p2_pick", base_dir=fe_copy)`,
picks field `SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075`, and rewrites `fe_copy / meta_rel` (falling back to
`<part_dir>/<case_id>.json` when there is no `meta_rel`, exactly as `compute_fe_scales` does). Gabriel's 12-12 quote
sits in a comment next to the edit. Every assertion, the `999.0` value and every other test are unchanged; no
`px2_twin/` or `tools/` code changed. The `fid` line moved up (same string) so the lookup and the final assertion
use one id; the duplicate line was removed. The lookup runs just before `sig_before` (see Decisions).

Tests (final edit): `tests/test_line_endings.py tests/test_fe_live.py` in one run, 11 passed (4 + 7);
`tests/test_fe_live.py` alone passed twice more (7/7 each).

## Negative check
Scratch copy `tests/_neg_fe_live_scratch.py` (deleted after the run, never committed): the lookup kept, plus one line
after it, `jp = fe_copy / summ['part_dir'] / (summ['case_id'] + '.json')`, i.e. the old behaviour of rewriting the
top-level json that `p2_pick` does not read.

```
python -m pytest "tests/_neg_fe_live_scratch.py::test_rewriting_field_json_invalidates_signature_and_block" -q -p no:cacheprovider -W ignore
>       assert b["fe_scales"] != a["fe_scales"]
E       AssertionError: assert {'format': 'px2.fe_scales', 'version': '1.0', 'mesh_set': 'px2_2026-12-14', ...} != {... same ...}
tests\_neg_fe_live_scratch.py:249: AssertionError
FAILED tests/_neg_fe_live_scratch.py::test_rewriting_field_json_invalidates_signature_and_block
```

Two other negatives tried and rejected as checks of the `fe_scales` line, recorded so nobody repeats them:
- removing the write entirely fails earlier, at `assert sig_fresh != sig_before` (nothing on disk changed);
- writing the variant's edited meta over the top-level file *passes*: the variant meta carries the active
  `glb_sha256`, so the top-level file stops being stale and becomes the one read. Not a fault of the fix.

## Decisions
- Lookup through `discover_fe_fields(build="p2_pick", ...)` rather than a mesh-set name taken from the answer:
  the service calls `compute_fe_scales(parsed, build=build)`, so the build argument is the same lookup the block
  uses and follows the next mesh-set change on its own. Alternative (hard-code the `px2_2026-12-14` path) rejected:
  it breaks again at the next mesh set.
- Negative check = old top-level rewrite with the lookup kept (see above), because it is the only variant that
  reaches the `fe_scales` assertion and reproduces main's red line.
- Lookup placed before `sig_before`, not between it and `sig_cached`. With the lookup first written between them,
  one standalone run of the file failed this test (its failure line was not kept; it passed on the rerun alone). Most
  likely cause: `discover_fe_fields` can take over 1 s on a busy PC, which expires the 1 s `fields_signature` memo that `assert sig_cached == sig_before` relies on. The
  original test had only a path join there; placing the lookup first keeps that window as short as before.
- `_make_15_fields` still reads the top-level json as a template only (it writes its own fields elsewhere); it does
  not fail and was left alone.
