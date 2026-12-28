# Audit AXLE-PRESS-CHECK #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T16:22:22+01:00, branch `run2/AXLE-PRESS-CHECK`.

I checked the main result independently and it holds: the opening stays at 0.10 mm and the axle at 26.3 mm.

- **Geometry:** I read `closed_clamp.step` directly. The walls are 2.55 mm from the centre, and each end opens by 0.088 mm at x = 18, which matches the 0.10 opening. Gabriel's pick of the solid clamp is logged at `run2/lock/2_build.md:71`.
- **Force balance:** I recomputed the limb's nodal forces from the cached CalculiX fields.

| | Contact force along the limb, against the load | Contact force across the pocket, against the load |
|---|---|---|
| Dry fire | 1633 / 1633 N | about 1654 + 57 N (point spring) / 1724 N |
| Shot | 624 / 624 N | about 666 / 659 N |

- **Pressure without the builder's fit:** I summed the raw nodal forces in a moving window and divided by its area. A 2 x 2 mm window gives 79.8 MPa in the dry fire and 34.1 in the shot, against the builder's 70.6 and 33.9. A 1.5 mm window gives 102 and 49. This supports 104 and 64 MPa over 1 mm, within the stated 10-20 %.
- **Facts and scope:** the recorded numbers match the files they name. No test, limit, CAD or protected file was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The spec's own scaling misses the 10 % band in the dry fire (129.5 against 96.8 MPa, +34 %). The explanation holds: the printed pressures add up to 2489 N on a wall carrying about 1540 N. My direct sum of nodal forces over 2 x 2 mm windows gives 79.8 MPa (dry fire) and 34.1 MPa (shot), against the builder's fitted 70.6 and 33.9, so the fit may read up to about 13 % low in the dry fire. That is inside the stated 10-20 % and changes no pass or fail."},
    {"severity": "info", "text": "The own solver puts 1724 N on the axle-side wall in the dry fire, CalculiX about 1460-1540 N. Most of the gap is load across the pocket carried by friction at the pocket floor (about 137 N) and by the stabilizing spring (57 N), neither of which the own solver has. This is a partial cause the handoff does not name."},
    {"severity": "info", "text": "The solver comparison covers only a limb of 37 GPa in every direction with friction 0.15. The judged cases (9 GPa across the fibres, no friction) rest on the own solver. The handoff carries the gap over as a factor (x 1.22 and x 1.28, giving u 0.77 and 0.71), which is a reasonable estimate, not a second solve of those cases."}
  ],
  "summary": "Checked the solid clamp's STEP (pocket opened as claimed), Gabriel's logged pick, the JSON values behind every recorded fact, and recomputed limb force balance and windowed pressures from the cached CalculiX fields.\nBalance closes to about 1 %, direct windows support 104 / 64 MPa, judged u 0.55 / 0.63 stays under 0.85 with the solver gap added, and no test, limit or CAD changed: PASS-WITH-NOTES."
}
```
