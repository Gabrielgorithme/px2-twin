# PLAY-SMALL-FAULTS: the animation self-test passes on both builds, and no stress program is first built in a shot

## Result (session 1, 2026-12-23)
Status: ready.
- `selftest=anim` passes on `p2_sized` and `p2_pick`. The limits (0.5 mm, 10 parts, 1e-9 mm) are unchanged.
- **Auditor first: one row of the self-test now compares differently (Decision 3).** The cable row was a third red row, on
  both builds, not in the spec. Its limit is the same and one check is added, but the row passes because of that edit.
- `p2_pick` limb: the mesh was wrong. It has no vertices from 47.6 to 97.8 mm along the free length, so a bent limb was
  one flat facet there. Worst at 72.8 mm, full draw: 0.555 mm, now 0.048. `p2_sized` limbs: same numbers as before.
- Sear and trigger: nothing to fix. The 12-22 part map (449a97dc) already moves both; 13 parts move, 12 on `p2_pick`.
- Stress programs: all three are built when the colours come on. None new after the break, 250 gr and dry.
- **Not verified:** `test_fe_tex.py::test_fe_tex_browser_selftest` (FE view, `p2_pick`, not in the targeted list) was cut
  off at my 590 s limit on a PC at full load, with no verdict. By reading, its program limits (4 and 5) hold with 3.
  The full suite must run it. Test time used: 27 min of 25.

## Numbers
All simulated drawing checks, one headless page run each, 2026-12-23.

| Quantity | Before | Now | Limit | Source |
|---|---|---|---|---|
| Moving parts, `p2_sized` / `p2_pick` | 13 / 12 | 13 / 12 | at least 10 | `selftest=anim` |
| Limb mid-plane off its line, `p2_pick`, worst of 4 | 0.555 mm | 0.048 mm | 0.5 mm | same |
| Same, `p2_sized` | 0.026 mm | 0.026 mm | 0.5 mm | same |
| Limb thickness drawn, `p2_pick` | 4.98 to 5.48 mm | 4.98 to 5.03 mm | CAD 5.00 mm | same |
| Cable points off the contract, `p2_sized` / `p2_pick` | 14.1 / 19.8 mm (start point) | 0 / 0 mm (post) | 1e-9 mm | same |
| Cable's drawn start off the knob eye's throat | not checked | 0 mm | 1e-9 mm | same |
| `p2_pick` limb vertices / open edges | 1117 / not counted | 1353 / 0 | closed | session script |
| Stress programs held / built after the break | 2 or 3 / 0 | 3 / 0 | 4 / 0 | `test_toy_fe.py` |

The old code did not build one after the break in my single real-page run either. It did leave `px2-fe-2` unbuilt while
cocked on one of two pages. The made-up page shows the fault every time: it fails without `_warm` and passes with it.

## Decisions
- 2026-12-23 Decided: halve the limb's edges longer than 20 mm once, in the rig (`animate.js` `splitLimb`); alternative a
  new mesh set for `p2_pick`; why: that would make its 91 stress fields stale. New vertices lie on the old facets and take
  the mean of their two parents' stress. `p2_sized` has no such edge.
- 2026-12-23 Decided: `FEStressView._warm` builds one material per kind of field in the catalogue; alternative compile each
  field as it loads ahead; why: that could still land in a shot. Cause: a field loaded ahead while its part showed another
  one was never compiled.
- 2026-12-23 Decided, **for the coordinator to confirm**: the cable row allows for the knob eye. Since TWIN-FIX4 (Gabriel
  12-11) a cable is drawn from the eye's throat, not the contract's post, so the old row could only pass before the eyes
  had loaded. Now the post is held to the contract, and the drawn start to the throat's definition, both at 1e-9 mm.
  The self-test waits for the eyes. The raw 14 to 20 mm is still reported (`start_moved_mm`).
- 2026-12-23 Decided: tests. `test_anim_selftest_passes` (both builds, marked slow, 60 to 96 s each),
  `test_no_fe_program_is_first_built_during_a_shot` (33 s), `test_fe_program_of_a_field_loaded_ahead_is_built_before_it_is_drawn`
  (a few seconds). Not `nightly`, so the targeted list runs them too.
