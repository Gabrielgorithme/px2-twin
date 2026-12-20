"""SEAR-BACKER: the backer 3D contact rows on the saved geometry, old -> new.

The saved slot and bar equal SEAR-MARGIN's FE geometry (docs/sear_backer/geom_check.json: slot Hausdorff 0.0007 mm,
bar 0.0004 mm, chunk volume change -7.027 mm3 vs the saved part's -7.031 mm3; the mesh's finest size is 0.06 mm), so the
cases of docs/sear_margin/fe/hss_fe.py @51c6f964 (adapted copy of FE-PLATES-1219 backer.py @55704412) are the
saved-geometry cases and their keys are re-asked from the fe_cache, never relaunched:
  600 N secant 200: key 82eac70acb655e4d (tools/fe result, three passes, converged);
  408 N secant 200: key 29c80034f662362b, finest pass collected by fe_collect_408.py (result.json never written).
    python docs/sear_backer/fe_rows.py  -> docs/sear_backer/fe_rows.json
Labels: simulated (CalculiX); slot-edge peaks at a sharp contact edge, not converged.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))
from tools import fe  # noqa: E402
import hss_fe as H  # noqa: E402

def main():
    c = H.case(*H.SLOTS["secant200_600"]); k = fe.case_key(c)
    assert k == "82eac70acb655e4d" and fe.is_cached(k), k
    r = fe.load(k)
    bp = H.body_peaks(r)
    r408 = json.loads((HERE / "fe_408.json").read_text())
    k408 = fe.case_key(H.case(*H.SLOTS["secant200_408"]))
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "hss_fe_commit": "51c6f964", "lineage": "FE-PLATES-1219 backer.py @55704412",
      "secant200_600": {"key": k, "F_N": 1140.9, "peak_vm_MPa": round(float(r["peak_vm"]), 1), "limit_MPa": 1300.0,
                        "u": round(float(r["peak_vm"]) / 1300.0, 3), "converged": r.get("converged"), "convergence": r.get("convergence"),
                        "peaks_by_pass": [round(float(p["vm"]), 1) for p in r.get("peaks_by_pass") or []],
                        "nodes_by_pass": [p["nodes"] for p in r.get("peaks_by_pass") or []], "body_peaks": bp},
      "secant200_408": {"key": k408, "key_matches_29c80034f662362b": k408 == "29c80034f662362b", "F_N": 866.1,
                        "peak_vm_MPa": r408["bodies"]["bar"]["vm_MPa"], "limit_MPa": 743.0, "u": r408["u_bar"],
                        "n_nodes": r408["n_nodes"], "body_peaks": r408["bodies"], "balance_error_pct": r408.get("balance_error_pct"),
                        "ratio_to_600N": round(r408["bodies"]["bar"]["vm_MPa"] / float(r["peak_vm"]), 4), "force_ratio": round(866.1 / 1140.9, 4)},
      "old_7075_bar_FE-PLATES-1219": {"secant200_600_MPa": 688.5, "u_600": 1.50, "slot_edges_600_MPa": {"plus": 912, "minus": 1210}}}
    (HERE / "fe_rows.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
