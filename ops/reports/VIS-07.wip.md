# VIS-07 wip (rework 3, after audit VIS-07.3)

Done (commits 9e9256e, 2bac645): render checks now assert every statement of the layer view from the JSON and frame B.
New module px2_twin/web/checks/latch_layers_expect.py; new checks in latch_layers_checks.py: side_marks_check (markers,
both label lines, pin crosses, toggle diff), scale_bar_check, faces_check (step 07), stack_check (thickness labels,
ruler extras and ticks, z labels, contact label and bar), table_check (+ tooltip), lists_check (+ badge), colour_check,
colour_every_layer_check (steps 01, 09), voids_check (step 01). View code unchanged. Baseline 11/11 PASS.
Mutations: auditor's C2 C3 C8 C9 C10 and N1-N18 added to latch_layers_mutations.py.

Next: full mutation run (python px2_twin/web/checks/latch_layers_mutations.py, about 40 min on WINDER), then
regenerate docs/show/checks (archive old vis07 JSON/PNGs to docs/show/checks/_archive/vis07_audit3/ first),
own tests, full suite once, report, submit.

Gotcha: Chrome moves a canvas from GPU to CPU raster after repeated getImageData; first render differs by a few
levels on AA edges. toggle_diff() cycles the toggle once before the reference image.
