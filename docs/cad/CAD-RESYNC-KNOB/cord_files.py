"""CAD-RESYNC-KNOB: the regenerated cord data (data/string_spec.json, docs/cad/CAD-STR/string_geometry.json) against the cables saved in his CAD, as the mesh set of this read has them.
The eye's radius and height are measured on the far side of the knob, where the cable's tube runs round the groove; its two legs meet at the throat.

    python docs/cad/CAD-RESYNC-KNOB/cord_files.py      -> cord_files.json"""
import json
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731


def main():
    sc = trimesh.load(REPO / "data/meshes/px2_2027-01-01/px2.glb", force="scene")
    run = next(r for r in J("data/string_spec.json")["runs"] if r["id"] == "cable")["build"]
    part = J("docs/cad/CAD-STR/string_geometry.json")["parts"]["LoadCableP_ext"]
    sk = {s["name"]: s for s in part["sketches"]}["Path_EyeKnob"]
    arc = next(s for s in sk["segs"] if s["k"] == "A")
    out = {"label": "computed from files; the cable's radius is assumed", "string_spec": {"eye_r_mm": run["knob_eye"]["centreline_radius_mm"], "throat_mm": run["knob_eye"]["throat_from_knob_centre_mm"], "z_mm": run["knob_eye"]["z_B_mm"]},
           "string_geometry": {"eye_r_mm": arc["r"], "z_mm": sk["z"]}, "his_CAD": {}}
    for n in sc.graph.nodes_geometry:
        if not n.startswith("LoadCable") or "_ext" not in n:
            continue
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        V = m.vertices
        K = np.array([-190.4868, 38.5 if V[:, 1].mean() > 0 else -38.6])
        d = V[:, :2] - K
        r = np.hypot(*d.T)
        u = V[np.argmax(r), :2] - K
        far = (r < 14) & (d @ (u / np.linalg.norm(u)) < -2)
        out["his_CAD"][n] = {"eye_r_mm": round(float(r[far].min() + r[far].max()) / 2, 3), "z_mm": round(float(V[far, 2].min() + V[far, 2].max()) / 2, 3), "tube_d_mm": round(float(r[far].max() - r[far].min()), 3), "vertices": int(far.sum())}
    w = [abs(v[k] - out[s][k]) for v in out["his_CAD"].values() for s in ("string_spec", "string_geometry") for k in ("eye_r_mm", "z_mm")]
    out["largest_difference_mm"] = round(max(w), 4)
    (HERE / "cord_files.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    assert len(out["his_CAD"]) == 2 and max(w) <= 0.05


if __name__ == "__main__":
    main()
