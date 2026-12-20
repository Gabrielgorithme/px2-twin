"""FE-SEAR-1219: update the Sear entry of data/fe_fields/manifest.d/FE-TRIG.json from docs/fe/sear_1219/latched.json .
    python docs/fe/sear_1219/register.py      (after docs/fe/sear_1219/latched.py)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
R = json.loads(Path("docs/fe/sear_1219/latched.json").read_text(encoding="utf-8"))
p = Path("data/fe_fields/manifest.d/FE-TRIG.json")
M = json.loads(p.read_text(encoding="utf-8"))
extra_nc = json.loads(sys.argv[1]) if len(sys.argv) > 1 else []
for i, e in enumerate(M["entries"]):
    if e["part"] != "Sear#1":
        continue
    L = R["loads_part_pose"]
    new = {
        "part": "Sear#1",
        "display_mesh": False,
        "display_mesh_note": ("the twin's Sear#1 GLB keeps each half's own split face (two touching shells, 1241.8 mm2) while the "
                              "FE body is the fused sear (1090.9 mm2): -12.2 % in area, over the 0.5 % display-mesh limit, so "
                              "the twin uses the v1.1 twin-vertex field (FE-SEAR-1219)"),
        "mirror_parts": [],
        "fe_key": R["run"]["key"],
        "body": 0,
        "load_case": "L2_latched_600N_mu030_4140",
        "case_group": "latched",
        "material": "7075-T6 (the id keeps FE-TRIG's name '_4140' so the p2_pick variant on px2_2026-12-14 still pairs with it; "
                    "this field is the 7075-T6 sear of Gabriel's 12-20 CAD, FE-SEAR-1219)",
        "load": (f"latched 600 N mu=0.30, latch twin row {R['latch_row']}: N_ns={L['N_ns_N']} N on the nose dowel plus the "
                 f"moment-balancing friction T_ns={L['T_ns_balanced_N']} N, N_st={L['N_st_N']} N on the roller axle, cosine "
                 "bearings on the two cheek holes; pivot bore held as a rigid frictionless pin (FE-SEAR-1219 latched.py)"),
        "allowable_MPa": 460.0,
        "allowable_name": "7075-T6, 460 MPa at 600 N (Gabriel 12-17 all-7075; SEAR-7075D / SEAR-CAD limit; 369.8 MPa at 408 N)",
        "source": ("FE-SEAR-1219 3D sear on the 12-20 CAD STEP (docs/fe/sear_1219/latched.py, docs/fe/inputs/Sear_2026-12-20.step), "
                   "CalculiX C3D10 via tools/fe on Winder, two-density check at the peak"),
        "scaling": {
            "mode": "linear",
            "channel": "N_ns_N",
            "ref_load_N": L["N_ns_N"],
            "ref_source": f"600 N mu 0.30 latched, latch twin {R['latch_row']} (SEAR-CAD / CAD-RESYNC-1219 latch_recheck)",
            "ratio_check": {"other_channel": "N_st_N", "ref_ratio": L["N_st_N"] / L["N_ns_N"], "tol": 0.15},
            "valid_u_max": 1.0,
            "note": "Linear elastic 7075-T6 sear; scales with N_ns_N while N_st_N/N_ns_N stays within 15% of the reference ratio (mu=0.30).",
        },
        "not_converged": R["not_converged"] + extra_nc,
    }
    M["entries"][i] = new
p.write_text(json.dumps(M, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(new, indent=1)[:600])
