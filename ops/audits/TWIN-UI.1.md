# Audit TWIN-UI #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T18:12:48+01:00, branch `run2/TWIN-UI`.

**Verdict: PASS-WITH-NOTES.** Nothing I found would give a wrong part, a wrong number or an unsafe mechanism.

- **Protected files:** the branch changes nothing under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`.
- **Simulations unchanged:** no simulation, solver or CAD file changed. The Python additions are three read-only routes (`latch_geometry`, `mechanism_geometry`, `audits`) that copy the build's own data without recomputing it, and `tests/test_twin_ui.py` checks that they do. The viewer changes are additive: draw-only hooks, banded effort colours (off by default) and an optional background override.
- **No invented data:** the constants hard-coded in the browser match the simulations. The "11 J floor" and "assumed 65 %" are `FLOOR_J` and `NORTH_STAR_ASSUMED_EFFICIENCY` in `shot_energy/sim.py`, and the ×1.1 for uneven loading is `K_uneven` in carriage_statics. The README's audit status per simulation matches the payload's `validation.sims`.
- **Hero still numbers:** I rebuilt `p2_pick` and checked the stills against the payload. Sample 205 shows a finger force of 0.666 N (captioned 0.7 N). Sample 222 shows 15.34 m/s at 4.02 ms after release (captioned 15 m/s at 4 ms).
- **Design checkpoint:** two directions were rendered from real data, and Gabriel's answer is recorded in commit 290391c1.
- **Other acceptance items:** presentation mode in 16:9 and 4:5, a 45 s record mode, three hero stills, and a README listing each window's source and status are all present. Gabriel later dropped the videos, and they are archived.
- **Frame time:** the branch records no frame-time measurement for `ws.html`, so I measured it myself in headless Edge on the RTX 3060.

| Page | Scrubbing, per frame | p95 | Still frame |
|---|---|---|---|
| Full workstation | 44.7 ms (about 20 fps) | 58 ms | 4.3 ms |
| `?present` | 46.7 ms | 64 ms | 3.3 ms |
| Plain viewer (`index.html`, already accepted) | 49.6 ms | 64 ms | 5.2 ms |

The new windows' own update takes about 7 ms per frame and adds nothing over the viewer.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance asks for 'frame time measured' but the branch records no figure for ws.html. Auditor measurement (headless Edge, RTX 3060, PX2V.frameTime(120)): full workstation 44.7 ms mean / 58 ms p95 per scrubbed frame (~20 fps), ?present 46.7 / 64 ms, still frame 3-4 ms; the plain index.html viewer is 49.6 / 64 ms. The windows add nothing (their update is ~7 ms); the cost is the existing 3D render per sample. Record this in docs/twin_ui/README.md. Speeding up the viewer itself is a separate item, not part of this task.",
    "README and hero_2 caption call sample 205 'the last trigger-pull sample before the sear lets the nut go', but sample 206 is also phase trigger_pull (finger 0.18 N); release starts at 207. Use 206 or reword ('the second-to-last trigger-pull sample'). The numbers shown for 205 are correct (finger 0.666 N).",
    "mechanism_geometry slots come from the 12-01 snapshot (rear slot 4.2 mm) while the CAD now has 6.2 mm; the route and README say so openly, and the flank models still use the old rear pin. This is a known gap carried in the data, not added by this branch.",
    "Hard-coded text in panels.js ('the 11 J floor check still uses an assumed 65 %') matches shot_energy/sim.py FLOOR_J and NORTH_STAR_ASSUMED_EFFICIENCY today, but will go stale silently if those change; read them from the check row instead."
  ],
  "summary": "Checked the diff (protected paths and sims/solver/CAD untouched, new routes are copies tested against run_build), rebuilt p2_pick to check the hero-still numbers and audit statuses against the payload, and measured scrub frame time myself (ws.html ~45 ms/frame, equal to the accepted viewer). Acceptance is met in substance; PASS-WITH-NOTES, mainly to record the frame-time figure in the README."
}
```
