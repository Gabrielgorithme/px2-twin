# SLIDE-CHK: established (audit round 1 passed, 2026-12-04)

- Worst iglidur W300 slider flank pressure over the whole stroke is 18.35 MPa (front 2x2 at the rear stop), simulated with mu 0.2 assumed; px2_twin/sims/slider_beam/per_slider.py, docs/handoffs/SLIDE-CHK.md
- Slider pv peak 1.73 MPa m/s at an assumed 0.1 m/s cocking speed, against the igus W300 dry limit of 0.23 MPa m/s (continuous running); assumed speed; docs/handoffs/SLIDE-CHK.md
- On the drawn D5 rear pin the 4.3x0 sliders carry only 5.8-6.6 MPa at full draw (simulated), against 18.6 MPa on the old D3 model; docs/handoffs/SLIDE-CHK.md

## Superseded: do not use any more

- carriage_statics' uniform per-pin flank estimate (12.81 MPa at the rear stop) understates the worst slider: replaced by the per-slider peak of 18.35 MPa (slider_beam.per_slider)
- Slider material 'iglidur G' shown in the twin (a mesh_pipeline naming rule, never read from the CAD): replaced by iglidur W300, to be set in the CAD by CAD-R
