"""TRIGGER-FIELD: writes data/fe_fields/manifest.d/TRIGGER-FIELD.json from results.json (three trigger parts) and
PLATE-ROUNDS-CAD's solve of the saved right carriage plate. Then: python -m tools.fe export-all.
    python docs/fe/trig_field/register.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.fe.trig import geom  # noqa: E402

R = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
FINE = R["cases"]["trigfield_600_h70"]
CASE = "latched_600N_mu030_saved_1222"
ALLOW = "7075-T6 Sy 460 MPa (px2_twin/core/allowables.py)"


def placement(part):
    """Solve frame (FE-TRIG's trigger pose) -> the part's place in the current CAD: turned 0.80 deg about the pivot region."""
    ref = json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"][part]
    t = ref["instances"][0]["transform"]
    new = np.eye(4)
    new[:3, :3], new[:3, 3] = np.reshape(t[:9], (3, 3)).T, t[9:12]
    old = np.array(geom._trig_transform()).reshape(4, 4)
    old[1, 3] = new[1, 3]
    M = new @ np.linalg.inv(old)
    U, _, V = np.linalg.svd(M[:3, :3])
    rot = U @ V
    about = np.array([geom.TRIG_PIVOT_B[0], 0.0, geom.TRIG_PIVOT_B[1]])
    move = M[:3, :3] @ about + M[:3, 3] - about
    return ({"R": np.round(rot, 9).tolist(), "about": about.tolist(), "deg": round(float(np.degrees(np.arctan2(rot[2, 0], rot[0, 0]))), 4),
             "fit": "FE-TRIG's solve frame to the part's place in the CAD record data/cad_sync/reference.json (rigid)"},
            np.round(move, 6).tolist())


def trigger(part, body):
    rot, move = placement(part)
    p = FINE["parts"][part]
    e = {"part": f"{part}#1", "mirror_parts": [], "fe_key": FINE["key"], "body": body, "load_case": CASE, "case_group": "latched",
         "load": "latched at the 600 N string, mu 0.30: roller push N_st 420.4 N on the block's R4 face, balanced by the finger pull in the "
                 "groove; pivot pin held at |y| >= 5.5 mm, block bonded to its pocket at three patches",
         "allowable_MPa": 460.0, "allowable_name": ALLOW,
         "source": f"TRIGGER-FIELD: FE-TRIG's service model on the parts saved in the CAD 12-21/12-22 (docs/fe/trig_field/solve.py); peak "
                   f"{p['peak']['vm_MPa']} MPa, {R['change_pct_coarse_to_fine'][part]:+.1f} % between two densities",
         "scaling": {"mode": "linear", "channel": "N_st_N", "ref_load_N": 420.4, "ref_source": "600 N string, mu 0.30, R4 block (TRIG-SELFHOLD)",
                     "valid_u_max": 1.0, "note": "Linear elastic: scales with the roller's push N_st."},
         "display_mesh": False, "display_mesh_note": "drawn on the twin's own vertices, as the field it replaces (FE-EXPORT Decision 12)",
         "peak_to_nearest_vertex": True, "rotate_B": rot, "translate_B": move}
    if part == "TriggerReleaseBlock":
        e["not_converged"] = []
        e["accuracy"] = {"level": "approximate", "note": "coarse twin model (238 vertices): 6 of 20 check points coincide (exact). The colours "
                         "under-show the small hot spot in the dowel hole: 184 MPa there, 114 MPa at the highest vertex. The roller's contact pressure is not in the colours: "
                         "u 0.84 at the 600 N string (docs/fe/trig_field/contact.json)"}
    else:
        s = 1.0 if part == "TriggerLeft" else -1.0
        e["not_converged"] = [{"region": "pocket fillet at the end of the bonded seat patch", "at_B": [-198.92, s * 3.28, -1.8], "radius_mm": 0.6,
                               "reason": "The block is bonded to its pocket at patches that end here: a corner of the model, not of the part."}]
    return e


def plate():
    old = next(e for e in json.loads((ROOT / "data/fe_fields/manifest.d/FE-COCK.json").read_text(encoding="utf-8"))["entries"]
               if e["part"] == "PlateSliderV3_M#1")
    keep = ("part", "body", "case_group", "scaling", "display_mesh", "peak_to_nearest_vertex")
    return dict({k: old[k] for k in keep}, load=old["load"], fe_key="4187590c626daff2", load_case="latched_rear_stop_E40_rounds_1222",
                allowable_MPa=338.0, allowable_name="7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)",
                source="PLATE-ROUNDS-CAD: the plate as saved 12-22 (lane round R1.2, recess round 0.35), docs/cad/PLATE-ROUNDS-CAD/fe_rounds.json "
                       "'saved', two densities; at the design limb (E 37) 285.8 MPa, u 0.846",
                display_mesh_note="drawn on the twin's own vertices, as the field it replaces", not_converged=[])


def main():
    why = "solved on an older shape of the part; replaced by the entry below (TRIGGER-FIELD, 12-23)"
    old = [("TriggerLeft#1", "L2_latched_600N_mu030_7075"), ("TriggerRight#1", "L2_latched_600N_mu030_7075"),
           ("TriggerReleaseBlock#1", "L2_latched_600N_mu030_O1_D2"), ("PlateSliderV3_M#1", "latched_rear_stop_E40_cock")]
    out = {"supersedes": [{"part": p, "load_case": c, "why": why} for p, c in old],
           "entries": [trigger(p, b) for b, p in enumerate(R["steps"])] + [plate()]}
    (ROOT / "data/fe_fields/manifest.d/TRIGGER-FIELD.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
