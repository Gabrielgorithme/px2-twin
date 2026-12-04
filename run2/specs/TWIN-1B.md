# Spec for TWIN-1B: bring the twin build up to the drawn design, so every check tells the truth

Added 2026-12-04 01:45 by the coordinator, reviewing TWIN-1.

## Why
`run_build("p2_pick")` (TWIN-1) reproduces STR-03 and BAL-04 exactly, but its target checks show 3 FAIL and 6 WARN. TWIN-1's handoff explains each one, and several come from the build definition or check limits lagging behind the design as drawn, not from the design itself. The 3D twin colours parts by effort and shows these checks (TWIN-4, TWIN-8, TWIN-10). A stale check would paint a part red for a problem that doesn't exist, or green over one that does. Gabriel's goal is a twin where every simulation is correct.

## Each item: decide stale or real, with evidence, then act
1. **`rear_pin_bending_loose` FAIL, 844 MPa against 500.** The build uses the old Ø3 rear pin. CAD-C drew TRIG-22's recommended **Ø5 pin**, with the rear stop on the mid sliders (`docs/handoffs/CAD-C.md`: Ø5 passes, margin 26–51 %). Put the drawn pin (Ø5, and its supports as CAD-C built them) into the build definition, then re-run. Expected: PASS with CAD-C's margin. Explain any difference.
2. **`latch_nut_sear_stress` WARN, 1414.5 MPa against 450.** The 450 MPa limit is for a 7075 nut. The nut is now one-piece hardened steel at 58–61 HRC (TRIG-NUT, DESIGN_LOCK §3), and the contact allowable is R9a 3000 MPa (TRIG-NUT, TRIG-CHK1). **The coordinator authorises changing this one limit** to the steel nut's allowable, citing TRIG-NUT. Keep the old limit available for the 7075 test trigger: a build-level setting, not a deleted value.
3. **`stow_lever_floor` FAIL, −7.71 mm against −2.4.** TWIN-1 calls it pre-existing on the preset's lever geometry ("lever reshaped in CAD Step 7"). Read the lever as drawn now (the latest CAD snapshot, or `docs/cad/` logs; no SolidWorks). If the build's lever is stale, update it and re-run. **If the drawn lever really goes 7.71 mm below the floor, it's a real finding:** report it plainly with the pose and the clearance; don't change the limit.
4. **`latch_convergence` FAIL**, 2 mismatches at half step: min push 35.83° against 32.93°, the break at a bin edge. Find whether a finer step or a bin change converges it (break, N_ns and N_st are already identical). Report the converged value. Don't switch the check off.
5. **The WARNs:** `lever_full_draw_angle`, `shot_energy_bolt_floor` (Gabriel's accepted shortfall), `bolt_spring_reaches_bolt`, `bolt_string_clears_guide`, `latch_physical_validation`. For each, one line: stale, accepted, or real, with its source. Fix only the stale ones.
6. **Also, from the CAD-TOOLS scan:** the cam mass is 17.34 g with the groove fillets restored, against 16.82 g used so far. CAD-FIX restores them. Check whether the build uses the cam mass or inertia. If it does, give the effect of +3.1 % on bolt speed and loads, and use the CAD-FIX value once it's on main. **Don't wait for CAD-FIX:** state the delta.

7. **TWIN-4's effort model** (parts' stress / allowable) started before this task existed. If it's on main when you start, make its limits match your changes: the steel nut allowable, the Ø5 pin. List what changed in the handoff.

## Rules
- The STR-03 and BAL-04 reproduction tests must still pass. If a stale input changes a reproduced number, keep a `p2_pick_strbal` definition that still reproduces the old files, and make `p2_pick` the drawn design. Explain both in the handoff.
- No other check limit is changed. No test is weakened.
- No SolidWorks. Read the CAD through snapshots and logs.

## Output
`docs/handoffs/TWIN-1B.md`: a table with check, before, after, stale / real / accepted, evidence, action; any real finding stated plainly at the top; `## Decisions`.
