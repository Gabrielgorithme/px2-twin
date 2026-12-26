"""Finds GUIDE-HOLD's and GUIDE-GLUE's code until those branches merge (run from the repository's root):

    mkdir -p scratch/gh_branch
    git archive run2/GUIDE-HOLD docs/dryfire/guide_hold docs/dryfire/hits docs/dryfire/swing | tar -x -C scratch/gh_branch
    git archive run2/GUIDE-GLUE docs/dryfire/guide_glue | tar -x -C scratch/gh_branch"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
import docs.dryfire  # noqa: E402

if not (REPO / "docs/dryfire/guide_glue/loads.py").is_file():
    docs.dryfire.__path__.insert(0, str(REPO / "scratch/gh_branch/docs/dryfire"))
RUNS = next(p for p in (REPO / "scratch/settle/guide_glue", Path("C:/PX2work/wt2/w1/scratch/settle/guide_glue")) if p.is_dir())


def place(occ, v: list, m: list) -> None:
    """Rigid 3x4 matrix m on the volumes v, as mirror + rotation + shift. gmsh's affineTransform turns every face into a spline and
    lost 10.5 mm3 of the plate (checked 12-26)."""
    import math

    import numpy as np

    M = np.array(m, float).reshape(3, 4)
    R, t = M[:, :3], M[:, 3]
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)
    if np.linalg.det(R) < 0:        # part z -> -z first
        occ.mirror(v, 0, 0, 1, 0)
        R = R @ np.diag([1, 1, -1])
    a = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if a > 1e-12:
        w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        assert np.linalg.norm(w) > 1e-9
        occ.rotate(v, 0, 0, 0, *(w / np.linalg.norm(w)).tolist(), a)
    occ.translate(v, *t.tolist())
