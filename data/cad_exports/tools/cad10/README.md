# CAD-10 tools: cable-anchor envelope and limb width room (read-only)

Scripts that produced `data/cad_snapshots/2026-12-01_anchor_envelope.json` and `docs/cad/anchor_envelope.md`.
Geometry is read from the export pack `data/cad_exports/2026-11-30_v1` (meshes + Load/Preload transforms, frame B).
Cam, limb and string poses through the stroke come from the twin's `draw_force` (simulated), run with the STR-02 picks.

Run from an empty scratch folder (outputs are written to the current directory), with the venv python, in this order:

    python <tools>/cad10/runsims.py      # sims.json: draw_force for the CAD strings, today's build and the STR-02 picks
    python <tools>/cad10/analyse.py      # static_slices.pkl: static parts sectioned at z 18.0..23.0
    python <tools>/cad10/envelope.py     # sweeps.pkl: cam / tip clamp / limb / primary-string sweeps
    python <tools>/cad10/main.py         # free.pkl: free post-centre region (R 8.0)
    python <tools>/cad10/carriers.py     # carriers.json
    python <tools>/cad10/anchors.py      # anchors_check.json: cable checks for each pick at its own anchor
    python <tools>/cad10/anchors2.py     # anchors2.json: in the way, nearest feasible points
    python <tools>/cad10/search165.py    # search165.json: nearest clean anchor to B(-165,-15)
    python <tools>/cad10/limbw.py        # limbw.json: first part met growing each limb outward/inward in z
    python <tools>/cad10/contact.py      # contact.json: z band over which each holder bears on each limb
    python <tools>/cad10/passes.py       # passes.json: what today's cable passes, Load and Preload
    python <tools>/cad10/figure.py       # anchor_envelope_top.png

The scripts import each other, so put `<tools>/cad10` on `PYTHONPATH` (or run them with it as the working directory and copy the outputs out).
