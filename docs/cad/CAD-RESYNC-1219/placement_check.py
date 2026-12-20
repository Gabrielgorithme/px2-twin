"""CAD-RESYNC-1219: what moved in the parts the guard refused for placement only, across three reads of PX2 (Load):
the reference (data/cad_sync/reference.json), CAD-STALE's 12-19 read and this task's 12-20 read (same CAD files as
12-19 for these parts). Per instance: translation change (mm), largest rotation-matrix entry change, the rotation axis
in the part frame, and its angle; for the needles, their distance to the roller axle.

    python docs/cad/CAD-RESYNC-1219/placement_check.py  -> docs/cad/CAD-RESYNC-1219/placement_check.json
Labels: measured (CAD read-back, SolidWorks API).
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
READS = {"reference": ROOT / "data/cad_sync/reference.json",
         "12-19 CAD-STALE": ROOT / "data/cad_sync/pending/2026-12-19_cadstale.json",
         "12-20 CAD-RESYNC-1219": ROOT / "data/cad_sync/pending/2026-12-20_resync1219.json"}
PARTS = ["ArmSpacer", "PlateArm", "PlateArm_ M", "PlateMidarmV2", "PlateMidarmV2_M", "PlateSliderV3", "PlateSliderV3_M",
         "M4x14", "SearNeedle"]
AXLE_XZ = (-202.2728, 0.9687)   # SearRollerAxle-1 in all three reads


def tf(i):
    a = i["transform"]
    return np.array(a[:9]).reshape(3, 3), np.array(a[9:12])


def main():
    R = {k: json.loads(p.read_text(encoding="utf-8"))["parts"] for k, p in READS.items()}
    out = {"_labels": "measured (CAD read-back)", "reads": {k: str(p.relative_to(ROOT)) for k, p in READS.items()}, "parts": {}}
    for part in PARTS:
        ref = {i["name"]: i for i in R["reference"][part]["instances"]}
        rows = []
        for rk in ("12-19 CAD-STALE", "12-20 CAD-RESYNC-1219"):
            for i in R[rk][part]["instances"]:
                o = ref.get(i["name"])
                if o is None:
                    continue
                R1, t1 = tf(i)
                R0, t0 = tf(o)
                D = R1 @ R0.T
                sk = 0.5 * np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]])
                ang = math.degrees(math.asin(min(1.0, float(np.linalg.norm(sk)))))   # precise for small angles
                w, v = np.linalg.eig(D)
                ax = np.real(v[:, int(np.argmin(abs(w - 1)))])
                row = {"read": rk, "instance": i["name"], "dt_mm": round(float(np.linalg.norm(t1 - t0)), 5),
                       "drot_max": float(f"{np.max(abs(R1 - R0)):.3e}"), "angle_deg": round(ang, 4),
                       "axis_part": [round(float(x), 4) for x in ax / np.linalg.norm(ax)] if ang > 1e-3 else None}
                if part == "SearNeedle":
                    row["r_to_axle_mm"] = round(math.hypot(t1[0] - AXLE_XZ[0], t1[2] - AXLE_XZ[1]), 4)
                    row["r_to_axle_ref_mm"] = round(math.hypot(t0[0] - AXLE_XZ[0], t0[2] - AXLE_XZ[1]), 4)
                rows.append(row)
        out["parts"][part] = {"max_dt_mm": max(r["dt_mm"] for r in rows), "max_angle_deg": max(r["angle_deg"] for r in rows),
                              "rows": rows}
        print(part, out["parts"][part]["max_dt_mm"], out["parts"][part]["max_angle_deg"],
              {r["read"]: (r["dt_mm"], r["angle_deg"], r["axis_part"]) for r in rows[:1] + rows[-1:]})
    (HERE / "placement_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
