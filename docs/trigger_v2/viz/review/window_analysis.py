"""Reviewer: R4 (sear-trigger contact to corner) and R6 (hold angle) re-read from saved trajectories at other
window fractions of the break (D10/D11 use 50 %). Uses the twin's own corner metric and the same edge
interpolation as latch_contact._worst_corner_contact; nothing is re-simulated.

    python docs/trigger_v2/viz/review/window_analysis.py <out.json> <runs_dir> [<runs_dir> ...]
"""
import gzip
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.sims.latch_contact.sim import contact_corner_distances  # noqa: E402

FRACTIONS = (0.5, 0.6, 0.75, 0.9, 1.0)


def geom_of(d):
    piv = d["pivots_B"]
    rel = lambda k: [[x - piv[k][0], z - piv[k][1]] for x, z in d["polygons_B_at_rest"][k]]
    svn = d["polygons_B_at_rest"].get("sear_vs_nut") or None
    if svn:
        svn = [[[x - piv["sear"][0], z - piv["sear"][1]] for x, z in r] for r in svn]
    return {"nut_pivot_B": piv["nut"], "nut_poly": rel("nut"), "sear_pivot_B": piv["sear"], "sear_poly": rel("sear"),
            "trigger_pivot_B": piv["trigger"], "trigger_poly": rel("trigger"), "sear_vs_nut": svn}


def st_dist(f, geom):
    d = contact_corner_distances(SimpleNamespace(**f), geom)
    return min(d["st"].values()) if "st" in d else None


def analyse(path):
    d = json.load(gzip.open(path, "rt"))
    s = d["summary"]
    brk = s["break_deg"]
    out = {"file": path.name, "case": s["case"], "mu": s["mu"], "break_deg": brk, "step": d["solver"]["latch_trigger_step_deg"]}
    if not s["captured"] or not brk:
        out["skip"] = "not captured / no break"
        return out
    geom = geom_of(d)
    latched = [f for f in d["frames"] if f["phase"] == "pull_away" and f["contact_ns_B"] is not None]
    held = [f for f in d["frames"] if f["phase"] == "trigger_pull" and f["contact_st_B"] is not None]
    dist = {id(f): st_dist(f, geom) for f in latched[-1:] + held}
    base = [dist[id(latched[-1])]] if latched else []
    curve = [c for c in d["trigger_curve"] if c.get("sear_held") and c.get("neutral_deg") is not None]
    profile = [(f["trigger_deg"], dist[id(f)]) for f in held]
    out["st_profile"] = [[round(t, 4), None if v is None else round(v, 4)] for t, v in profile]
    out["hold_profile"] = [[c["trigger_deg"], c["neutral_deg"]] for c in curve]
    for fr in FRACTIONS:
        edge = fr * brk
        inside = [f for f in held if f["trigger_deg"] <= edge + 1e-9]
        beyond = sorted([f for f in held if f["trigger_deg"] > edge + 1e-9], key=lambda f: f["trigger_deg"])
        vals = base + [dist[id(f)] for f in inside if dist[id(f)] is not None]
        if inside and beyond and fr < 1.0:
            f0, f1 = max(inside, key=lambda f: f["trigger_deg"]), beyond[0]
            v0, v1 = dist[id(f0)], dist[id(f1)]
            if v0 is not None and v1 is not None and f1["trigger_deg"] > f0["trigger_deg"]:
                w = (edge - f0["trigger_deg"]) / (f1["trigger_deg"] - f0["trigger_deg"])
                vals.append(v0 + w * (v1 - v0))
        hold = [c["neutral_deg"] for c in curve if c["trigger_deg"] <= edge + 1e-9]
        out[f"R4_{int(fr * 100)}"] = round(min(vals), 4) if vals else None
        out[f"R6max_{int(fr * 100)}"] = round(max(hold), 3) if hold else None
    return out


def main(out_json, *dirs):
    rows = []
    for dd in dirs:
        for p in sorted(Path(dd).rglob("*.json.gz")):
            rows.append(analyse(p))
    Path(out_json).write_text(json.dumps(rows))
    print(f"{len(rows)} runs -> {out_json}")


if __name__ == "__main__":
    main(*sys.argv[1:])
