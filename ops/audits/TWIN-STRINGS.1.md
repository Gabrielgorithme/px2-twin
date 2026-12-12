# Audit TWIN-STRINGS #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T20:45:13+01:00, branch `run2/TWIN-STRINGS`.

I recommend **PASS-WITH-NOTES**: I found nothing on this branch that blocks it.

- **Scope:** the branch only changes how strings and cables are drawn. It touches no test, nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no simulation number or budget.
- **Diameters:** the drawn diameters match `data/string_spec.json` (1.895, 2.673, 2.117, 2.243, 2.363, 2.957). Straight rings are built at exactly d/2, so the 2 % acceptance holds by how the code is written.
- **Serving places:** they match STR-SIZE §4: ends 139 mm, centre ±50 mm, eye loops served, 5 mm throat bindings, and the cable body bare.
- **My own hand checks:**
  - primary bare length 265.42 − 50 − 139 = 76.42 mm
  - cable length 165.58 − 14.0 = 151.58 mm (the 14.0 knob throat is confirmed in TWIN-FIX4 and TWIN-GAB4)
  - binding diameter 2.243 + 2 × 0.9 × 0.432 = 3.021 mm

  All three agree with the file and the handoff.
- **Detail not sliding:** each drawn point carries its own position along the cord, the pieces on the cam are pinned in the cam frame, and the free span is stretched to fit between fixed ends. That meets "does not slide", with a stated drift of up to 1.6 mm at the centre serving's edge.
- **The one API change:** `string_spec()` now also returns a `look` key. The test comparing the route to the reader still holds because both sides add it. An earlier shell search timed out and I stopped it; nothing else was started.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Bare length differs slightly from the build sheet: with L 265.42 it is 76.42 mm, the build sheet says 76.7, but 264.63 - 189 gives 75.63. The handoff notes it; this is display only and well under a millimetre.",
    "The fact 'within 0.03 % over all 352 samples' covers straight rings only: mitred corner rings and zone-edge rings are left out (the handoff says so). It is true by construction, since straight rings are written at exactly d/2.",
    "The cable throat binding diameter 3.021 mm is correctly marked 'assumed', derived from STR-SIZE's serving rule; the 30 mm twist pitch and the colours are assumed too, and labelled as such.",
    "Decision 3 (stretching the free span to L each frame) lets a served edge drift up to about 1.6 mm along the span over the timeline. That is acceptable for display and is reported."
  ],
  "summary": "Checked the diff (display only, no tests or protected paths touched), the zone diameters against string_spec.json, the serving places against STR-SIZE §4, and by hand the bare length, the cable L (165.58 - 14.0) and the 3.021 binding diameter. The ring code writes exactly d/2 per zone and pins the detail to the cord; PASS-WITH-NOTES."
}
```
