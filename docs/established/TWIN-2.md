# TWIN-2: established (audit round 1 passed, 2026-12-04)

- The 3D viewer reads cycle contract v1 (POST /api/cycle, n 241, shapes on); the fields it uses are the V1_READS block in px2_twin/web/3d/cycle.js, checked on the default payload by test_v1_payload_has_every_field_the_reader_reads (px2_twin/web/3d/test_viewer3d.py)
- On screen, numbers are the nearest payload sample; drawing is blended only between two samples of the same segment (px2_twin/web/3d/playback.js); window.PX2V.readouts() and sampleIndex() expose them for tests (px2_twin/web/3d/viewer.js)
- Force arrows use one global scale, default 0.02 mm/N (assumed display choice), legend arrow equal to arrow length per N (px2_twin/web/3d/overlays.js)

## Superseded: do not use any more

- VIS-01 draft adapter as the viewer's reader -> contract v1 reader readV1; the draft stays only as fallback (?contract=draft or /api/cycle failure)
- Force arrows as thin lines at 0.05 mm/N with always-on labels -> 3D arrows at 0.02 mm/N default with legend, hover and pin labels
