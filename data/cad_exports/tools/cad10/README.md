# CAD-10 tools: cable-anchor envelope and limb width room (read-only)

Scripts that produced `data/cad_snapshots/2026-12-01_anchor_envelope.json` and `docs/cad/anchor_envelope.md`.
Geometry is read from the export pack `data/cad_exports/2026-11-30_v1` (meshes + Load/Preload transforms, frame B).
Cam, limb and string poses through the stroke come from the twin's `draw_force` (simulated), run with the STR-02 picks.

Run from an empty scratch folder (outputs are written to the current directory), with the venv python, in this order:

    python <tools>/cad10/runsims.py      # sims.json: draw_force for the CAD strings, today's build and the STR-02 picks
    python <tools>/cad10/analyse.py      # static_slices.pkl: static parts sectioned at z 17.99, 18.0, 18.01 and on to 23.0 (step CAD10_DZ, default 0.25; the post band is z 17.99..23.0, so the Tensioner ear top flat at 18.00 is an obstacle except for a post on the ear), plus the mechanism from full draw to the rear stop and the front-pin travel (mech.py, from CAD-02's snapshot)
    python <tools>/cad10/envelope.py     # sweeps.pkl: cam / tip clamp / limb / primary-string sweeps (moving parts sectioned at the same step CAD10_DZ)
    python <tools>/cad10/posemargin.py   # posemargin.json: simulated full draw against the CAD Load pose; checks M_POSE covers it
    python <tools>/cad10/main.py         # free.pkl: free post-centre region (R 8.0), without and with the pose margin
    python <tools>/cad10/knobslot.py     # knobslot.json: CableKnob groove and Tensioner knob-slot numbers
    python <tools>/cad10/carriers.py     # carriers.json
    python <tools>/cad10/anchors.py      # anchors_check.json: cable checks for each pick at its own anchor
    python <tools>/cad10/anchors2.py     # anchors2.json: in the way, nearest points (edge, and recommended with margin)
    python <tools>/cad10/search165.py    # search165.json: nearest clean anchor to B(-165,-15)
    python <tools>/cad10/roomy165.py     # roomy165.json: nearest pair to B(-165,-15) with 3.5 mm flange gap to everything and a clean cable
    python <tools>/cad10/fulldraw.py     # fulldraw.json: the cocking mechanism at full draw and at the rear stop (CAD-02 placement) against the cable, today's knob hardware and the posts
    python <tools>/cad10/pocket.py       # pocket.json: flange gaps to the static parts (nut-pivot screw head, Tensioner ear top flat and below the flange) at the pocket points
    python <tools>/cad10/limbw.py        # limbw.json: first part met growing each limb outward/inward in z
    python <tools>/cad10/contact.py      # contact.json: z band over which each holder bears on each limb
    python <tools>/cad10/passes.py       # passes.json: what today's cable passes, Load and Preload (3D distances)
    python <tools>/cad10/figure.py       # anchor_envelope_top.png
    python <tools>/cad10/build_snapshot.py . <repo>/data/cad_snapshots/2026-12-01_anchor_envelope.json

`run_chain.sh <tools>/cad10 <python>` runs all of it in the current folder. Convergence of the static section step:
run the chain again in another folder with `CAD10_DZ=0.125` and compare with `compare_runs.py <folder a> <folder b>`.

The scripts import each other, so put `<tools>/cad10` on `PYTHONPATH` (or run them with it as the working directory and copy the outputs out).

After the chain, in the same folder: `python <tools>/cad10/doc_tables.py <snapshot>` prints the doc tables.
