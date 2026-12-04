# Spec for SLIDE-CHK: iglidur slider pressure along the whole stroke, on the drawn geometry

Added 2026-12-04 by the coordinator. Gabriel confirmed the sliders are **iglidur W300** (igus: 60 MPa static, flexural modulus 3500 MPa); the twin's preset already uses W300 (30 MPa design target, assumed). The TWIN-UI survey found the slider model incomplete for the new carriage section, which colours each iglidur slider through the draw.

## Reference
`docs/reference/PX2_Slider_and_Lever_Bench.html`: Gabriel's own earlier bench page (slider and lever engine, mm/N/MPa). It computes the peak flank pressure of each flank along the stroke (front and rear pin, μ on the slot wall, plate bending), with a GO / NO-GO against the static limit and the target. Read its engine (the script from line ~190) and use it as the method reference and as a second, independent model to cross-check against.

## Work
1. **Per-slider flank pressure at every draw sample** (all 8 sliders, front and rear pins), exported in the cycle samples (additive to contract 1.2.x, units MPa, source named). Today: carriage_statics gives one uniform-pressure estimate per pin per sample; slider_beam gives per-slider values only at full draw.
2. **Rear pin on the drawn geometry:** carriage_statics and slider_beam's flank model still use Ø3 in a 4.2 slot for the rear pin; CAD-C made it Ø5 in a 6.2 slot (with a new iglidur cushion). Update from the CAD values (frame-B tables / CAD-C handoff).
3. **pv** (flank pressure × sliding speed) where the cycle gives a sliding speed, against W300's pv limit from igus (state the source); if the cocking speed isn't modelled, say so and give pv at a stated assumed speed, marked assumed.
4. **Cross-check:** the twin's per-slider values vs the bench page's engine on the same inputs, and vs slider_beam at full draw; a small table with the differences, shown the way the shot's two models are (the UI displays it).
5. CAD material: the sliders' SolidWorks material is "iglidur G" in the custom DB; the right grade is W300 — list it for CAD-R (it carries the change), don't open SolidWorks here.

Rules: no invented numbers; μ stays an assumption with the bench page's note (measure it on the bench). `docs/handoffs/SLIDE-CHK.md` with `## Decisions`.

## Payload shape the interface already reads (TWIN-UI, 12-04)
`samples[i].line_contacts = [{id, on_pin, y_range_B, load_N, p_mean_MPa, p_peak_MPa, pv_MPa_mps?}]`, the same shape as slider_beam's line contacts; `slidersOf()` in `px2_twin/web/3d/ws/series.js` (TWIN-UI's branch) reads it, so the carriage panels switch to per-slider values with no page change. Use this shape unless there's a reason not to (then say why).
