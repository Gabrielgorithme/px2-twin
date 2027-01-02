# BAR-TOP-LOAD: the knob hole's edge of the new cable bar at the strongest dry fire, before he mills it

From the audit of TENS-TOPO (2 January 2027). On `Tensioner_final.step` the upper edge of the knob hole reads u 0.91 of yield at 5050 N. At the top of the cable band, 5350 N, the 0.96 Gabriel accepted that morning ("up to 96 % at worst") is scaled, not solved, and every solve of it uses one knob size and one fit, while `docs/dryfire/knob_b/README.md` shows that more play moves the load (the knob itself from 0.80 to 0.91 between 0.02 and 0.03 mm). Real limit: no yield in one dry fire (460 MPa).

## Do
1. `judge tip` on the final bar at 5350 N with the least favourable knob size and spigot play that his own make allows (sizes and play from the knob's build sheet, source named). Two meshes at the edge, as in TENS-TOPO. Beside it the same mesh at 5050 N with the fit used so far, so that load and fit are seen apart.
2. Yield: u as before. At 1 or over: how deep and how wide the metal yields, and the smallest cure, in this order: a fit he can hold at the bench (play, torque), then hidden metal under the knob. Solve the cure once. His shape stays.
3. The knob's screw on this bar: shot fatigue and the nominal dry fire redone from the same model (KNOB-B-MESH's 0.12 and 0.42 were made on the old bar).
4. Put the result in the bar's numbers (`docs/tens_topo/`) and, if the fit matters, one line in `docs/strings/BUILD_STRINGS.md` where he fits the knob.

## Don't
His CAD, any limit, the bar's visible shape. Worst at or under 0.96 (what Gabriel was told): report it, no question. Above 0.96: needs_human (coordinator) with the number, its cause and the cure.
