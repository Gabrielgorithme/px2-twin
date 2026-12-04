# Audit TWIN-9 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T06:49:09+01:00, branch `run2/TWIN-9`.

I've checked the branch's numbers against the live API. Everything matches, so I'm writing up the verdict.

**Audit of TWIN-9: passes with notes. Nothing blocks.**

How I checked it: I read the whole diff, the handoff and `hud.js`, then called the API myself (p2_pick, string EA 300 kN) at 154, 300 and 400 gr and in dry fire.

- **300 gr speed:** `shot.row.v_bolt_mps` and the shot point result's `v_bolt_mps` are both exactly 37.992841887339075 m/s. That matches the recorded fact, and the HUD reads it from the point result.
- **Energy check by hand:** ½mv² gives 12.58 J at 154 gr, 14.03 J at 300 gr and 14.34 J at 400 gr. These equal `KE_bolt_J` to rounding, and all stay below E_shot = 15.07 J. Efficiency rises with bolt mass (0.835, 0.931, 0.952), which is what you'd expect. The 154 gr, 400 gr and dry-fire speeds and the peak string tensions (Tp) match the handoff table: 50.216 / 33.262 / 122.968 m/s and 679.0 / 858.4 N.
- **Checks:** `GET /api/twin/run_info` returns 53 checks: 48 pass, 5 warn, 0 fail. It gives bolt designs B154, B250 and B400, and B250 is the nearest one to 300 gr.
- **Dry-fire nock speed:** `v_nock_mps` is 0.0 at all 12 launch samples, as the third recorded fact says. Its label ("derived from payload") fits.
- **No physics in the viewer:** `hud.js` only copies payload fields and multiplies by 1000 or 100. Those two factors are in the handoff's conversion list.
- **Nothing weakened:** no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed, and no existing test was edited. Five new tests were added. I did not re-run the targeted tests; the orchestrator already ran them and they passed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The dry-fire payload labels v_nock_mps = 0.0 as 'simulated' at every launch sample while the nock moves. The HUD hides it, but the TWIN-2 read-out under the timeline still lists the 0. Fixing it means exporting v_nock_mps from shot_dynamics.timeline and its adapter, which should get its own follow-up task (already in the handoff's ideas).",
    "The checks summary is run_build's (reference bolts, EA 300). It is not re-run for a slider or EA choice. The handoff and checks_basis say so; the HUD line might also say it, so nobody reads it as the checks of the chosen bolt.",
    "The bolt is drawn at the nock's z (24.95 mm), not BAL-08's bolt-axis z (25.50 mm). That 0.55 mm is display only and stays within the payload contract (Decision 5)."
  ],
  "summary": "Read the diff, handoff and hud.js; called the API at 154/300/400 gr and dry fire: v_bolt 37.9928 m/s at 300 gr (row = point result), ½mv² = KE_bolt_J at each mass, KE below E_shot = 15.07 J, efficiency rising with mass, 53 checks (48 pass / 5 warn / 0 fail), dry-fire v_nock all 0.0. All three recorded facts hold, the HUD only copies payload fields, and nothing was weakened or touched in protected paths. PASS-WITH-NOTES."
}
```
