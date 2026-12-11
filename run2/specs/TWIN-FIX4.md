# Spec for TWIN-FIX4: the twin follow-ups from TWIN-GAB4's audit, in one pass (coordinator 12-11)

Added 2026-12-11 by the coordinator. These are display and accuracy follow-ups found by TWIN-GAB4's builder and its
audit (`run2_state/IDEAS.md` 12-11, TWIN-GAB4 entries). They are batched to save merge time.

## Do
1. **Sear, trigger and release block at latch samples 127–129** (p2_sized):
   - The nut holds the string there, but latch_contact does not evaluate N_ns_N / N_st_N. The fields show 0
     "unloaded", while `cycle_adapters.py` says the sear reaction exists.
   - Evaluate the contact there, so the fields carry the real load.
   - Fix the reason text and the TWIN-GAB4 handoff line ("before the latch closes the nut is open").
   - The cycle peak 0.352 must not change; say if it does.
2. **Cheaper `/api/fe_fields/scale`** (compute_fe_scales takes 1.8–4.7 s in-process under load): cache or precompute
   it, so the FE self-check's fallback path no longer depends on server speed. Gates unchanged.
3. **Cable post from the CAD:**
   - The twin's draw_force `secondary_post_B` (−188.187, 27.677) is about 11 mm from the CableKnob centres in the mesh
     (−190.50, ±38.50).
   - Re-read the post from the current CAD. This moves the cable geometry downstream.
   - Report before/after for draw force, latch force, stored energy, bolt speeds, limb strain and every check that
     moves.
   - If any check crosses its limit, stop with `needs_human` and the numbers. Don't switch it.
4. **String end eyes round the cam posts** (primary end eye, cable H1 eye; CAD-STR, in the cam frame). This is a
   visual addition that Gabriel asked for in TWIN-GAB4 item 1 (strings round the cams), so it is allowed in the default
   view.
5. **[Only if the coordinator adds Gabriel's quoted word here] Test edits:** none yet. Do not edit any test.

## Rules
- The twin look is locked (DESIGN_LOCK §1): nothing else visual changes by default.
- No threshold, gate or test changed.
- Labels honest.
- No test sprawl: at most one small check per item.

## Acceptance
- Items 1–4 done with numbers.
- `docs/handoffs/TWIN-FIX4.md` with the plain verdict first and `## Decisions`.
