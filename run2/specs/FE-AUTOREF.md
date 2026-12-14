# FE-AUTOREF: the FE tools refine the mesh by themselves

Gabriel 12-13 (side chat, on automatic mesh refinement): "Yes go ahead and have it queued".

Why: today the biggest manual, repeated step in an FE study is aiming the refinement tubes at the hot spots by
coordinates. Every shape change that moves a peak needs an agent to notice it and re-place a tube. That is a large part of
why FE-1212 took 13 trials, and why FE-CAM once under-read the H1 root by 14-16 %.

## Goal
`tools/fe` refines the mesh by itself where the stress needs it, so a new shape needs no hand-placed tubes.

## Scope
- An opt-in solve mode, `fe.solve(case, adapt=...)` (or the closest fit to today's API), that loops:
  1. solve;
  2. estimate the error per element (stress gradient, or a ZZ-type recovery error);
  3. build a gmsh background size field that refines there, within a minimum h, the memory cap (about 3 GB a script on
     this PC; CLAUDE.md) and Winder's one solve at a time;
  4. re-solve.
- It stops when the peak inside `peak_in` changes by 3 % or less between the last two rounds. That is also the
  two-density check.
- It detects singular sharp corners (a peak that keeps rising as h shrinks) and reports them as not_converged instead of
  chasing them.
- It keeps the input-hash cache for each round.
- It is off by default: existing cases and cached keys must not change.

## Proof
1. The textbook checks in `tools/fe/test_fe.py` still pass. The Kirsch hole and a fillet with a known Kt converge to the
   right value with no hand-placed refinement.
2. With all hand tubes removed, re-run FE-1212 trial 13's shot case (key 7d722f28235479d0; read it from main once FE-1212
   has merged, or from `run2/FE-1212`) and one FE-CAM case. Both must reach the same converged peaks (within 3 %) in the
   same places. Report the time and memory against the hand-tuned runs.

## Rules
- No change to any limit, threshold or test expectation. New tests may be added.
- Winder until 12-15 17:00 (`fe_cache/_winder_queue/winder_away.json`), one solve at a time through the runner. FE-MOVE3
  shares it. Afterwards, this PC under the memory rules and the lock file `C:/PX2work/fe_cache/heavy_solve.lock`.
- FE-1212 and FE-MOVE3 don't touch `tools/fe` today. Merge main before you hand in.
- `docs/fe/CALCULIX.md` gets a short "Adaptive refinement" section. `docs/handoffs/FE-AUTOREF.md`: a plain summary first,
  then `## Decisions`.
