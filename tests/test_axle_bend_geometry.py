"""The axle study's lengths follow his saved clamp and cam (AXLE-BEND rework: a clamp 0.5 mm out of date had hidden that the clamps reach the cam)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _json(p):
    return json.loads((REPO / p).read_text(encoding="utf-8"))


def test_lengths_match_the_saved_clamp_and_cam():
    pytest.importorskip("gmsh")
    from docs.axle_bend import geometry as G
    g = _json("docs/axle_bend/geometry.json")
    depth, cam = G.clamp_depth(), G.cam_flat()
    assert depth == pytest.approx(_json("docs/cad/DRYFIRE-GAINS/readback.json")["LimbClamp"]["Default"]["D1@Cut-Extrude1"], abs=0.05)
    assert g["bore_depth_mm"] == pytest.approx(depth, abs=0.05)
    assert g["cam_flat_face_mm"] == pytest.approx(cam, abs=0.05)
    assert g["bore_floor_from_cam_middle_mm"] == pytest.approx(g["bore_mouth_from_cam_middle_mm"] + depth, abs=0.05)
    assert g["gap_axle_end_to_floor_mm"] == pytest.approx(g["bore_floor_from_cam_middle_mm"] - g["axle_length_mm"] / 2, abs=0.05)
    assert g["gap_clamp_to_cam_mm"] == pytest.approx(g["bore_mouth_from_cam_middle_mm"] - cam, abs=0.05)


def test_measuring_leaves_the_process_path_alone():
    """gmsh rewrites the Windows process PATH; a later test in the same process then could not start git."""
    pytest.importorskip("gmsh")
    from docs.axle_bend import geometry as G
    G.cam_flat()
    probe = "import os; print(os.environ.get('PATH', '')); print(os.environ.get('PYTHONPATH', '<unset>'))"
    path, pypath = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout.splitlines()
    assert path == os.environ.get("PATH", "")
    assert pypath == os.environ.get("PYTHONPATH", "<unset>")


def test_the_axle_to_cut_keeps_the_clamps_off_the_cam():
    r = _json("docs/axle_bend/results.json")["chosen"]
    room = _json("docs/axle_bend/geometry.json")["gap_clamp_to_cam_mm"]
    for case, q in r.items():
        assert -q["face_to_cam_mm"] < room and q["cam_push_N"] == 0, case
