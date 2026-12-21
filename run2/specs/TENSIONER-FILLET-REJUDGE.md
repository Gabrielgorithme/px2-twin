# TENSIONER-FILLET-REJUDGE: the Tensioner's stress rows are on the part as Gabriel left it, with his 3.5 mm root fillet

## Why
Gabriel added a 3.5 mm fillet at the root corner himself on 12-21, after TENSIONER-RESOLVE found that edge sharp (u 0.85-1.02 at the dry-fire true peak, singular). TENSIONER-RESOLVE's rows are therefore on an old shape.

## Inputs to use, not re-derive
- His file `Components/Tensioner.SLDPRT` was saved 12-21 19:49, SHA-256 05578259ecd9... (TENSIONER-RESOLVE solved c86d93de..., 19 772.8 mm3). The fillet's radius and place are his words, not read back yet: this task reads them.
- Model, loads and scripts: `docs/tens_resolve/` (`cases.py`, `loads.py`, `loads.json`, `geom.py`, `report.py`), `docs/handoffs/TENSIONER-RESOLVE.md`. Five load rows, Ts 1349 / 1466 / 1661 / 2798 / 3117 N (simulated).
- Old results to show beside the new: wing 108.5 MPa/kN (converged), root 125.6 (0.6 mm off the edge, converged) to 149.9 MPa/kN (at the edge, singular).

## Lock lines
`run2/lock/6_solidworks.md` (read-only use; "Floor fillets have no upper radius limit", 12-21); DESIGN_LOCK "Precision".

## Files
- Read: above; the Tensioner through SolidWorks, read-only
- Change: `docs/tens_resolve/fillet/` (new: STEP, results, picture), `docs/fe/inputs/Tensioner_<read date>.step` and its row in `data/cad_sync/derived.json`, `docs/handoffs/TENSIONER-FILLET-REJUDGE.md`
- Must not change: any CAD file; the 12-20 STEP; `docs/tens_resolve/results.json`; twin fields (TENSIONER-FIELD)

## Numeric rules
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)
- Ledger #28, real limit: one dry fire, no yield and no fracture; its load case waits for Gabriel (G3)

## Steps
1. Read the part back: hash, volume, every fillet radius and edge near the root corner (block side y 10.5, plate underside z 17.9), and any other change since the 12-20 export. Output: a table, old against new.
2. Export the STEP with the selection cleared; its volume matches SolidWorks within 0.01 %.
3. Re-solve wing and root on it, two mesh densities where u >= 0.6. Output: MPa/kN per spot, with convergence.
4. Scale to the five load rows. Output: old against new table and one picture of the root corner.
5. Check that the fillet clears its neighbours on the current exports (riser, screws, cable, knob). Output: smallest gap in mm.

## Done when
The read-back names the real radius; five rows exist on the hash read in step 1, each labelled, root converged or its reason stated; old vs new shown.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: read (measure and export; saves nothing)
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
Any row above u 0.85: finish the table, then park (`needs_human`) with the picture. The file changes again during the task, or the fillet is not there: park. No CAD change.
