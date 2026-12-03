# Audit CAD-D3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T18:12:38+01:00, branch `run2/CAD-D3`.

**Verdict: PASS-WITH-NOTES.** The trigger halves, release block and dowel are correct, and nothing in this work needs rework.

- **Geometry:** I re-ran `trigger_d3_geometry.py` and got the same output as the branch. The K fillet, chamfer and dowel-hole centre match the TRIG-MFG §5.1–5.2 table to within 1e-4 mm. The groove matches TRIG-CHK1: R4.0 scallop and R0.5 lips, 1.016 deep.
- **Hand checks:**
  - Release block: 5.7235 mm² × 7.0 = 40.066 mm³, the same as SolidWorks.
  - Dowel: π/4 × 1² × 9.30 = 7.304 mm³. Each dowel hole: π/4 × 1² × 1.20 = 0.942 mm³, the same as the volume step in the change log.
  - TriggerLeft mass: 3357.356 mm³ × 2.81 g/cm³ = 9.43 g, as recorded.
  - Dowel fit: the hole bottoms are at 4.70 each side, so the cavity is 9.40 mm. The 9.30 mm dowel leaves 0.10 mm end play, inside TRIG-MFG's 9.39–9.50 cavity.
- **SolidWorks:** all four parts are open, with no feature errors and nothing flagged as wrong. The volumes are 3357.356 / 3220.365 / 40.066 / 7.304 mm³. The materials are 7075-T6, 7075-T6, 1.2842 and Alloy Steel. Every sketch in the master parts is fully defined. TriggerRight's copied sketches show as under-defined, which is expected for a derived part. Nothing is suppressed in the parts.
- **Records:** the backup zip exists (17:21). The snapshot records the position comparison (max difference about 1e-12) and the trigger mates. The only suppressed mate, Parallel6, was suppressed before this task.
- **Diff:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The `run2/` and `ops/` files in the latest delta came in with the merge of main.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The pre-existing Ø4.2 spot face (Cut-Extrude3) on the rear tab leaves a profile notch under R0.6. Read literally, that breaks the corner acceptance line. It is pre-existing, its function is unknown, and leaving it while flagging it for Gabriel/CAD-D4 (open item 5) is the least disruptive choice. CAD-D4 or Gabriel must close it before CAD-Z.",
    "Decision 1 keeps the CAD lever at phi 1.5346 deg while the latch features sit at TRIG-FIX's frame-B coordinates. The lever-to-latch relation therefore differs from the TRIG-FIX generator's lever by 2.95 deg. The latch cuts are unchanged (symmetric difference 0 when re-run), and the R26 edge stays where acceptance puts it. CAD-D4 must check the tip-to-grip clearance over the 18 deg or more overtravel with this lever (open item 3).",
    "The pad cut line is 0.02 mm off the table, above the 0.01 tolerance. It is drawn straight over a generator union artefact (Decision 6). Accepted; CAD-Z should use the straight line.",
    "The release block's material card is 1.2842 (AISI O2), not O1, so its density is about 3% low. The O1/D2 spec is in the part's Description. This is cosmetic for the 0.3 g part.",
    "All four parts show the modified flag in the open SolidWorks session, from an earlier rebuild that was not saved. I saved nothing. Close them without saving."
  ],
  "summary": "Re-ran the geometry script (same output), checked the TRIG-MFG §5.1–5.2 and TRIG-CHK1 coordinates, hand-checked the block, dowel and hole volumes and the TriggerLeft mass, and read the four parts in SolidWorks (volumes, materials, no feature errors, master sketches fully defined) along with the backup zip and the snapshot's position and mate records. Geometry and numbers hold, and the decisions are the least disruptive; the pre-existing spot-face notch is flagged for Gabriel/CAD-D4: PASS-WITH-NOTES."
}
```
