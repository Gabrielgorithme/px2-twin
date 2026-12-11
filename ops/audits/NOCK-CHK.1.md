# Audit NOCK-CHK #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T18:35:51+01:00, branch `run2/NOCK-CHK`.

I'm passing NOCK-CHK with notes. Nothing I checked gives a wrong number, a wrong part or an unsafe mechanism, and the branch changes only files under `docs/`.

**What I checked**
- **Diff scope:** 9 files, all under `docs/bolt/nock_chk/` plus `docs/handoffs/NOCK-CHK.md`. Nothing touches `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. `run2/DESIGN_LOCK.md` says nothing about the nock, the tang or a clip.
- **Inputs:** they match their sources.
  - The tab is 4.0 × 2.5, centred on the axis, with an R1.25 rear end and a 0.2 edge break, as in `bolts_v1.json`.
  - The bolt axis at the tang works out to 23.5543 − 0.5527 + 2.5 = 25.50, as the handoff says.
  - The cup-bottom height 25.0831 matches `NUT_GROOVE_Z_B`. The 24.95 starting height is the lower of the two estimates, so it is the conservative one.
- **Tolerance stack:** the linear sum is 0.373 and the RSS is 0.156, matching ±0.37 / ±0.16.
- **Numbers vs files:** every table value matches its JSON.
  - The release drops in all three release JSONs, including the worst one, 0.568 mm (B154, μ 0.1, contact stiffness 6e7).
  - The stroke rows: peak normal force 151.8 N, and the hold distance 0.1 × 0.911 × 140.2 = 12.8.
  - The required friction 0.22 for B154 rebuilds by hand from 112.5 × 0.29 + 0.1 × 112.5 × 0.29 ≈ 43.4 N against 197 N on the tab.
- **Convergence:** I re-ran the release model at half the time step (1e-8 instead of 2e-8) for B154 and B250 at all three μ values. The worst drop came back 0.568 again, and every other drop moved by at most 0.001 mm.
- **Hand checks of my own:**
  - Spinning the nut 32° in 0.64 ms needs about 2.8e6 rad/s². With the assumed nut inertia that is a torque of about 0.54 N·m, or roughly 100–200 N at a 3–5 mm arm. That fits the 112 N claw force in the model.
  - Groove geometry: an R1.5 cut with its axis 1.15 behind the rear face has a half-chord of 0.963, which gives the stated 24.09–26.01. It cuts the R1.25 round end only where |y| ≤ 0.867, as stated.
  - Worst cord position in the groove: 24.95 − 0.18 − 0.37 = 24.40, which is 0.65 from the groove axis, inside the 0.96 half-width.
  - Flat-tab worst case: 24.95 − 0.57 − 0.37 = 24.01, which is 0.31 above the end of the flat face.
- **The recommendation:** it is reasonable and the least disruptive option. It adds margin, doesn't touch the frozen nut, and lowers no limit.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 'release drop <= 0.18 mm' for the groove is labelled 'assumed design'. It is really a hand estimate (cord treated as a point on the R1.5 groove wall, tan(phi+rho)=Fz/N), not a run of release_sim.py. Label it 'hand estimate'. A finite-radius cord riding in the groove would drop less, so 0.18 is on the safe side.",
    "release_sim.py's regularised friction (tanh at 1e-3 m/s) gets close to the explicit-step stability limit at mu 0.3. That would explain the non-monotonic drop vs mu. Halving the step left the governing B154 drop at 0.568 and moved no other drop by more than 0.001, so it changes no number. Worth one line in the handoff.",
    "The half-moon misfit (0.15 N_t) and the 65 N tang yank are quoted without a script. They only rule out option (c), so they don't block.",
    "The bench check with marker on the tab is good. Also tell Gabriel to measure the served cord diameter: the r 1.336 runs show the heavy-bolt drop is very sensitive to it (B400: 0.04 at r 1.5 vs 0.41 at r 1.336)."
  ],
  "summary": "Verified inputs against bolts_v1.json, the trough formula and NUT_GROOVE_Z_B, rebuilt the tolerance stack, the required mu, the groove geometry and the worst-case margins by hand, matched every table value to its JSON, and re-ran the release model at half the time step (governing B154 drop unchanged at 0.568). Docs only, the margins hold and the groove recommendation is sound: PASS-WITH-NOTES."
}
```
