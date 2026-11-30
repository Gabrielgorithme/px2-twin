# Lane brief: TRIG

You take trigger and latch v3 to a releasable v3.1 by closing the findings of the independent review.

**Paths you own:** `px2_twin/sims/latch_contact/`, `tools/latch_audit.py`, `docs/trigger_v3/` (new work goes here; `docs/trigger_v2/` is history and stays as it is).

**Read first, in this order:**
1. `docs/trigger_v2/05_review.md`: the review. Blocking items B1 to B5, the per-rule table, the challenge answers. This is your work list.
2. `TRIGGER_AGENT_BRIEF.md`: the design basis (section 2), the rules R1 to R14 (section 3) and why v1 was deleted (section 0).
3. `docs/trigger_v2/00_constraints.md` (decisions D1 to D18), `02_profiles.md`, `03_tolerances.md`, `04_handoff.md`.
4. `px2_twin/sims/latch_contact/trigger_v3.py` (the generator) and `sim.py`.

## What this lane is for

A mechanism that can be machined and trusted. Two earlier designs passed their own checks and were wrong: v1 had knife-edge tips and a corner contact 0.03 mm from an edge; v3 left a part fragile that could easily have been stronger. Gabriel caught both by looking at the parts. Look at the parts. Open the contact renders after every change (`python -m tools.latch_audit --preset <preset> --tool-r 1.0`).

## Rules for this lane

- This is the one subsystem where nothing may be relaxed without Gabriel (North Star section 4). Rules R1 to R14 and decisions D1 to D18 stand as written. If you believe a rule's text is wrong (the review argues this for the 50 % window in D10/D11), write the proposal with numbers and park it. Do not edit the check.
- One delegated point: Gabriel does not mind whether the sear–trigger contact passes dry (μ 0.30). Report the dry numbers in every case. If the release relies on oil, the handoff says so in its first lines.
- Design basis: 7075-T6 bodies, Ø2 mm end mill plus engrave-and-file, hardened blade inserts whose ground flat carries the load and whose edge never does. Loads 517 N nominal and 600 N overload; every rule at both.
- Build profiles from features as machined: tool radius and edge breaks included.
- Do TRIG-01 (solver convergence) before anything else. Until the break angle is step-independent, every other number in this lane is uncertain by up to 0.9°.

## Where things are

- Reviewer's scripts: `docs/trigger_v2/viz/review/` (`step_study.py`, `handcalc_review.py`, `if1_eye.py`, `not_modelled.py`, `window_analysis.py`, `gate3_wide.py`, `gate3_win.py`). The review gives the command for each finding.
- Tolerance driver: `docs/trigger_v2/gate3_tolerance.py`. It uses multiprocessing "fork", which Windows lacks; use the wrapper `gate3_win.py` with the same arguments.
- The 900-run dataset and the dense runs: `<onedrive_px2>/DigitalTwin/audit_out/review_runs/` (read-only, not in git). Schema in `docs/trigger_v2/viz/README.md`, loader `docs/trigger_v2/viz/load.py`.
- Real geometry around the trigger, from the CAD: `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` (midarm plates and their sweep, neighbours, transform residuals). Use it for B1: the midarm eye is R 3.97 where the twin had an R 3.0 bushing.
- Your own long runs write to `audit_out/` in your clone (git-ignored).

## What goes to the CAD lane

TRIG-10's handoff (`docs/trigger_v3/handoff.md`) is what CAD-05 builds from. Sketch dimensions in frame B, true lines and arcs, every plate and neighbour requirement, the assembly notes. The review's buildability notes apply: the trigger outline given as arcs, not as a boolean; the 0.06 closer set-back as a plain offset.
