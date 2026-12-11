# Audit TWIN-FIX3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T00:29:29+01:00, branch `run2/TWIN-FIX3`.

I'm passing TWIN-FIX3 with notes. Nothing blocks: every number I checked by hand matches the output files and the handoff, no test was weakened, and no protected path changed. I did not re-run the targeted tests, as the instructions said; the orchestrator ran them on HEAD and they passed.

**Default build (p2_pick → p2_sized):**
- **One source:** `DEFAULT_BUILD` now lives in `px2_twin/twin/defaults.py`, and the service, API, `run_build`, `fe_fields`, pages, viewer and the browser-test setup all use it.
- **Same look:** p2_sized is mapped to the same `px2_2026-12-07_final` mesh as p2_pick, so the picture is unchanged.
- **Tests:** they now point at p2_sized where they check the default, and name p2_pick where p2_pick is what they test. No assertion or threshold changed.
- **Front-page numbers:** shot energy, bolt speed and the check counts (47/6/1) match `before.json` and `after.json`.
- **The new FAIL:** the 1 fail now on the front page is p2_sized's R14 result. It was already there (recorded in STR-MODEL's handoff, decision 7), not caused by this branch.

**Carriage string seat on the tooth:**
- **Matches CAR-W:** `sliders_edge_y_B 5.9` with `r 1.5` gives a centre at |y| 4.40 and a turning radius of 2.836 (1.5 plus the 1.336 offset). That matches CAR-W §3: tooth at |y| 3.90–5.90, R1.5 round centred at |y| 4.40.
- **Before/after figures:** the sims confirm the new seat (4.4 / 2.836). The before/after figures for rear-stop force, string tension, hand peak and cocking strain match the JSON outputs.

**Side load and joint margin:**
- **Joint formula:** I re-derived CAR-W's joint formula (`preload_no_gap`) from the stored contact section. It gives preload needed = 2.973·Fx + 3.409·Fy, and puts back CAR-W's 1094 N at 204.3 / 142.9 N.
- **Current build:** at 195.6 / 135.7 N the joint needs 1044 N, so the margin is 1.076 oiled and 0.958 dry. Fx agrees with the rear-stop force (342.4 / 2 × 40/35 = 195.7 N).
- **Old 197.5 N:** it came from pairing the rear-stop force with the string tension of a less-drawn point, and it reproduces. The handoff states the dry margin under 1.0 in its first lines.

Notes, none blocking:
1. **Reference copy reads |y| 10:** p2_sized's `summary['build']['hooks']` still uses the old |y| 10 seat (hand 88.3 N, strain 0.805 %). Only the build command-line printout reads it, so no check is affected, but it should be labelled as a reference copy.
2. **Old FE-COCK load:** FE-COCK's manifest still says "Fy 197.5" and `fe_cock.py` still picks the least-drawn point (Decision 6). A one-line "superseded" note would stop someone reusing 197.5 N.
3. **Dry margin:** at 0.958 dry, the M2.5 head-spacer joint should be assembled oiled. That is worth a line in the assembly notes.
4. **Drawn string:** the string the twin draws still uses the |y| 10 seat (Decision 5), so it differs slightly from the seat the sims use.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "summary['build']['hooks'] on p2_sized is still the STR-03 reference copy at |y| 10 (hand 88.3 N, strain 0.805 %); only build.py's CLI print reads it, live checks use carriage_statics on the tooth seat. Label it as a reference copy so nobody reads it as the current build.",
    "FE-COCK's manifest text 'Fy 197.5' and fe_cock.py's least-drawn-point pick stay as solved (Decision 6); the field is conservative (0.88 of the solved load), but a one-line superseded note would stop a later reader taking 197.5 N as current.",
    "Dry-assembly margin 0.958 < 1.0 (stated up front): the M2.5 head-spacer joint should be assembled oiled; worth a line in the build/assembly notes.",
    "The drawn string still uses the |y| 10 seat (Decision 5); the drawn string and the sims' seat differ until a follow-up moves it."
  ],
  "summary": "Read the full diff, handoff and the before/after/pick JSON; hand-derived the joint coefficients (2.973 Fx + 3.409 Fy, reproduces CAR-W 1094 N), margins 1.076/0.958, Fx = F/2 consistency, the tooth kink (4.40, 2.836) against CAR-W section 3, and the old 197.5 N. Test edits only name p2_pick explicitly or follow the default, nothing weakened, no protected path touched: PASS-WITH-NOTES."
}
```
