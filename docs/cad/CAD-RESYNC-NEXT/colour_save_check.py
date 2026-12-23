"""Colour save of 2026-12-23 00:37: compare two dumps of colour_save_dump.py (accepted CAD against the CAD after the save).

    python docs/cad/CAD-RESYNC-NEXT/colour_save_check.py <folder with the dumps> docs/cad/CAD-RESYNC-NEXT/colour_save_2026-12-23.json

Dumps: old_* = the 12-22 backup zip (its 179 CAD files hash equal to the accepted read), extracted to a scratch folder;
new_* = Gabriel's files, read-only. `_rebuilt` / `_switched`: the scratch copy after EditRebuild3 in Preload, then after
the switch to Load. Rebuilds and switches were made on the scratch copy only; new_load was opened directly in Load, which
SolidWorks solves on opening because the file is now saved in Preload.

Same: component names, files, configurations, suppression, flexible/rigid, fixed, hidden, transforms (0.001 mm, 1e-6 in
rotation), feature and mate lists with their suppression, errors and dimensions. Colours are counted apart.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path, PureWindowsPath

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import sha256  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

TOL_MM, TOL_R = 1e-3, 1e-6


def rel(p):
    m = re.search(r"(Assemblies|Components|Fasteners|Bearings)[\\/].*$", p)
    return m.group(0).replace("\\", "/") if m else PureWindowsPath(p).name


def compare(old, new):
    o, n = old["components"], new["components"]
    r = dict(config=[old["config"], new["config"]], components=[len(o), len(n)], names_equal=set(o) == set(n), moved={},
             state={}, colour=Counter(), feature_diff={}, max_mm=0.0, max_rot=0.0, n_placed=0)
    for k in sorted(set(o) & set(n)):
        a, b = o[k], n[k]
        for f in ("config", "suppression", "solving", "fixed", "hidden"):
            if a[f] != b[f]:
                r["state"].setdefault(k, {})[f] = [a[f], b[f]]
        if rel(a["path"]) != rel(b["path"]):
            r["state"].setdefault(k, {})["path"] = [a["path"], b["path"]]
        if a["colour"] != b["colour"]:
            r["colour"][rel(b["path"])] += 1
        if (a["transform"] is None) != (b["transform"] is None):
            r["state"].setdefault(k, {})["transform"] = [a["transform"], b["transform"]]
        elif a["transform"]:
            d = max(abs(x - y) for x, y in zip(a["transform"][9:12], b["transform"][9:12])) * 1e3
            dr = max(abs(x - y) for x, y in zip(a["transform"][:9], b["transform"][:9]))
            r["n_placed"] += 1
            r["max_mm"], r["max_rot"] = max(r["max_mm"], d), max(r["max_rot"], dr)
            if d > TOL_MM or dr > TOL_R:
                r["moved"][k] = [round(d, 5), round(dr, 8), "suppressed" if b["suppression"] == 0 else "active"]
    r["assemblies"] = {}
    for k in sorted(set(old["assemblies"]) | set(new["assemblies"])):
        a, b = old["assemblies"].get(k), new["assemblies"].get(k)
        if a is None or b is None:
            r["feature_diff"][k] = "only on one side"
            continue
        r["assemblies"][k] = [len(a["features"]), len(b["features"]), sum(len(f[5]) for f in b["features"] if isinstance(f[5], dict)),
                              sum(1 for f in b["features"] if not isinstance(f[5], dict)), [a["active"], b["active"]]]
        diff = []
        if a["configs"] != b["configs"]:
            diff.append(["configs", a["configs"], b["configs"]])
        fa, fb = a["features"], b["features"]
        if [f[:4] for f in fa] != [f[:4] for f in fb]:
            ca, cb = Counter(map(str, (f[:4] for f in fa))), Counter(map(str, (f[:4] for f in fb)))
            diff.append(["features", list((ca - cb))[:20], list((cb - ca))[:20], "order only" if ca == cb else ""])
        else:
            for x, y in zip(fa, fb):
                if x[4] != y[4]:
                    diff.append(["error code", x[1], x[4], y[4]])
                if type(x[5]) is not type(y[5]) or (isinstance(x[5], dict) and (set(x[5]) != set(y[5]) or any(
                        abs(x[5][q] - y[5][q]) > 1e-6 for q in x[5]))):
                    diff.append(["dims", x[1], x[5], y[5]])
        if diff:
            r["feature_diff"][k] = diff
    r["colour"] = dict(r["colour"])
    r["same"] = r["names_equal"] and not (r["moved"] or r["state"] or r["feature_diff"])
    return r


PAIRS = (("old_preload", "new_preload"), ("old_preload_rebuilt", "new_preload"), ("old_load", "new_load"),
         ("old_load_switched", "new_load"), ("old_load", "old_load_switched"))


def main(folder, out):
    d = {k: json.loads((Path(folder) / f"{k}.json").read_text(encoding="utf-8")) for k in sorted({x for p in PAIRS for x in p})}
    res = {}
    for a, b in PAIRS:
        r = compare(d[a], d[b])
        r["colour_compared"] = all(isinstance(c["colour"], list) for x in (a, b) for c in d[x]["components"].values())
        if not r["colour_compared"]:
            r["colour"] = None      # one of the two dumps was taken before the appearances were read
        res[f"{a} -> {b}"] = r
    load = d["new_load"]["components"]
    rec = json.loads((REPO / "data/cad_sync/records/2026-12-22_resyncnext.json").read_text(encoding="utf-8"))
    inst = {i["name"]: i["transform"] for p in rec["parts"].values() for i in p["instances"]}
    active = {k for k, c in load.items() if c["suppression"] and c["path"].upper().endswith(".SLDPRT")}
    off = {k: round(max(abs(x - y * 1e3) for x, y in zip(t[9:12], load[k]["transform"][9:12])), 5) for k, t in inst.items()}
    F = rec["cad_files"]["files"]
    now = {k: sha256(S.PX2_DIR / k) for k in S.cad_file_list()}
    json_out = dict(
        what="Gabriel's save of 2026-12-23 00:37 against the accepted read 2026-12-22_resyncnext (colour_save_check.py)",
        cad_files=dict(n=len(now), same_list=set(now) == set(F),
                       changed={k: dict(read=F[k]["sha256"], now=v) for k, v in now.items() if k in F and F[k]["sha256"] != v}),
        accepted_read_vs_new_load=dict(instances=len(inst), same_instances=active == set(inst),
                                       over_0p001_mm={k: v for k, v in off.items() if v > TOL_MM}),
        pairs=res)
    Path(out).write_text(json.dumps(json_out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in json_out.items() if k != "pairs"}, indent=1))
    for k, r in res.items():
        print(k, "| state", len(r["state"]), "| features", list(r["feature_diff"]), "| over 0.001 mm",
              {n: v[0] for n, v in r["moved"].items() if v[0] > TOL_MM}, "| turned only", sum(v[0] <= TOL_MM for v in r["moved"].values()),
              "| colour", r["colour"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
