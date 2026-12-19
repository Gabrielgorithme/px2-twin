# Design lock section 5: finished one-off test authorisations (moved from `run2/lock/5_test_edits.md` on 2026-12-19)
Moved word for word under Gabriel's "apply all" (12-19) to the rule review, item 21. Each authorised one edit for one finished task; the edits stay authorised within their exact scopes, and these paragraphs authorise nothing new. The standing ones ("if shown", the browser lock) stay in `run2/lock/5_test_edits.md`.

**12-10 ~08:35 (Gabriel, his own words): "Fix-fetex : A".** He answered FIX-FETEX's card with option (a): "Authorise one test edit: the hot-spot tolerance becomes 2.5 mm (one station plus the mesh's point spacing), everything else in the test unchanged".
- Scope: in FIX-FETEX only, the `moving.hot_spot_ok` tolerance in the FE-TEX browser self-check (`fe_check.js`, run by `test_fe_tex.py`) goes from 0.95 mm to **2.5 mm**.
- Every other key, wait and threshold stays as it is.
- Reason, measured by FIX-FETEX: the hot-spot pick is the highest vertex on a flat stress top. The 0.95 mm rule failed 27.2 % / 29.5 % of pin pairs on the new and old fields. At 2.5 mm it fails 0.8 % / 9.0 %.
- Quote this paragraph in the commit message.

**12-09 (Gabriel, his own words):** "Test change approved for failing riser". FE-RISER may exempt exactly the recorded RiserLeft dry-fire slot-end spot from `test_every_solve_in_equilibrium_and_quoted_peaks_converged`'s u < 1 check. Every other solve keeps u < 1, and the equilibrium and convergence checks stay. The coordinator's change to the `test_fe_tex` self-test page wait (300 s to 600 s, every assertion unchanged) was left to the coordinator by Gabriel the same morning.

**12-02 08:30 (Gabriel):**
In TRIG-22 only: scope the `slider_beam` all-PASS test to its 3 original rows and add the 2 rear-pin FAIL rows to golden. Nothing else in tests or checks changes. Quote this paragraph in the commit message.
