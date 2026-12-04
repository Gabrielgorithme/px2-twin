# Audit TWIN-4 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T02:42:57+01:00, branch `run2/TWIN-4`.

I'm passing this with notes. Every number I checked against its source reproduces, and nothing I found would change a part, a design choice or a pass/fail at the states the handoffs printed.

**What I checked**
- **Files:** the branch only adds six new files. Nothing existing is edited and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` is touched.
- **Cam rows:** the R0.2 factors match the finest-mesh results in the cam FE files. The post root gives 0.60311 × 679.0 = 409.5 MPa at a 154 gr shot (u 0.814) and 517.7 MPa at dry fire EA 300 (u 1.029). The meshes were halved and agree within about 1 %.
- **Hand formulas, recomputed myself:** cam bore shear-out F/(2·4.5·8.4) gives k 0.013228 ✓. The axle pin, loaded over the 8.4 mm cam width on a 17.2 mm span, gives k 0.1533 ✓. The two shear allowables are 0.577 × 503 and 0.577 × 276 ✓.
- **Latch numbers:** nut riser 669.1 / 763.5 = 0.876 ✓, R9a 2883 / 3000 = 0.961 ✓, trigger cheek 256.6 / 290.4 = 0.884 ✓.
- **Superseded facts:** 378 MPa for the R0.25 post root and ear-root u 0.445 for the Tensioner both check out.
- **Limits:** the strain limit 0.77 %, the iglidur limit 60 MPa and the pin limit 500 MPa match the pick preset and DESIGN_LOCK. The limb row reads 1.00 at 0.770 %.
- **Missing loads:** a missing or NaN load returns no value rather than zero, and a negative load is taken by magnitude.
- **Tests:** there are no skips or loosened tolerances. The only rows the test leaves out are the five AS-SIZE alternatives that were not chosen.
- **Convergence:** the nut riser value 776.5 is TRIG-NUT's finest mesh, and it still moves about 5.6 % between the last two meshes. That belongs to TRIG-NUT, not this task.

**Notes (none block)**
1. **The nut reads u 1.017 at the 600 N latch limit.** The model applies the 763.5 MPa fatigue limit at every load (Decision 5). At 1039.6 N that puts the nut over 1, while TRIG-NUT's static check at that load passes (776.5 vs 1000, u 0.78). Taking margin is the builder's call, but neither doc gives the 1.017 figure, so a later task could read it as a failure. Either print it with the explanation in `effort_model.md`, or apply the fatigue row only up to the 517 N service level.
2. **The tilted R9a contact only shows at the named states.** At any other latched load the nut uses the aligned contact row, which reads about 30 % low. For example, at N_ns 500 N the riser gives u 0.49, while the tilted contact would be about 0.78. It never hides a failure, because the tilted value stays at or under 0.961 up to 600 N. It should be written down for the colouring tasks.
3. **The row count in the recorded fact is wrong:** `rows.json` has 52 rows of which 42 are active, not 43 (7 R0.25 cam rows and 3 Tensioner rows are reference rows).
4. **The "highest utilisation" fact needs scoping.** It should say "highest at the 154 gr shot (AS-SIZE loads)". The latch rows (0.876, 0.961, and 1.017 at 600 N) are higher.
5. **The two `cases` rows have no `k` field.** These are the limb-root crown pressure and R9a at 1.3 mrad. Their per-state values replace the factor, which fits the acceptance line but differs from its wording.
6. **Both axle-pin rows stay active** (library steel 620 MPa and hardened dowel 1300 MPa). The lower allowable governs, which is conservative and correct for now.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Nut: Decision 5 applies the 763.5 MPa fatigue limit at every load, so utilisation() gives nut u 1.017 at the 600 N latch limit (N_ns 1039.6) while TRIG-NUT's static check there passes (776.5 vs 1000, u 0.78). Conservative and the builder's call, but neither doc prints the 1.017; print it with the reason in effort_model.md, or apply the fatigue row only up to the 517 N service level, so later tasks do not read a nut failure at 600 N.",
    "R9a 1.3 mrad is a cases row, so at any latched sample other than a named state the nut shows only the aligned contact row, which reads about 30 % low (at N_ns 500 N the riser gives u 0.49 against about 0.78 for the tilted contact by its 0.28 apparent exponent). It never hides a failure (the tilted value stays at or under 0.961 up to 600 N); record it for TWIN-5/8.",
    "Recorded fact says 52 rows (43 active); rows.json has 42 active (52 minus 7 R0.25 cam rows and 3 Tensioner reference rows). Fix the count.",
    "Recorded fact 'Highest utilisation on the as-drawn parts: cam post root u 0.814' should say highest at the 154 gr shot (AS-SIZE loads); the latch rows are higher (0.876, 0.961, and 1.017 at 600 N).",
    "The two cases rows (limb_root_crown_pressure, r9a_nut_sear_1p3mrad) have no k field; their per-state values replace the factor. Fits the acceptance line but differs from its wording.",
    "The nut riser value (776.5, zoom_riser_L3) is TRIG-NUT's finest mesh and still moves about 5.6 % between the last two meshes; that convergence belongs to TRIG-NUT, not this task."
  ],
  "summary": "Re-derived cam k from the finest-mesh FE (post root 0.60311 gives 409.5 / 517.7 MPa), hand-checked cam bore shear-out and axle-pin bending (k 0.013228, 0.1533), the nut, R9a and trigger utilisations, and the preset and DESIGN_LOCK limits; ran utilisation() for missing, NaN and negative loads; confirmed only new files were added, no thresholds changed and no tests skipped or loosened. Numbers reproduce the handoffs; the notes cover the nut reading u 1.017 at 600 N, the tilted R9a contact showing only at named states, an active-row miscount (42 not 43) and the scope of the 'highest utilisation' fact."
}
```
