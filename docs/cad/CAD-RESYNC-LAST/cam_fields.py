"""CAD-RESYNC-LAST: the twin's cam stress colours from the solves of the saved cam (LeftCam_cf1, CAM-FLOW-CAD and run_cam_latched.py).

Writes data/fe_fields/manifest.d/CAD-RESYNC-LAST.json: three entries (latched, 190 gr shot, dry fire at the cable's peak) and the
retirement of the three fields solved on the cam of 12-13. Each placement is computed, not fitted: FE-CAM's solve frame
(TWIN-1C Load_transform) to the instance transform read from the CAD on 12-25; the right cam is the left one mirrored in its own z.

    python docs/cad/CAD-RESYNC-LAST/cam_fields.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.fe.cam import cam_geom as G  # noqa: E402

READ = REPO / "data/cad_sync/pending/2026-12-25_resynclast.json"
OLD = ("latched_E35_p2_sized", "shot_154gr_E35_p2_sized", "dry_fire_EA300_b_plastic")
D, S = np.diag([1.0, -1.0, 1.0]), np.diag([1.0, 1.0, -1.0])


def ortho(m):
    u, _, vt = np.linalg.svd(m)
    return u @ vt


def place(part, mirror):
    t = json.loads(READ.read_text(encoding="utf-8"))["parts"][part]["instances"][0]["transform"]
    r1, t1 = ortho(np.array(t[:9]).reshape(3, 3)), np.array(t[9:12])
    r0, t0 = ortho(G.R_PART_TO_B), G.T_PART_TO_B
    row = (D @ r0.T @ S @ r1) if mirror else (r0.T @ r1)      # row vectors: placed = (q - about) @ row + t1
    about = t0 @ D if mirror else t0
    assert np.linalg.det(row) > 0.999
    deg = float(np.degrees(np.arccos((np.trace(row) - 1) / 2)))
    return {"rotate_B": {"R": np.round(row.T, 9).tolist(), "about": np.round(about, 6).tolist(), "deg": round(deg, 4),
                         "fit": "FE-CAM's solve frame to the part's place in the CAD read data/cad_sync/pending/2026-12-25_resynclast.json (exact, not fitted)"},
            "translate_B": np.round(t1 - about, 6).tolist()}


def main():
    flow = json.loads((REPO / "docs/cad/CAM-FLOW-CAD/fe.json").read_text(encoding="utf-8"))
    lat = json.loads((HERE / "cam_latched.json").read_text(encoding="utf-8"))["cf1_latched_mid"]
    keys = {v["key"]: k for k, v in flow.items() if isinstance(v, dict) and "key" in v}
    cases = [("latched_E35_cf1", "latched", lat["key"], lat["Tp_N"], lat["Ts_N"], "linear",
              "simulated (latched, limb E 35, p2_sized of CAD-RESYNC-LAST)", "one density (u 0.15)"),
             ("shot_190gr_E37_cf1", "shot_peak", "0f9f7402c2ac80a7", 645.85, 1415.75, "linear",
              "simulated (190 gr shot, limb E 37, DRYFIRE-PARTS set)", "two densities, 171.8 / 170.8 MPa at the cable groove's foot"),
             ("dry_fire_5050N_cf1", "dry_fire", "fab6fd4091825c74", 150.0, 5050.0, "none",
              "simulated (DRYFIRE-SETTLE, the instant the cable peaks)", "two densities, 600.8 / 598.0 MPa at the cable groove's foot")]
    left, right = place("LeftCam", False), place("MirrorLeftCam", True)
    entries = []
    for name, group, key, tp, ts, mode, src, conv in cases:
        assert key in keys or group == "latched", key
        sc = {"mode": mode, "channel": "Ts_N", "ref_load_N": ts, "ref_source": src}
        if mode == "linear":
            sc |= {"ratio_check": {"other_channel": "Tp_N", "ref_ratio": tp / ts, "tol": 0.15}, "valid_u_max": 1.0,
                   "note": "linear elastic LeftCam (7075-T6); scales with Ts_N; ratio_check watches Tp/Ts drift"}
        else:
            sc["note"] = ("elastic solve, shown at its own load: over 460 MPa it says the spot yields, not how high the stress goes. The string post's "
                          "neck peaks at another instant, at string 3100 N (757 MPa elastic, u 1.65): row cam_post_neck, not in this picture")
        entries.append({"part": "LeftCam#1", "mirror_parts": [{"part": "MirrorLeftCam#1", "mirror_y": True, **right}], "fe_key": key, "body": 0,
                        "load_case": name, "case_group": group,
                        "load": f"{src}: Tp {tp:.0f} N on the string groove and post, Ts {ts:.0f} N on the cable groove and boss; frictionless pin in the bore",
                        "allowable_MPa": 460.0, "allowable_name": "7075-T6 Sy 460 MPa (rows.json)",
                        "source": f"the saved cam, docs/cad/CAM-FLOW-CAD/LeftCam_cf1.step (the saved part's shape, 6899.5 mm3); {conv}",
                        "scaling": sc, "display_mesh": False, "peak_to_nearest_vertex": True, **left})
    out = {"supersedes": [{"part": "LeftCam#1", "load_case": c, "why": "solved on the cam of 12-13; replaced by the entry of the same phase below "
                           "(CAD-RESYNC-LAST, 12-25)"} for c in OLD], "entries": entries}
    (REPO / "data/fe_fields/manifest.d/CAD-RESYNC-LAST.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps([left, right], indent=0))


if __name__ == "__main__":
    main()
