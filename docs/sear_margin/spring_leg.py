"""SEAR-MARGIN: the cocking balance of the stock 1.4 x OD 7 x 3-turn spring at pin D B(-210.50, 12.25) for other cut
lengths of leg S1 (SEAR-CAD spring_s18.check unchanged: rate x0.9/1.0/1.1, leg +-0.1, latch band 39.16-43.1 N mm).
    python docs/sear_margin/spring_leg.py L1 L2 ...  -> docs/sear_margin/spring_leg.json
Labels: spring data assumed, geometry simulated (2D), as SEAR-CAD.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for _p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw", "docs/sear_chk", "docs/trig_stops2"):
    sys.path.insert(0, str(ROOT / _p))
import spring_s18 as S  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
# The S1 leg (y +3.65..+4.85) rides on the sear's +y cheek (y_B >= 3.5), not on the nut-plane slice (|y| <= 3.33) that
# CAD-RESYNC-1219 re-read with the new stop lug in it (on that slice the tracker stops at -30 deg on the lug: artefact).
# Leg tracked on the cheek_p outline of the same read-back (docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json).
_d = json.loads((ROOT / "docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json").read_text())
_o = _d["plates"]["cheek_p"]["outline_B"][0]
S.S4.SVB = Polygon(_o["exterior"], _o["interiors"]).buffer(0).buffer(0.6, 32)
E, SC = S.P.env()
inner = None
for g in S.P.plates().values():
    sh = Polygon(g.exterior.coords); inner = sh if inner is None else inner.intersection(sh)
out = {}
for L in [float(v) for v in sys.argv[1:]]:
    r = S.check((-210.5, 12.25), L, E, inner)
    out[str(L)] = {k: r[k] for k in ("coil_clear", "nominal", "worst_balance", "max_sigma_over_Rm", "shortest_reach_deg")}
    print(L, r["nominal"]["balance"], r["worst_balance"]["case"], r["worst_balance"]["balance"], r["max_sigma_over_Rm"], r["shortest_reach_deg"], flush=True)
    (HERE / "spring_leg.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
