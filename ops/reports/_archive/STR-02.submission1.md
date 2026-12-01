# STR-02 Design-space map: string lengths, cable anchors, limb section
Branch `task/STR-02`, 5 commits, 2026-12-01, WINDER. Commits by px2-winder only.

## Result
`docs/strings/map.md` is the map. Sweep data is in `docs/strings/map_sweep.csv`: 4 453 full `draw_force` solutions, one row each. Picks and frontiers are in `docs/strings/map_summary.json`, and there are five figures `docs/strings/map_*.png`. Code: `px2_twin/sims/string_opt/sweep.py`, `sweep_stages.py` and `map_report.py`, with 6 tests in `test_sweep.py`. All values are `simulated`; E is `assumed`.

| 517 N at the nut, E 35, strain ≤ 1.0 % (bending + membrane bound), width ≤ 30, t 5 | Fill | Stored J E30/35/40 | Hand N (E 35) |
|---|---|---|---|
| Today's build | 0.2625 | 16.9 / 19.8 / 22.6 | 100.9 |
| Strings only (CAD anchor) | 0.260 | 16.7 / 19.5 / 22.3 | 101.9 |
| Anchor moved, max energy: B(−165, −15), Lp 195.49, Ls 171.66, width 29.5 | 0.330 | 21.3 / **24.8** / 28.3 | 119.8 |
| Anchor moved, max fill: B(−115, 45), stroke 124.8 | **0.351** | 19.4 / 22.6 / 25.9 | 120.0 |
| Anchor moved, hand ≤ today's 100.9 N | 0.299 | 18.2 / 21.3 / 24.3 | 100.5 |
| STR-05 draft 0.77 % (unaudited) | 0.236 | 12.2 / 14.3 / 16.3 | 89.5 |

