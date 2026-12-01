# STR-14 wip (session 1, 2026-12-01, WINDER)

Done and committed on task/STR-14:
- draw_force 1.3.0: `cam_polylines` argument (default None = bit-identical; test_default_cam_is_bit_identical).
- `px2_twin/sims/string_opt/cam_variants.py`: CAD-11 primary track (scalable, s_p), cable track as a tangent-arc
  chain with a linear lever law h(a) from h_s at -40 deg to h_e at +15 deg (normal angle, cam frame);
  `size_strain` root-finds delta_Lp to 0.77 % full-draw strain (bending + membrane); `valid` (brace Tp/Ts >= 10 N
  at E 30, rotation <= 120, W = dU, string leaves >= 3 mm inside each track end).
- `cam_report.py`: today + variants A/B at 25 and 30 mm stadium, hand force, width for 517 N, geometry JSON.
- tests: test_cam_variants.py (5, pass).

First numbers (E 35, 30 x 5 stadium, dLp 20, dLs 0, not strain-sized): today fill 0.266, 30.2 J, 779 N;
variant h 33 -> 13 fill 0.338, 34.9 J, 705 N.

Next: `python -m px2_twin.sims.string_opt.cam_variants search --procs 6` (writes docs/strings/cam_proposal_search.json,
~10 min), pick variants into cam_report.CASES, run `... report`, write docs/strings/cam_proposal.md and the report.
