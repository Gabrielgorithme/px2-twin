# Spec for TWIN-CHK: stale twin checks and payload gaps found by the interface survey

Added 2026-12-04 by the coordinator, from the TWIN-UI design survey (the UI agent reports sim problems but never patches them in the display). Every item: fix it at its source (the check, the effort row, the contract), keep the change additive to cycle contract 1.2.x, and say before/after numbers in the handoff.

1. **shot_energy_bolt_floor** warns at 9.74 J because it assumes 65 % efficiency. Both shot models give about 91 % (12.6-14.3 J at the bolt, floor 11 J). Use the simulated efficiency (or the shot's own bolt energy) instead of the assumption.
2. **draw_strain** compares 0.763 % with an old 1.5 % limit; DESIGN_LOCK and limb_strain_target use 0.77 %. Align it (one limit, one source).
3. **Effort rows for Ø3 dowels** (lever crank pin and every other dowel row) still use generic alloy steel 620 MPa; DESIGN_LOCK 12-04 06:45 says hardened ISO 8734 (about 1300 MPa). Update the allowables and their source text.
4. **Code register** (`data/validation.json`): 7 of 8 sims show "code changed since audit" and slider_beam was never audited; it doesn't reflect the Run 2 audits in `docs/established/`. Make the register say honestly what was audited at which code version (re-hash where the audited code is unchanged in substance; mark the rest open with the reason). Don't mark anything validated: validated = bench-tested (DESIGN_LOCK).
5. **Dry fire:** `v_nock_mps` is 0 in the payload (known since TWIN-9). Fill it from the shot model or state why it's undefined.
6. **Release seam:** during "release" the string creeps 12.6 mm forward, then jumps back 14.6 mm at launch (TWIN-5 seam). Make the release and launch phases continuous in string position, or explain the physics and mark the seam in the payload so the display can show it honestly.
7. **Sear engagement depth** is computed by the latch sim but not exported: add it to the cycle samples (additive), with units and source.
8. **Forked sear rings** are missing from the cycle data, so the nut contact sits 2.4 mm off the sear outline; export them (TWIN-UI added a read-only `/api/twin/latch_geometry` route on its branch: don't conflict with it, extend the contract instead).

Rules: simulations' physics unchanged unless an item is a real bug (then say so plainly); tests updated only where a check's limit was stale, with the source of the new limit. `docs/handoffs/TWIN-CHK.md` with `## Decisions`.
