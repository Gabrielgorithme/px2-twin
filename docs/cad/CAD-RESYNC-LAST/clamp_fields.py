"""CAD-RESYNC-LAST: the four limb clamps' shot stress colours from today's clamp (clamp_shot.py, axle 2020 N), instead of the
solve on the clamp of 12-17 (axle 1985 N), whose bore end DRYFIRE-GAINS re-cut: it no longer lies on the drawn part (0.65 mm).

Placed from the solve's part frame to each instance transform of the 12-25 CAD read (exact, not fitted); the hand of each clamp is
the one whose vertices fall on the solve. Adds its entry to data/fe_fields/manifest.d/CAD-RESYNC-LAST.json (run after cam_fields.py).

    python docs/cad/CAD-RESYNC-LAST/clamp_fields.py
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE)]
import clamp_shot as C  # noqa: E402
from cam_fields import D, READ, ortho  # noqa: E402

from docs.dryfire.clamp_bore import bore as B  # noqa: E402
from docs.fe.crosscheck import bow_geom as BG  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe import twin  # noqa: E402

MAN = REPO / "data/fe_fields/manifest.d/CAD-RESYNC-LAST.json"
OFF = np.array([0.0, 0.1, 0.0])            # bore.build moves the part by this before placing it


TARGETS = {"LimbClamp#1": ("LimbClamp", 0), "MirrorLimbClamp#1": ("MirrorLimbClamp", 0),
           "LimbClamp_Lower#1": ("LimbClamp@Lower", 0), "MirrorLimbClamp1_Lower#1": ("MirrorLimbClamp1@Lower", 0)}


def main():
    r = fe.solve(C.case(), where="winder", quiet=True)
    f = r.fields()
    nodes = f["nodes"][np.unique(f["tets"][f["body"] == 0])]
    parts = json.loads(READ.read_text(encoding="utf-8"))["parts"]
    Rc, Tc = ortho(BG.R_CLAMP), BG.T_CLAMP
    base = (nodes - Tc) @ Rc.T - OFF       # part frame
    tree = cKDTree(base)
    out = []
    for node, (part, i) in TARGETS.items():
        t = parts[part]["instances"][i]["transform"]
        r1, t1 = ortho(np.array(t[:9]).reshape(3, 3)), np.array(t[9:12])
        v = np.asarray(twin.part_mesh(node, merged=False).vertices, float)
        q = (v - t1) @ r1.T
        flip = lambda s: q * s + [20.0 if s[0] < 0 else 0.0, 0.0, 0.0]  # noqa: E731    the lower clamp is mirrored across its 20 mm width
        best = min((float(np.percentile(tree.query(flip(s))[0], 99)), s) for s in itertools.product((1.0, -1.0), repeat=3))
        M, o = np.diag(best[1]), np.array([20.0 if best[1][0] < 0 else 0.0, 0.0, 0.0])
        mir = np.linalg.det(M) < 0
        A = D if mir else np.eye(3)
        row, about = A @ Rc.T @ M @ r1, Tc @ A
        assert np.linalg.det(row) > 0.999
        d = tree.query(flip(best[1]))[0]
        print(node, part, best, "max", d.max().round(3), flush=True)
        out.append({"part": node, **({"mirror_y": True} if mir else {"mirror_y": False}),
                    "rotate_B": {"R": np.round(row.T, 9).tolist(), "about": np.round(about, 6).tolist(),
                                 "deg": round(float(np.degrees(np.arccos(np.clip((np.trace(row) - 1) / 2, -1, 1)))), 4),
                                 "fit": "the solve's part frame to the part's place in the CAD read data/cad_sync/pending/2026-12-25_resynclast.json (exact, not fitted)"},
                    "translate_B": np.round(t1 - about - (OFF + o) @ M @ r1, 6).tolist()})
    left = out[0]
    assert not left.pop("mirror_y")
    e = {**left, "mirror_parts": out[1:], "fe_key": r["key"], "body": 0, "load_case": "shot_190gr_E37_axle2020", "case_group": "shot_peak",
         "load": "axle 2020 N (1010 N per clamp), the design shot's (SHOT-CORD), the 6.00 axle in contact in the 6.05 bore; limb loads in balance",
         "allowable_MPa": 460.0, "allowable_name": "7075-T6 Sy 460 MPa (rows.json)",
         "source": "today's clamp and cap as one body, DRYFIRE-SETTLE's model at the shot load (docs/cad/CAD-RESYNC-LAST/clamp_shot.py), elastic-plastic, one density",
         "scaling": {"mode": "none", "channel": "clamp_N", "ref_load_N": C.AXLE_N, "note": "contact solve, shown at its own load only. Highest outside the two spots not judged: 226 MPa on the slot face over the bore (u 0.49)"},
         "not_converged": [
             {"where": "blind end of the bore, where the axle's end presses", "at_B": [-67.4, 83.0, 35.45], "radius_mm": 1.8, "values_MPa": [575.0],
              "note": "contact pressure: permanent strain 1.2 % at a node, all in compression, none in tension (clamp_shot.json); judged by strain in docs/dryfire/clamp_bore, not by this colour"},
             {"where": "the solve's own hold at the cap's outer corner (not a real load)", "at_B": [-74.569, 85.59, 27.917], "radius_mm": 2.0, "values_MPa": [604.0],
              "note": "a 0.9 mm ball is kept from moving along z there so the clamp cannot drift; it carries 52 N and bends the metal around it, nothing on the crossbow does"}],
         "display_mesh": False, "peak_to_nearest_vertex": True}
    m = json.loads(MAN.read_text(encoding="utf-8"))
    m["entries"] = [x for x in m["entries"] if x["part"] != "LimbClamp#1"] + [e]
    old = "shot_peak_154gr_E40_c_assembly"
    m["supersedes"] = [x for x in m["supersedes"] if x["part"] != "LimbClamp#1"] + [
        {"part": "LimbClamp#1", "load_case": old, "why": "solved on the clamp of 12-17; replaced by the entry of the same phase below (CAD-RESYNC-LAST, 12-25)"}]
    MAN.write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
