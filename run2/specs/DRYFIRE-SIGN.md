# DRYFIRE-SIGN: the dry-fire load with the string's wrap counted the right way, and what it does to every part

## Why
Twin review 12-24 (`C:/PX2work/scratch/twin_review/FINDINGS.md`, finding 4): past its straight line the string's wrap on the nock is added with the wrong sign, right where the dry-fire peak falls. SHOT-FREE-TIP saw the slip and did not re-run the dry fire. The review's re-run gives about 3 % more load (string 1671 -> 1724 N, cable 3401 -> 3501 N on its lumped model), and about 5 % at half the assumed string damping. "One dry fire with no yield" is Gabriel's real limit, and the new cam goes into his CAD next, so the load must be right first.

## Inputs to use, not re-derive
- The review's script `C:/PX2work/scratch/twin_review/assumptions/dry_zeta.py` and its output. Check it, don't trust it.
- `px2_twin/sims/shot_dynamics/model.py` (`leg_geometry`, damping at line 56), `ringdown.py` (`dry_fields`), `docs/handoffs/SHOT-FREE-TIP.md`.
- The load case: real cord EA 313 kN (Gabriel 12-22). Loads used today: string 1712 N, cable 3481 N per side.

## Lock lines
`run2/lock/2_build.md` dry fire; DESIGN_LOCK rule 1 (every number labelled, failures reported as they are).

## Steps
1. Prove the slip by hand on one position past the straight line (a drawing with the real wrap length), then correct it at its source. One test that failed before: the string's length is continuous and smooth through the straight line, and the energy balance closes.
2. The same correction for the shot if it can reach that range. Old against new for bolt energy, shot loads (1416 N), string clearance.
3. Dry fire again: limb E 35 and 37, cord EA 222.5 and 313, damping 0.025, 0.05, 0.10. Say which case is the design case and why; damping stays `assumed`. Do not choose the kind one.
4. Compare once with the string modelled as a chain (the converged model that was never run for a dry fire), if that costs under 30 minutes. If not, say so and give the size of what is unknown.
5. **What it does to the parts:** every part whose dry-fire u was above 0.85, old and new (scale with the load where the solve was linear and say so; solve again above 0.95): cam neck and string post foot (saved cam and CAM-TRACKS' shape), knob lip, limb clamps, cam axle, limb, string and cable. List what now yields.
6. Update the design load where it is typed (twin, checks, established note), pins old against new in the handoff.
7. Attack it: a second method or a subagent tries to break the sign and the size.

## Done when
The corrected dry-fire loads with their band stand in the twin, and a table says for every loaded part whether it still holds one dry fire without yielding.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Any CAD edit. Lowering his limit. If a part now yields, don't redesign it here: name the part, its u, and the smallest shape change you would try; the coordinator queues it.
