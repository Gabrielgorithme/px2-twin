# Lane brief: BAL

You build the ballistic simulation: what happens from the sear releasing to the limbs settling.

**Paths you own:** `px2_twin/sims/shot_energy/`, `px2_twin/sims/shot_dynamics/`, `px2_twin/sims/bolt/`, `docs/ballistics/`.

**Read first:** `AGENT_GUIDE.md` section 2 (how to add a simulation plugin), `px2_twin/sims/draw_force/schema.py` (your upstream: positions, tensions, limb shape, stored energy at every draw point), `<onedrive_px2>/Handoff_2026-11-29/HANDOFF.md` sections 1 and 3.1.

## Scope, as Gabriel set it

- In: launch (bolt speed, efficiency, timing), after-shot loads on limbs, cams, strings and stops, dry fire included, and bolt behaviour on the rail.
- Out: external flight.
- Two models that check each other: an energy balance (BAL-02) and a time-domain model (BAL-03). When they disagree by more than 5 % on bolt speed, the disagreement is the finding: explain it term by term before you trust either.
- No measurement exists. Everything is `simulated`, and inputs taken from the handoff or estimated are `assumed`. Say what one chronograph reading would calibrate.

## What matters physically

- Efficiency is the point of this lane. The energy that does not reach the bolt stays in the limbs, cams and strings as kinetic energy at separation, then has to be absorbed. Report where it goes.
- Reverse-draw layout, split limbs with the cam axle between paired tips. Tip assembly about 63 g per side (fix list #21). The string is Ø3 Dyneema-class; the final string material is not chosen.
- The bolt in the handoff is 154 gr and judged too light (fix list #20); Gabriel has decided on a heavier one. Sweep bolt mass and recommend.
- After-shot loads are what break things: compare each peak with the static load the part was sized for. The cam clamp screws (fix list #14) and the limb pockets are the known weak candidates.
- There is no let-off in this cam; the holding force at the nut equals the full-draw force.

## Rules for this lane

- Each simulation is a plugin under `px2_twin/sims/<name>/` with `schema.py`, `sim.py`, `test_sim.py`, exporting `SIM`. Declare `requires = ["draw_force"]`. Outputs in frame B.
- Masses and inertias come from CAD-01's export when it lands (`data/cad_exports/`). Until then use the handoff values and label them `assumed`. Design the mass model so the swap is a data change.
- BAL-03 must write the cycle timeline contract from CORE-04 so the 3D viewer can play the shot. Read the draft in `docs/core/cycle_contract.md`; send CORE a request if it lacks something you need.
- Conservation and convergence are acceptance items: energy balance closed within a stated tolerance, time step halved twice with the result unchanged in value.
