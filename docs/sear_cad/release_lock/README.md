# Sear release lock (SEAR-CAD, 12-18)

**Decision (Gabriel 12-18: "Let's do this then"):** grease or MoS2 film on the sear's nose dowel and pivot, and the
sear stays drawn as it is (no release geometry change). One slow-release bench check per build; de-cock only with the
cocking aid. The old DESIGN_LOCK rule rejecting oil on the nut-sear contact is superseded.

Why: the sear releases by lubricant plus shot momentum, not by geometry. Greased (dowel and pivot), the worst of 300
builds clears the lock by +3.7°; a slow push on dry steel can hang, which the bench check and the de-cock rule catch.
A real shot fires by momentum to about μ 0.45 (estimate).

An animated release page (private artifact) shows the lock and the fix for Gabriel.

## Files

`judge/` - the Fable judge's verdict, which this decision follows.
- `JUDGEMENT.md` - the judgement, re-judged in context (first part) and the first, margin-first judgement (kept below).
- `SEAR-CAD-addendum.md` - the judge's draft spec addendum (steps L1-L5); the spec's Coordinator note 2 is the version in force.
- `verdict_context.png` - the in-context verdict picture; `verdict.png` - the first verdict picture.
- `*.py` - the judge's scripts (exact kinematics `fast.py`/`kin.py`/`geom.py`, 300-build study `study.py`,
  `judge.py`/`jcalc.py`, pictures `pic.py`/`pic2.py`). Paths inside point at the run's worktrees.

`carbon/` - the Gemini Carbon review.
- `carbon_answer.md` - Carbon's raw answer; `summary.md` - the checked summary; `carbon_ideas.png` - its ideas (hand estimates).

`fable/` - the independent Fable review.
- `review_fable.md` - the review; `fable_ideas.png` - ideas against the lock bands; `geom_stuck154_zoom.png` - the
  stuck pose of draw 154 (nut edge under the dowel).
- `*.py` - its scripts (exact kinematics, 300-build study, ideas sweeps, dynamic estimate `dyn.py`, `latch_cad_branch.py`).
