# Audit DRY-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-13T13:02:08+01:00, branch `run2/DRY-FIX`.

I found no C1 defect on `run2/DRY-FIX`. Verdict: **PASS-WITH-NOTES**.

**What I checked, and how**

- **Protected files and tests:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`, `docs/established/` or `manifest.json` was touched. The one code change, `tools/fe/api.py`, only lets the reader accept CalculiX's `PE` block as well as `PEEQ`. No check or threshold was changed.
- **Inputs are the real ones:** the governing load, Ts 3342.84 N at C E40 EA 270.2, is in `dry_loads.json` (`dry solved/stop`). The 7075-T6 values are Sy 503 and Su 572 MPa. I re-derived both CAD masses from their volumes at 2.81 g/cm³: 19036.1 mm³ gives 53.49 g and 15594.1 mm³ gives 43.82 g. Their difference, 3442.0 mm³, matches the FE model's added volume of 2 × 1720.3 mm³.
- **Tensioner T6 numbers recomputed from the T6 L0/L1 records in `dry_fix_tens.jsonl`:**
  - Wing at C, worst corner: 147.7 MPa/kN × 3.3428 kN = 493.7 MPa, margin 1.02.
  - Wing at C, nominal string: 147.7 × 3.099 = 458 MPa, margin 1.10.
  - Wing at (b): 112.1 × 3.257 = 365 MPa, margin 1.38.
  - Root at C: 224.8 × 3.3428 = 751 MPa, margin 0.67.
  - The superseded T2 figure checks out (145.3 × 3.3428 = 486 MPa) and so does today's wing (240.7 × 3.3428 = 805 MPa).
- **Mesh convergence on T6, L0 → L1:** the governing wing peak moves −1.7 % and the slot-end peak −1.4 %. The 0.3 mm refinement balls sit on both peaks.
- **Load model:** in `root_fe.loads` the knob couple is scaled so the moment about the cable point is held at the cable height. The residual moment along the hinge axis is −25 N·mm on L0 and −192 N·mm on L1, against 5800 N·mm applied. With the cable kept at z 20, the moment arm grows when the wing gets thicker, which is conservative.
- **Knob fit and clearance:** the knob-fit and clearance JSON files back the M6x20 screw (5.0 mm engaged; empty 3 mm search lists mean nothing is close) and the 1.65 mm gap to the slider out-plate.
- **My own sanity check (Neuber hand estimate, not solved):** at the unstopped band top the cam's elastic peak is 867.5 MPa. On the bilinear curve that gives about 521 MPa and 1.3 % plastic strain, under the 3.5 % break limit. The T6 root at 751 MPa elastic gives about 0.8 %. So the "no break" verdict holds at the band top, which was only superposed, never solved elastic-plastic.
- **Other spot checks:** cam 503 / 719.6 = 0.70 and clamp 503 / 305.1 = 1.65 match the handoff. Gabriel picked accepting a permanent mark (his 11:50 answer), so it is his decision, not one the builder made for him.

**Notes (none blocks)**

1. **The new plain summary leaves out the Tensioner root.** At knob C the root still yields: 751 MPa, margin 0.67. That is about 6 % above today's 705 MPa, and about 5.6 % above wing-only (T5) on the same mesh, even though the larger round is more than 15 mm away. That points to about 5 % mesh noise at the root. Gabriel already accepted a mark there, so nothing changes, but the summary should say it.
2. **T6 has not been built in the CAD.** After the R10.45 change, `Chamfer1` loses its edges and must be re-picked. T6's +1.15 g comes from the FE model only, and the CAD check is still listed as a next step.
3. **The Tensioner's fold capacity at C was only proven on today's part,** at 3431 N or more. That is just 1.03 times the 3343 N band-top load. T6 was not re-probed. A thicker wing should not lower it, but there is no number behind that.
4. **LimbClamp, two open points.**
   - The no-break answer at the sharp blind-bore step depends on the mesh (2.4 % → 5.5 % plastic strain). It stays open until an R0.3 or larger corner goes on the drawing and gets one elastic-plastic solve.
   - The wall at C E40 (margin 1.53) is on one mesh only, though far from 1.
5. **The cam's band-top corners are superposed and extrapolated** (Ts 3343 N from solves at 2749 and 1574 N). That is acceptable only because every one of them fails clearly, at 0.58–0.70.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Plain summary (continuation 3) omits the Tensioner root: T6 root at C E40 EA 270 is 224.8 MPa/kN -> 751 MPa (margin 0.67), ~6 % above today's 705 and ~5.6 % above T5 on the same L1 mesh for a change >15 mm away (root mesh noise ~5 %); covered by Gabriel's accepted mark but should be stated in the summary.",
    "T6 is not CAD-verified: Chamfer1 loses its edges after Sketch10 D3 10.45 and must be re-picked; T6's +1.15 g comes from the FE model only (disclosed, Next step 2).",
    "Tensioner fold capacity at C was proven only for today's part (>= 3431 N, 1.03 x the 3342.8 N band-top Ts); T6 was not re-probed. Low risk, but there is no number behind it.",
    "LimbClamp: no-break at the sharp blind-bore step stays mesh-dependent (2.4 -> 5.5 % PEEQ); needs the R0.3 drawing note plus one EP solve. Wall at C E40 (1.53) is on one mesh.",
    "Cam band-top corners are p1 superposition extrapolated to Ts 3343 N from the solved 2749 / 1574 N pairs; acceptable only because every one fails clearly (0.58-0.70). Auditor's Neuber hand check at 867.5 MPa elastic gives ~1.3 % plastic strain < 3.5 %, so no-break holds."
  ],
  "summary": "Recomputed every recorded fact from dry_fix_tens.jsonl (T6 L0/L1: 147.7 MPa/kN x 3.3428 kN = 494 MPa, margin 1.02, L0->L1 -1.7 %), dry_loads.json (Ts 3342.84 N), the CAD volumes x 2.81 g/cm3 (53.49 / 43.82 g) and the knob-fit / clearance JSON; checked the root_fe couple load, the protected paths (untouched), the api.py change (harmless), and did a Neuber hand check of no-break at the band top. Numbers and convergence hold; notes only: the plain summary omits the root yield at C, T6 is not CAD-built, the clamp bore-step no-break is open. PASS-WITH-NOTES."
}
```
