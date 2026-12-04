# TWIN-UI2: established (audit round 1 passed, 2026-12-04)

- Viewer string diameter/offset come only from px2_twin/twin/string_spec.py string_spec() (GET /api/twin/string_spec); placeholder Ø2.0 mm, offset 1.0 mm (assumed) until data/string_spec.json exists.
- draw_force string-x table ends at -183.643 mm and carriage_statics rear-pin table at -180.843 mm, so payload samples 112-126 (rear-stop over-travel 1.8 mm) have no load (simulated); viewer holds last value, marked held. docs/handoffs/TWIN-UI2.md
- CAD slider oblongs: front 7.09x4.11 mm Ø3 bore centred; rear 9.06x6.10 mm Ø5 bore, 3.52 mm behind / 5.54 mm ahead of pin (from CAD mesh), twin/slider_outlines_px2_2026-12-04.json

## Superseded: do not use any more

- Viewer strings drawn at CAD cord Ø2.993 mm -> spec-read diameter (placeholder Ø2.0 mm, assumed).
