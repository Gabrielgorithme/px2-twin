"""FE-SEAR-1219: dry twin export of a cached sear solve into scratch/fes/dry (checks only).
    python docs/fe/sear_1219/check_export.py <fe_key> <display_mesh 0|1>
"""
import sys, json; sys.path.insert(0,'.')
from pathlib import Path
from tools import fe
from tools.fe import twin
from docs.fe.sear_1219 import latched as L
r=fe.load(sys.argv[1])
out=twin.map_to_twin(r, "Sear#1", "L2_latched_600N_mu030_4140", "dry", allowable=460.0, case_group="latched",
    not_converged=L.NC, display_mesh=(sys.argv[2]=="1"), out_dir=Path("scratch/fes/dry"), quiet=True,
    scaling={"mode":"linear","channel":"N_ns_N","ref_load_N":1040.5})
c=out["check"]; print(json.dumps({k:c.get(k) for k in ("n_matching_points","max_rel_diff_pct","peak_within_one_element","peak_value_within_5pct","peak_value_diff_pct","median_vertex_to_fe_mm","max_vertex_to_fe_mm","nearest_vertex_to_fe_peak_mm","element_size_at_peak_mm")}))
print(out.get("governing_peak")); print([ (n["region"][:30], len(n.get("vertices") or [])) for n in out["not_converged"]])
