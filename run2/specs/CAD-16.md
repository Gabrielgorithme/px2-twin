# Spec for CAD-16: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task CAD-16: Read-only CAD read: dowel material and carriage pin bore fits (for TRIG-22's pin fix)

Outputs named by the board: data/cad_snapshots/2026-12-02_dowels_fits.json (new file); ops/reports/CAD-16.md

- request CAD-1796174679 (CORE, from TRIG-22), boarded per Gabriel 2026-12-02 08:30 (request SUP-1796196717): material assigned to Fasteners/3mm/3x33 Dowel.SLDPRT, 3x27, 3x22 and 3x7.5 Dowel, with hardness or grade and any BOM/supplier note from the file properties; 'none assigned' is a valid answer and is said plainly
- the fit of the d3.0 PlateSliderV3 bores and the d3.1 midarm bores, with the tolerance if dimensioned, and whether each of the four slotted plates has room for a 6.2 mm slot (A3) with the wall left, in frame B
- read-only: ping first, no save, no configuration left switched, same proof as CAD-01; a new snapshot file, no edit to an existing one
- every value labelled as read from the CAD (measured on the model is not 'measured' in the North Star sense: say 'from CAD')

Notes: SUP 2026-12-02 08:35. Gabriel relaxed the freeze for this read; CAD loop on MSI is idle.

State at the end of Run 1: `audited`, 1 audit(s). Last note: audit #1 pass

Run 1 files on `main` (read the last audit first):
- `ops/audits/CAD-16.1.md` (8 kB)