- The aim (41 J stored at 517 N) needs a fill of 0.545. It is out of reach with the cams frozen.
- **Strings alone cannot improve today's build:** the best at ≤ 1.0 % is 19.5 J.
- **Moving the cable anchor (fix #36) is the only lever.** It turns the limb from column toward bending: column angle 23° → 36°. That fattens the curve, but it uses the limb less evenly (η 0.51 → 0.44), so it needs more limb: 29.5 mm instead of 20 mm.

What limits it:
1. **Material bound.** ΔU = η·EI·κ²·L. Four 30 × 5 limbs at 1.0 % hold 58.5 J at uniform curvature. The best η of any solved geometry is 0.68, so no setting exceeds 39.8 J. 41 J needs η ≥ 0.70.
2. **The 30 mm stock width.** Without it, the best fill is 0.387.
3. **Strain.** The frontier goes 0.80 % → 0.246, 0.90 % → 0.328, 1.0 % → 0.351, 1.2 % → 0.386.
4. **The cam's secondary track.** The best fill per anchor sits on the line where the cable loses its tangent on the R8/R28 track. 40 of the 106 anchors have no tangent at all.
5. **Cam rotation.** The max-fill pick is at 117.9° of 120°.
6. **Hand force.** About 4.5 N per extra joule.

Found while doing this, and acted on:
- Today's build is at **1.009 %** strain once the membrane term is added (bending 1.0004 %). On the larger definition (audit STR-01.1 O1) it is just over the 1.0 % default. Logged as a decision; no limit touched.
- **The lever hand force is already at its default for today's build** (100.9 N, simulated, carriage_statics) and rises with any fatter curve. It is a binding constraint nobody had listed. Request CORE-1796089056.
- **At STR-05's draft 0.77 % limit, no string or anchor setting reaches today's 19.8 J.** The best is 14.3 J, about 9.3 J at the bolt at 65 % (assumed), under the 11 J floor. That point is also nearly slack at brace (Tp 1.8 N). For STR-03.
- **A 6 mm limb is worse than 5 mm at 1.0 %:** 23.0 J against 24.8 J.
- **Ranking by fill alone can mislead.** The max-fill point owes part of its fill to a 21 mm shorter stroke. Decision logged: rank by energy.
- **The cable crosses the limb centreline in XY even in today's build.** It runs between the two limbs of the pair. XY clearance therefore cannot be used as a criterion; anchors need the CAD envelope. Request CAD-1796089052.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| swept: primary and secondary length, cable anchor position, limb width 20–30 mm, thickness 5 and 6 mm, E 30–40 GPa | PASS | Primary −10 to +75 (Δ from Load string), cable −20 to +20 (Δ from per-anchor reference), anchor x −240 to −85 × y −40 to +75 (106 anchors). Width, thickness and E are applied as exact E·I and t scalings, checked against direct solves to 10⁻⁶ at 30 × 6/E 40 and 24 × 5 rect./E 30. Width sized continuously; picks 21–29.5 mm. E 30/35/40 shown for every pick | `python -m pytest -q px2_twin/sims/string_opt/test_sweep.py`; data `docs/strings/map_sweep.csv` |
| slack (negative brace tension) and cam-rotation-limited combinations excluded and shown | PASS | 854 slack (Tp or Ts ≤ 0), 168 over 120°, 1 118 with no cable tangent, 131 unsolved, 104 discarded for non-conservation or an early-stopping sweep. All are in the CSV with their status and plotted in map figures 1 and 3; map.md §4 | `python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json` (status counts in map_summary.json) |
| the best fill factor reachable with cams frozen is stated, with what limits it | PASS | 0.351 at 1.0 % (t 5, ≤ 30 mm), 22.6 J. Max energy 24.8 J at fill 0.330. Limits: η ≤ 0.68 material bound, 30 mm width, strain, cable tangent on the frozen cam track, 120° rotation, hand force (map.md §1) | as above; frontier in `map_summary.json` → `frontier` |

Full suite: `python -m pytest -q`: 52 passed, exit 0 (one third-party deprecation warning), on WINDER with the sweep idle.

## Assumptions
- E 35 GPa (30–40): `assumed`. Section `scaled_25mm`: `assumed`; the rectangular-rip width is given alongside.
- Cam-rotation limit 120°: `assumed` (lane brief). Strain cap 1.0 %: North Star default. 0.77 %: STR-05 draft, unaudited, `assumed` (literature).
- 41 J aim and 65 % efficiency: North Star, derived/assumed.
- Moved anchor positions: not checked against the CAD. The envelope is unknown (request CAD-1796089052).
- Cable reference length per anchor: the length that puts the cam at the CAD Load pose. A convention, logged.
- Membrane strain: upper bound, with the full axle load taken as axial.
- Hand force: `carriage_statics` with the frozen lever. This sim has not been audited for this use. Linear in the string force (tested).
- Geometry (clamp, free length, axle offset, cam pitch curves, Load strings, CAD post): CAD, frozen snapshot `2026-11-29_baseline`.

## Alternatives considered
The map is itself the comparison (map.md §5). Picks: max energy, max fill, strings only, hand-limited, 6 mm, 1.2 % what-if, 0.77 %. No pick is made here; STR-03 picks. This lane recommends ranking by stored energy at 517 N, and treating the hand force and the anchor envelope as constraints next to strain and width.

## What I did not do or check
- No CAD envelope. Every moved anchor needs a CAD check. B(−165, −15) crosses the centreline band; anchors at x −95 to −115 sit under the limb sweep.
- The hand-limited pick lies on the edge of the searched anchor region (y 75). It was not extended past the limb clamp line, y 72.7.
- Convergence was checked on the main pick for the draw step (halved twice, identical to 5 significant figures). RK4 and cam-polyline steps were not halved for the picks; STR-01 showed them converged on today's build.
- 131 unsolved cases were not rescued. The argument that they hold no better point rests on their neighbours (best valid neighbour 0.314) and on monotone trends; it is not proven.
- Width < 20 mm (a narrower rip) is allowed in the map. No pick at 1.0 % needs it.
- No 3D: cable z, limb z stack, cable leaving the cam plane.
- −Y side asymmetry (CAD-00, 0.1 mm) not solved.
- The cam proposal is left to STR-03. Its required numbers are in map.md §1: fill ≥ 0.545, and η ≥ 0.70 with 30 × 5 at 1.0 % (or 0.58 with 30 × 6).
- Pick strains sit on the cap by construction (root-found on the strain line). STR-03 must take its margin from there.

## For the next lane
- STR-03: `docs/strings/map_summary.json` → `picks` gives inputs and E30/35/40 values. Full curves: `python -m px2_twin.sims.string_opt.sweep --stage details` → `audit_out/str02/details.json`.
  - `detail_case(dLp, dLs_rel, post, width, thick, E, section_mode, draw_step_mm)` returns metrics, curve and hand force.
  - `dLs_rel` is measured from `ref_cable_length(post)`.
- The max-energy pick at E 40: 591 N at the nut, Ts 420 N, Tp 304 N per half, hand 136.9 N.
- CAD: request CAD-1796089052 (anchor envelope).
- CORE: request CORE-1796089056 (hand-force limit, CORE-02).
- BAL: at 517 N the stored energy is 517 × fill × stroke. Use the pick's curve, not a scaled baseline.
