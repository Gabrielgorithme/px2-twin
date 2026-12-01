"""TRIG-14 (audit 1, finding 1): the twin's closing push check (latch_push_angle, limit atan(mu)) across step levels.

    python docs/trigger_v3/nut_pivot_push_steps.py <runs.jsonl> [out.md]

The latching phase (relax()) is not converged in step (request SUP-1796158780). A push status is counted here only
where it is the same at every step level computed for that run; otherwise it is "not established". The check and its
limit are the twin's, unchanged. The push angle does not depend on the string force (517 and 600 N give the same value
at the preset step on all 228 pairs), so the 517 N step runs stand for both loads. Values `simulated`.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def table(path):
    rows = [json.loads(l) for l in open(path)]
    rows = [r for r in rows if "error" not in r and not (r.get("kw") or {})]
    by_f = defaultdict(dict)
    for r in rows:
        if r["step_div"] == 1.0:
            by_f[(r["design"], r["case"], r["mu"])][r["F_req"]] = r["min_push_deg"]
    f_dep = [k for k, v in by_f.items() if len(v) == 2 and abs(v[517.0] - v[600.0]) > 1e-9]
    g = defaultdict(dict)
    for r in rows:
        if r["F_req"] == 517.0:
            g[(r["design"], r["case"], r["mu"])][r["step_div"]] = (r["min_push_deg"], r["checks"]["latch_push_angle"]["status"])
    out = []
    for (d, c, mu), v in sorted(g.items()):
        if len(v) < 2:
            continue
        lim = math.degrees(math.atan(mu))
        sts = {s for _, s in v.values()}
        cls = sts.pop() if len(sts) == 1 else "not established"
        vals = [v[k][0] for k in sorted(v)]
        out.append({"design": d, "case": c, "mu": mu, "limit_deg": lim, "levels": sorted(v),
                    "push_deg": vals, "status": cls, "spread_deg": max(vals) - min(vals),
                    "margin_min_deg": min(vals) - lim, "margin_max_deg": max(vals) - lim})
    return out, f_dep


def main(path, out_md=None):
    rows, f_dep = table(path)
    L = ["| design | case | μ | limit ° | step levels | push ° at each level | spread ° | status over the levels |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['design']} | {r['case']} | {r['mu']} | {r['limit_deg']:.2f} | {', '.join('/%g' % k for k in r['levels'])} | "
                 f"{' / '.join('%.3f' % x for x in r['push_deg'])} | {r['spread_deg']:.2f} | {r['status']} |")
    cnt = defaultdict(lambda: defaultdict(int))
    for r in rows:
        cnt[r["design"]][r["status"]] += 2            # both loads
    L += ["", "| design | runs (both loads) | PASS at every level | FAIL at every level | not established |", "|---|---|---|---|---|"]
    for d, c in cnt.items():
        L.append(f"| {d} | {sum(c.values())} | {c['PASS']} | {c['FAIL']} | {c['not established']} |")
    L += ["", f"Force dependence of the push at the preset step: {len(f_dep)} (design, case, μ) with 517 ≠ 600 N."]
    text = "\n".join(L) + "\n"
    print(text)
    if out_md:
        Path(out_md).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
