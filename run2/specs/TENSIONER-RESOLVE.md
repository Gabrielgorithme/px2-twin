# TENSIONER-RESOLVE: the Tensioner has converged stress numbers on the part as it is in his CAD

## Why
MARGIN-SWEEP (12-20, `docs/margin_sweep/REPORT.md` "Stale rows"): every Tensioner FE row was solved on the old
15 747 mm3 part; his CAD is 19 773 mm3 (T6 wing). No number exists on the part he will cut. Audit 12-21 (notes
triage 1.3, rules ledger "what this changes" 3).

## Inputs to use, not re-derive
- Geometry: `docs/fe/inputs/Tensioner_2026-12-20.step`. First confirm its volume is 19 773 mm3 (+-0.5 %) and that the
  Tensioner hash in the latest `data/cad_sync` record (CAD-RESYNC-1220, 12-21) matches the part the STEP came from
  (or that the part was not saved after 12-20). If not, stop and park: the export needs SolidWorks (CAD read-back first, 12-18).
- Recipe: `docs/tens_root/root2.py`, `root_fe.py` (supports, knob bearing load, mesh refinement), TENS-ROOT2 handoff.
- Loads: knob at (b) (lock 7, "Cable Tensioner kept", 12-16/17). Shot: 190 gr, E37, Ts from the twin's shot table
  (about 1349 N, label its source). Dry fire: peak Ts/Tp at EA 222.5 and EA 272 kN (top of the real band,
  `run2_state/STRING_EA_2026-12-10.md`) from the twin's dry-fire path (DRY-LOADS); no dynamic allowance here
  (DRYFIRE-EA-LOAD adds it).
- Allowables: 7075-T6 460 MPa static minimum, 338 MPa fatigue at 25 000 cycles (lock rule 24, `docs/audit_next_run/material_7075.md`).

## Lock lines
`run2/lock/2_build.md` "Dry fire"; `run2/lock/7_order_and_later.md` "Cable Tensioner kept"; DESIGN_LOCK "Precision".

## Files
- Read: above.
- Change: a new `docs/tens_resolve/` (script, results JSON); `data/fe_fields/manifest.d/TENSIONER-RESOLVE.json`;
  `docs/handoffs/TENSIONER-RESOLVE.md`.
- Must not change: his CAD, `docs/margin_sweep/REPORT.md` (the coordinator updates it from the handoff), twin fields
  (TENSIONER-FIELD).

## Steps
1. STEP check (volume, hash): a two-line table.
2. Solve the three cases on Winder through `tools/fe`, one batch.
3. Two-mesh convergence where u >= 0.6, < 5 % at the governing spot; below 0.6 one mesh, labelled.
4. Table: case, spot, MPa, u, converged yes/no, 3 significant figures, old row beside it.
5. One line on the M4 mount joint: slip or not under the dry-fire load (hand check, labelled `assumed` or `simulated`).

## Done when
The three rows exist on the 19 773 mm3 part, labelled, with old vs new. Shot judged on fatigue (338), dry fire on
no yield (460).

## Size and budget
- Size: 1.25 agent-hours.
- Test budget: 10 min (no package code changes expected).
- Memory class: heavy (FE solve on Winder; local fallback only under 3 GB).
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
Any row above u 0.85: report with a picture of the spot, propose nothing to his CAD (geometry changes are his, G4).
No twin field export.
