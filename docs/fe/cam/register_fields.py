"""Register the FE-CAM twin fields in data/fe_fields/manifest.d/FE-CAM.json from docs/fe/cam/results.json.

Run after `run_fe_cam.py --stage main`, then `python -m tools.fe export-all` (no solve: the fe_keys are cached).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.core.allowables import SY_7075_MPA, SY_7075_NAME  # noqa: E402

RESULTS = REPO / "docs" / "fe" / "cam" / "results.json"
OUT = REPO / "data" / "fe_fields" / "manifest.d" / "FE-CAM.json"

ALLOW = SY_7075_MPA
ALLOW_NAME = f"{SY_7075_NAME} (rows.json)"

# (results case, manifest load_case, case_group, scaling mode)
FIELD_CASES = (
    ("latched_E35_p2_sized", "latched_E35_p2_sized", "latched", "linear"),
    ("shot_154gr_E35_p2_sized", "shot_154gr_E35_p2_sized", "shot_peak", "linear"),
    ("dry_fire_EA300_b_plastic", "dry_fire_EA300_b_plastic", "dry_fire", "none"),
)


def build() -> dict:
    res = json.loads(RESULTS.read_text(encoding="utf-8"))
    sc = res["probe"]["sharp_corner_divergence"]
    nc = [{
        "where": "z=0 R11 hub step sharp inside corner",
        "at_B": sc[-1]["at_B_mm"],
        "radius_mm": 1.0,
        "values_MPa": [row["vm_MPa"] for row in sc],
        "note": "sharp inside corner at the z=0 R11 hub step (no CAD fillet): grows with refinement "
                f"(h {' -> '.join(str(row['h_mm']) for row in sc)} mm); never quoted as a stress",
    }]
    entries = []
    for cname, load_case, group, mode in FIELD_CASES:
        c = res["cases"][cname]
        lc = c["load_case"]
        Tp, Ts = float(lc["Tp_N"]), float(lc["Ts_N"])
        load = (f"{lc['label']}: Tp {Tp:.1f} N wrapped primary track + post, Ts {Ts:.1f} N wrapped R11 cable groove + "
                f"H1 boss, axle {float(lc['axle_sim_N']):.1f} N; frictionless radial pin on the bore"
                + (", D'Alembert spin-up torque" if group != "latched" else ""))
        if mode == "linear":
            scaling = {"mode": "linear", "channel": "Ts_N", "ref_load_N": Ts, "ref_source": lc["label"],
                       "ratio_check": {"other_channel": "Tp_N", "ref_ratio": Tp / Ts, "tol": 0.15}, "valid_u_max": 1.0,
                       "note": "linear elastic LeftCam (7075-T6); scales with Ts_N; ratio_check watches Tp/Ts drift"}
        else:
            scaling = {"mode": "none", "channel": "Ts_N", "ref_load_N": Ts,
                       "note": "elastic-plastic 7075-T6 dry fire (DRY-PAST b, EA 300 kN), baked at the reference load"}
        entries.append({
            "part": "LeftCam#1", "mirror_parts": ["MirrorLeftCam#1"], "fe_key": c["fe_key"], "body": 0,
            "load_case": load_case, "case_group": group, "load": load,
            "allowable_MPa": ALLOW, "allowable_name": ALLOW_NAME,
            "source": f"FE-CAM (docs/fe/cam/run_fe_cam.py, {c['name']})",
            "scaling": scaling, "not_converged": nc,
            # twin-vertex field only: the straight-edged C3D10 far field (h 2.5 mm) gives an FE boundary 1.09 % smaller
            # in area than the twin part (dmesh self-check limit 0.5 %); the live FE-surface overlay is skipped, not loosened
            "display_mesh": False,
            # the twin R0.2 fillets are tessellated coarser than the FE peak: carry the converged peak onto the nearest vertex
            "peak_to_nearest_vertex": True,
        })
    return {"entries": entries}


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build(), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")
