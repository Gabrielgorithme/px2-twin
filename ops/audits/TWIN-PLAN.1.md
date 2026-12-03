# Audit TWIN-PLAN #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T22:36:57+01:00, branch `run2/TWIN-PLAN`.

I'm passing this branch with notes: nothing in it would lead to a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Scope:** the branch changes only `docs/handoffs/TWIN-PLAN.md` and `docs/handoffs/TWIN-PLAN_tasks.json`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.
- **Task file:** it holds 13 entries with exactly the fields that `run2/QUEUE.json` task entries use. The non-SolidWorks tasks come first, with four that have no dependencies. TWIN-13 is the only SolidWorks task; it comes last and depends on CAD-R.
- **Acceptance points:** the plan reuses the existing sims and says the viewer only plays back what they computed. It has a table of consistency tests from the sims through to the screen. Parts without a stress model stay grey and marked "no model", never a guessed colour.
- **Numbers the later tasks will test against:** I checked each one against the file the plan cites.
  - Picked build (`build_pick_metrics.json`): 15.2366 J stored, 331.09 N latched, 370.73 N on the hooks, 388.02 N at the rear stop, 92.36 N hand force.
  - Shot (`after_shot_pick.json`): 15.0677 J shot energy, and the peak string tension at 250 gr is 447.08 N.
  - String constants: kink 3.5236, nock kink 1.25 and latched position −183.135 match `after_shot_pick.py`.
  - AS-SIZE: 557 MPa per kN at the cam post root (557 × 0.679 kN = 378 MPa) and 268 MPa per kN at the H1 boss root (268 × 1.311 kN = 351 MPa) both match the table. So does the 0.75 utilisation at 154 gr (378 / 503). Dry fire at EA 1200 is above the 503 MPa limit (1075 MPa). The string and cable break loads are 6000 N and 7200 N.
  - STR-16: the 238 MPa notch stress matches.
  - The AS-SIZE load cases match the shot runs in `after_shot_pick.json`, so TWIN-8's check against the AS-SIZE table can actually be met.
- **My own check of the headline finding:** I ran the engine on the `str03_pick_camD_30x5` preset myself. It gives 3.734 J stored energy instead of 15.24 J, which confirms that the app cannot run the picked build today.

**Notes, none blocking**
1. The plain-language section for Gabriel is about a page, not the half page asked for. The whole file is 714 lines with the task specs inside.
2. TWIN-12 says to flag "any part above 0.77". That reuses the limb strain limit (0.77 %) as a utilisation threshold. The coordinator should confirm what flag level was meant (for example 1.0, or a set design margin).
3. TWIN-1 requires a tolerance of 1e-6 relative on the static numbers. That only holds if `run_build` repeats STR-03's exact calls, which is the plan's intent but leaves no slack.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Section 1 'plain plan for Gabriel' runs about a page rather than half a page; the whole handoff is 714 lines with the task specs inlined. Fine, but longer than asked.",
    "TWIN-12 acceptance flags 'any part above 0.77' (utilisation); this reuses the limb strain limit 0.77 % as a utilisation threshold. Coordinator should confirm the intended flag level (e.g. 1.0 or a stated design margin).",
    "TWIN-1 asks 1e-6 relative on the static pick numbers; achievable only if run_build repeats STR-03's exact calls (which is the plan's stated intent)."
  ],
  "summary": "Checked the diff (only the two output files), the shape of the task JSON against QUEUE.json (13 tasks, non-SW first, single late SW task TWIN-13), and every acceptance number the tasks will rely on against its source JSON or handoff (STR-03 pick row, BAL-04 bal03 runs, AS-SIZE FE per-kN values and 0.75 post-root utilisation, STR-16 238 MPa); reran the engine on the pick preset myself and got 3.734 J, which confirms the plan's main finding. Plan reuses the sims, has a layered consistency test, keeps no-model parts grey: PASS-WITH-NOTES."
}
```
