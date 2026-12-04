# Audit TENS-ROOT2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T08:37:29+01:00, branch `run2/TENS-ROOT2`.

The Tensioner redesign holds up, with notes. Nothing blocks.

- **The results reproduce.** I reran `report2.py` against `fe_runs2.jsonl` and got a byte-identical `report2.json`. Every figure the builder wants recorded matches the file it names: the worst case is the wing at 445 MPa, margin 1.13 (knob 2 mm down the take-up leg at (c)); (b) is 1.56; dry fire stays below yield up to EA 361 kN; the rear stop margin is 2.16.
- **The FE has converged.** Every reported peak changed by less than 5 % on the last halving, the largest by +3.2 %. Where a peak moved between meshes, I compared like with like and the change was +0.3 %. There were six FE runs, as the spec allows.
- **The geometry checks out by hand.** The R9.45 arc about L matches both of its end points to 9.449 mm. The rear edge comes out at 75.39°, the connecting line at 4.60 mm and 183.86°, and the ligament round L at 6.40 mm. The AS-SIZE bearing and shear-out rows recompute to 90 and 51 MPa, margins 5.6 and 5.7.
- **The acceptance lines are met.** Both settings pass in 7075-T6. The dry fire at the cam's limit (EA 266 kN at (c)) reaches 413 MPa against a 503 MPa yield. Every function is listed and none is lost. The smallest internal corner is R1.5 against the R1.1 rule. The two flat set-ups are named, and the CAD change list and the AS-SIZE rows are there.
- **Nothing was weakened.** The default geometry functions are unchanged, so earlier results stand. No test changed, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.

Notes for later (none affects a pass/fail on this task's acceptance):
1. **Life over 10⁵ shots at (c):** the wing's margin is 0.81 at (c); (b) passes at 1.28. It is outside the acceptance and the handoff says so, but the coordinator should carry it to Gabriel or a follow-up task before (c) is ever built.
2. **The bearing-zone peak is left out of the margins:** 331 MPa per kN, about 606 MPa at a shot, with the knob 2 mm down the leg. It sits at the edge of the modelled load patch and grew 10 % on the last halving, so treating it as a model artefact is reasonable. But in that position the cable pulls almost straight along the leg, so the knob is held by the M6 clamp friction. The handoff states this but does not size it. A rough check (about 11 kN of preload, μ 0.15 on two faces, about 3.5 kN of grip against 1.83 kN) says it holds. It should be written down.
3. **Memory:** the finest run peaked at 3.14 GB against "about 3 GB". The handoff records it.
4. **Side set-up:** the M4 cross hole still needs today's on-its-side set-up. It is an unchanged feature, but Gabriel's flat-machining rule in DESIGN_LOCK section 6 says no side milling, so CAD-A3 should list it.
5. **Hand-check input:** the new rear-stop FE figure in `wing_hand.py` (209.3) comes from the coarser mesh, not the finest. It does not change anything.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "10^5-shot life at (c) is 0.81 (wing, knob 2 mm down the leg); outside this task's acceptance and disclosed in section 8, but the coordinator must carry it to Gabriel or a follow-up task before (c) is built.",
    "Bearing-zone peak with the knob 2 mm down the leg is 331 MPa per kN (about 606 MPa at a shot); it sits at the edge of the modelled load patch and grew 10 % on the last halving, so excluding it is reasonable. The knob there is held by M6 clamp friction (cable almost along the leg); the handoff states this but does not size it. A rough check (~11 kN preload, mu 0.15, 2 faces, ~3.5 kN vs 1.83 kN) says it holds; record it.",
    "The finest FE run peaked at 3.14 GB against 'about 3 GB'; disclosed in Decisions 9.",
    "The M4x30 cross hole still needs today's on-its-side set-up; an unchanged feature, but CAD-A3 should list it against DESIGN_LOCK section 6's no-side-milling rule.",
    "wing_hand.py's new rear-stop FE figure (209.3) comes from the L1 mesh, not L2; immaterial."
  ],
  "summary": "Reran report2.py from fe_runs2.jsonl (byte-identical), checked convergence (largest last-halving change 3.2 %) and every recorded figure (445 MPa / 1.13, EA 361 kN, rear stop 2.16), and checked the T2'' arcs and tangents and the AS-SIZE bearing and shear-out rows by hand. Nothing is weakened and no protected path is touched; all acceptance lines are met: PASS-WITH-NOTES."
}
```
