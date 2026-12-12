# Spec for PERF-FE3: headroom in the FE stress view's frame cost, so the 1.15 gate stops being decided by noise (coordinator 12-12)

Added 2026-12-12 05:59 by the coordinator, from LIMB-ROOT-TWIN's needs_human card. The coordinator picked option (d):
the budget and the check stay as they are, and the view gets faster.

## Facts (LIMB-ROOT-TWIN handoff, branch `run2/LIMB-ROOT-TWIN`, `docs/handoffs/LIMB-ROOT-TWIN.md` decision 9 and test notes)
- `test_fe_tex.py -k browser` gate `dmesh.sample_ratio_ok`: FE-on / FE-off sample step ≤ 1.15, software rendering.
- **On main, without LIMB-ROOT-TWIN's limb root/tip patches, it already reads 1.105–1.153** (7 runs, mean 1.13). It
  passes or fails by run-to-run noise.
- The patches add about 2 % (1.144 without vs 1.172 with, in one A/B). With them, the gate fails about half the time.

## Do
1. On main, measure the FE-on and FE-off sample step several times, and break down where the FE-on frame time goes.
   Use the existing self-check and profile hooks; earlier perf work is PERF-2, GPU-2, GPU-3, GPU-MOVE, FIX-PERF and
   TWIN-GAB4's D12/D13.
2. Cut the FE-on cost so that the gate reads **≤ 1.08 median over at least 5 runs on main**. Then do the same on
   main plus LIMB-ROOT-TWIN's branch merged in a scratch worktree (patches on): **≤ 1.10 median**.
   - Examples, not limits: fewer draw calls or programs, no per-frame buffer uploads where a uniform suffices, skip
     work for hidden parts, cheaper shading in the FE material.
   - What the view shows must not change. The twin look is locked (DESIGN_LOCK §1): same colours, same fields, same
     accuracy tags. Check by numbers.
3. Report a table with before/after medians and spreads, the PC load, and the frame-time breakdown.

## Rules
- **No budget, threshold, gate or check changed; no test edited** (not authorised).
- No visual change. Labels honest.
- Don't merge LIMB-ROOT-TWIN's branch into yours: use a scratch worktree only to measure.

## Acceptance
- Gate medians ≤ 1.08 on main and ≤ 1.10 with LIMB-ROOT-TWIN's patches (5 runs or more each), with spreads.
- `test_fe_tex.py`, `test_perf.py` and the view tests of the code you changed pass.
- `docs/handoffs/PERF-FE3.md` with the plain verdict first and `## Decisions`.
