# BAL-05 wip (rework 3, after audit BAL-05.3 F1)

Done (commits da4b18e, c35b4d6):
- `rail.pitch_run(slack="rest"|"hold"|"none", slack_T_N=1.0)`: explicit slack phase. Where `law.tension(travel) <= slack_T_N` the taut law is off (f = 0); hold = contact point frozen on the face; rest = cord at its rest z; none = submission 3. PitchResult gives `slack_runs`, `retension_dz_mm`.
- `rail_study`: every compliant run is made under both bounds (SLACK_BOUNDS); new §3e (slack windows, re-tension times, wave transit, re-tension dz under hold). Second pass now takes T from the same BAL-03 run as its F (r1): the old mismatch (T from r0, F from r1) was the B400 μ 0.3 / μ 1.0 §3 anomaly (F = 0 just after the r0 window ended reset the point).
- Test `test_slack_window_is_explicit_and_both_bounds_are_stated`.
- Archived audit-3 doc and study output in `docs/ballistics/_archive/*_audit3.*`.

Probe numbers (B154 drawn μ 0.2 no spring): hold 2.473 / 4.780 (= sub3), rest 0.076 / 0.148, tang 165 vs 47 MPa. Cut: hold 0.267 / 0.017, rest 0.144 / 0.000.
Slack windows (frictionless): B154 1.08-8.27 mm (1172 us), B250 1.34-9.29 (1269 us), B400 1.63-10.17 (1359 us); bolt ~6.2 m/s; rest z drawn rises 0.71-0.91 mm; re-tension 0->90 % in 76 / 105 / 140 us; wave transit over u ~6 mm 29-41 us (rho 4.8 g/m assumed).

Next: copy scratch study5.txt (C:\PX2work\run\BAL.scratch\b05r4\) to docs/ballistics/bolt_rail_frozen_2026_11_29.txt, rewrite doc §0.3/0.4/0.9/§1/§3 and report findings 2-5, 10 + Result table with walls-drawn as the hold..rest range; amend SUP-1796177030 by a new request to SUP; run bolt tests; submit.
