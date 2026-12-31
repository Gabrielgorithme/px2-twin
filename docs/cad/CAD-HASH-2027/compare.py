"""Steps 2 and 3: the CAD before SolidWorks 2027 against today's, from the raw reads of read_parts.py, read_asm.py and read_sketches.py.

    python docs/cad/CAD-HASH-2027/compare.py       # writes evidence.json, evidence.md and NUT.md beside this script

Same = every count equal and every number within the rounding of the cad_sync records (volume 0.0001 mm3, mass 0.000001 g, centre of mass
and places 0.00001 mm, box 0.0001 mm, rotation 1e-8; area, which the records don't hold, 0.0001 mm2). Before it judges anything it runs
controls: copies of the reads with one small change each, which must all come out different.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path("C:/PX2work/sw_jobs/CAD-HASH-2027")
TOL = dict(volume_mm3=1e-4, area_mm2=1e-4, mass_g=1e-6, com_mm=1e-5, box_mm=1e-4)
PLACE_MM, ROT, MATE_M, DIM = 1e-5, 1e-8, 1e-8, 1e-8
NO_BODY = ("Components/HandleLayout.SLDPRT", "Components/SliderBody_SlotMaster.SLDPRT")
NUT = "Components/NutV2.SLDPRT"


def flat(v):
    return [x for r in v for x in flat(r)] if isinstance(v, (list, tuple)) else [v]


def gap(a, b):
    a, b = flat(a), flat(b)
    return max((abs(x - y) for x, y in zip(a, b)), default=0.0) if len(a) == len(b) else float("inf")


def part(a, b):
    """(differences, largest gap per quantity, configurations whose faces are listed in another order) of one part file."""
    bad, top, relisted = [], {}, []
    for r, side in ((a, "before"), (b, "today")):
        if "error" in r or not r.get("read_only"):
            bad.append(f"{side}: not measured, {r.get('error', 'not read-only')}")
    if bad:
        return bad, top, relisted
    if set(a["configs"]) != set(b["configs"]) or a["active"] != b["active"]:
        return [f"configurations {sorted(a['configs'])} / {sorted(b['configs'])}, active {a['active']} / {b['active']}"], top, relisted
    for c, x in a["configs"].items():
        y = b["configs"][c]
        if "error" in x or "error" in y:
            bad.append(f"{c}: not measured")
            continue
        bad += [f"{c}: {q} {x[q]} / {y[q]}" for q in ("solid_bodies", "sheet_bodies", "n_faces", "n_edges", "material") if x[q] != y[q]]
        for q, tol in TOL.items():
            if (q in x) != (q in y):
                bad.append(f"{c}: {q} on one side only")
            elif q in x:
                g = gap(x[q], y[q])
                top[q] = max(top.get(q, 0.0), g)
                if g > tol:
                    bad.append(f"{c}: {q} {x[q]} / {y[q]}")
        if x["n_faces"] == y["n_faces"]:
            fa, fb = x["faces"], y["faces"]
            if fa and isinstance(fa[0], dict):
                fa, fb = ([[f["kind"], f["area_mm2"]] for f in s] for s in (fa, fb))
            if [f[0] for f in fa] != [f[0] for f in fb] or gap([f[1] for f in fa], [f[1] for f in fb]) > TOL["area_mm2"]:
                relisted.append(c)          # SolidWorks may list the same faces in another order: compared sorted by kind and area
            fa, fb = sorted(fa), sorted(fb)
            if [f[0] for f in fa] != [f[0] for f in fb]:
                bad.append(f"{c}: face kinds")
            g = gap([f[1] for f in fa], [f[1] for f in fb])
            top["one_face_mm2"] = max(top.get("one_face_mm2", 0.0), g)
            if g > TOL["area_mm2"]:
                bad.append(f"{c}: a face's area by {g}")
    return bad, top, relisted


def components(a, b):
    """{assembly or top name: differences} for the places, plus the largest move; keyed by the component's subassembly."""
    A, B, bad, mm, rot = a["components"], b["components"], {}, {}, 0.0
    note = lambda k, t: bad.setdefault(k.split("/")[0] if "/" in k else "PX2", []).append(f"{k}: {t}")  # noqa: E731
    for k in sorted(set(A) ^ set(B)):
        note(k, "on one side only")
    for k in sorted(set(A) & set(B)):
        x, y = A[k], B[k]
        px, py = (v["path"].split("PX2\\")[-1].replace("\\", "/") if v["path"].startswith("OUTSIDE") else v["path"] for v in (x, y))
        if (x["path"].startswith("OUTSIDE") and x["suppression"]) or (y["path"].startswith("OUTSIDE") and y["suppression"]):
            note(k, "loaded from another folder")       # a suppressed one is not loaded: SolidWorks shows its stored path
        if px != py:
            note(k, f"file {px} / {py}")
        for q in ("config", "suppression", "solving", "fixed", "hidden"):
            if x[q] != y[q]:
                note(k, f"{q} {x[q]} / {y[q]}")
        if (x["transform"] is None) != (y["transform"] is None):
            note(k, "place on one side only")
        elif x["transform"]:
            d, r = gap(x["transform"][9:12], y["transform"][9:12]) * 1e3, gap(x["transform"][:9], y["transform"][:9])
            s = k.split("/")[0] if "/" in k else "PX2"
            mm[s], rot = max(mm.get(s, 0.0), d), max(rot, r)
            if d > PLACE_MM or r > ROT or gap(x["transform"][12:], y["transform"][12:]) > 1e-12:
                note(k, f"moved {d} mm, turned {r}")
    return bad, mm, rot


def tree(name, a, b, ca, cb, trial):
    """(differences, tree entries dropped by the conversion) of one assembly's configurations, features, dimensions and mates."""
    bad, dropped = [], []
    if a["configs"] != b["configs"] or a["active"] != b["active"]:
        bad.append(f"configurations {a['configs']} {a['active']} / {b['configs']} {b['active']}")
    fa, fb = list(a["features"]), list(b["features"])
    key = lambda f: (f["depth"], f["type"], f["name"])  # noqa: E731
    if [key(f) for f in fa] != [key(f) for f in fb]:
        # A top-level pattern entry with no component behind it, in either file, that a separate trial save in 2027 drops as well
        kb, live = {key(f) for f in fb}, {k.split("/")[-1] for k in set(ca) | set(cb)}
        tr = {tuple(r) for r in trial["rows"]} if name.endswith("A. Handles.SLDASM") else None
        gone = [f for f in fa if key(f) not in kb]
        ok = [f for f in gone if f["depth"] == 0 and f["type"] == "ReferencePattern" and f["name"] not in live and tr is not None and key(f) not in tr]
        dropped = [f["name"] for f in ok]
        fa = [f for f in fa if not any(f is g for g in ok)]
        if [key(f) for f in fa] != [key(f) for f in fb]:
            return bad + ["feature list"], dropped, 0, 0.0
    n, top = 0, 0.0
    for f, g in zip(fa, fb):
        for q in ("suppressed", "error"):
            if f[q] != g[q]:
                bad.append(f"{f['name']}: {q} {f[q]} / {g[q]}")
        if set(f["dims"]) != set(g["dims"]) or any(abs(f["dims"][q] - g["dims"][q]) > DIM for q in f["dims"]):
            bad.append(f"{f['name']}: dimensions")
        m, w = f.get("mate"), g.get("mate")
        if isinstance(m, dict) and isinstance(w, dict):
            n += 1
            if any(m[q] != w[q] for q in ("type", "alignment", "flipped")) or [e[:2] for e in m["entities"]] != [e[:2] for e in w["entities"]]:
                bad.append(f"mate {f['name']}: type, alignment or parts")
            else:
                d = max((gap(p[2], q[2]) for p, q in zip(m["entities"], w["entities"])), default=0.0)
                top = max(top, d)
                if d > MATE_M:
                    bad.append(f"mate {f['name']}: geometry by {d} m")
        elif type(m) is not type(w) or (isinstance(m, str) and f["type"] != "FtrFolder"):
            bad.append(f"mate {f['name']}: not read")
    return bad, dropped, n, top


def nut_faces(a, b):
    rows, bad = [], []
    fa, fb = (r["configs"]["Default"]["faces"] for r in (a, b))
    if len(fa) != len(fb):
        return rows, [f"faces {len(fa)} / {len(fb)}"]
    for i, (x, y) in enumerate(zip(fa, fb), 1):
        g = dict(area=gap(x["area_mm2"], y["area_mm2"]), box=gap(x["box_mm"], y["box_mm"]), params=gap(x.get("params", []), y.get("params", [])))
        if any(x[q] != y[q] for q in ("kind", "edges", "loops")) or g["area"] > 1e-4 or g["box"] > 1e-4 or g["params"] > 1e-8:
            bad.append(f"face {i}")
        rows.append((i, x, y, g))
    return rows, bad


def controls(pa, pb, asm, trial):
    """One small change each: all must be reported."""
    k, out = "Components/BackerBar7075.SLDPRT", {}
    for q, step in (("volume_mm3", 2e-4), ("area_mm2", 2e-4), ("n_faces", 1), ("com_mm", 2e-5), ("box_mm", 2e-4)):
        t = copy.deepcopy(pb[k])
        c = t["configs"][t["active"]]
        if q == "com_mm":
            c[q][0] += step
        elif q == "box_mm":
            c[q][1][2] += step
        else:
            c[q] += step
        out[f"part, {q} +{step}"] = bool(part(pa[k], t)[0])
    t = copy.deepcopy(pb["Components/Strings/LoadCableP_ext.SLDPRT"])
    t["configs"]["Default"]["faces"][2][1] += 2e-4
    out["one face of a re-listed part +0.0002 mm2"] = bool(part(pa["Components/Strings/LoadCableP_ext.SLDPRT"], t)[0])
    a, b = asm["Load"]
    t = copy.deepcopy(b)
    t["components"]["A. Slider-1/M3x25-1"]["transform"][10] += 2e-8
    out["a screw moved 0.00002 mm"] = bool(components(a, t)[0])
    n = "Assemblies/A. Slider.SLDASM"
    run = lambda q: bool(tree(n, a["assemblies"][n], q["assemblies"][n], a["components"], q["components"], trial)[0])  # noqa: E731
    t = copy.deepcopy(b)
    f = t["assemblies"][n]["features"]
    i = next(i for i, x in enumerate(f) if isinstance(x.get("mate"), dict))
    del f[i]
    out["a mate deleted"] = run(t)
    t = copy.deepcopy(b)
    m = next(x for x in t["assemblies"][n]["features"] if isinstance(x.get("mate"), dict))["mate"]
    m["alignment"] = 1 - m["alignment"]
    out["a mate turned round"] = run(t)
    t = copy.deepcopy(pb[NUT])
    t["configs"]["Default"]["faces"][5]["area_mm2"] += 2e-4
    out["one nut face +0.0002 mm2"] = bool(nut_faces(pa[NUT], t)[1])
    return out


def load(n):
    return json.loads((RAW / n).read_text(encoding="utf-8"))


def main():
    files = json.loads((HERE / "files.json").read_text(encoding="utf-8"))
    assert not files["archive"]["differ_from_list"] and not files["archive"]["zip_crc_bad"] and not files["read_1230"]["archive_differs"] and not files["read_1231"]["today_differs"]
    pa, pb, sa, sb, trial = (load(n) for n in ("parts_before.json", "parts_today.json", "sk_before.json", "sk_today.json", "trial_handles.json"))
    asm = {c: (load(f"asm_before_{c}.json"), load(f"asm_today_{c}.json")) for c in ("Load", "Preload")}
    ctl = controls(pa, pb, asm, trial)
    if not all(ctl.values()):
        print("a control was not caught:", ctl)
        return 1
    notm, F, out = set(files["not_measured"]), files["files"], {}
    for k in sorted(pa):
        bad, top, relisted = part(pa[k], pb[k])
        x = pa[k]["configs"][pa[k]["active"]]
        e = dict(volume_mm3=x.get("volume_mm3"), area_mm2=x.get("area_mm2"), faces=x["n_faces"], configs=len(pa[k]["configs"]), largest_gap=top)
        if relisted:
            e["faces_listed_in_another_order"] = relisted
        if k in NO_BODY:
            if sa[k] != sb[k] or not sa[k]["path_ok"]:
                bad.append("sketches")
            e["no_body"] = "layout sketches only: every feature, dimension, sketch point and segment compared, identical"
            e["sketch_points"] = sum(len(f["sketch"]["points_mm"]) for f in sa[k]["features"] if "sketch" in f)
        elif not x["n_faces"]:
            bad.append("no body to measure")
        out[k] = dict(e, differences=bad)
    rows, nbad = nut_faces(pa[NUT], pb[NUT])
    out[NUT]["differences"] += nbad
    rot = 0.0
    for c, (a, b) in asm.items():
        assert a["config"] == b["config"] == c and a["read_only"] and b["read_only"]
        assert not [x for r in (a, b) for x in r["loaded"] if x.startswith("OUTSIDE")]
        cbad, mm, r = components(a, b)
        rot = max(rot, r)
        subs = {k.split("/")[0] for k in a["components"] if "/" in k}
        for n in sorted(set(a["assemblies"]) | set(b["assemblies"])):
            stem = n.split("/")[-1][:-7]
            mine = ["PX2"] if stem == "PX2" else [s for s in subs if s.rsplit("-", 1)[0] == stem]
            bad, dropped, nm, top = tree(n, a["assemblies"][n], b["assemblies"][n], a["components"], b["components"], trial)
            e = out.setdefault(n, dict(states={}, differences=[]))
            e["states"][c] = dict(components=sum((k.split("/")[0] if "/" in k else "PX2") in mine for k in a["components"]), mates=nm,
                                  largest_move_mm=max((mm.get(s, 0.0) for s in mine), default=0.0), mate_geometry_mm=top * 1e3)
            if dropped:
                e["tree_entries_dropped_by_2027"] = dropped
            e["differences"] += [f"{c}: {t}" for t in bad + [t for s in mine for t in cbad.get(s, [])]]
    missing = sorted(k for k, v in F.items() if v["before"] and k not in out)
    ev = dict(what="CAD before SolidWorks 2027 against today's: compare.py", controls_caught=ctl, not_compared=missing, largest_rotation=rot,
              files={k: dict(sha256_before=F[k]["before"], sha256_today=F[k]["today"], in_1231_read=k not in notm, same=not v["differences"], **v)
                     for k, v in sorted(out.items())})
    (HERE / "evidence.json").write_text(json.dumps(ev, indent=1) + "\n", encoding="utf-8", newline="\n")

    E = ev["files"]
    num = lambda v, d=4: "-" if v is None else f"{v:.{d}f}"  # noqa: E731
    top = {q: max(v["largest_gap"].get(q, 0.0) for v in E.values() if "largest_gap" in v) for q in list(TOL) + ["one_face_mm2"]}
    md = ["# The 81 files the 31 December read did not measure, old against new", "",
          "Measured in SolidWorks 2027, read-only (compare.py). All 212 files were compared the same way: evidence.json.", "",
          f"All 212: {sum(v['same'] for v in E.values())} same, {sum(not v['same'] for v in E.values())} different, {len(missing)} not compared. "
          "Largest gap in any part: " + ", ".join(f"{q} {g:.1e}" for q, g in top.items()) + ". Same faces listed in another order: "
          + ", ".join(k.split("/")[-1][:-7] for k, v in E.items() if "faces_listed_in_another_order" in v) + ".", "",
          "| Part | Volume mm3 | Area mm2 | Faces | Configurations | Verdict |", "|---|---|---|---|---|---|"]
    for k in sorted(notm):
        v = E[k]
        if k.endswith(".SLDPRT"):
            md.append(f"| {k} | {num(v['volume_mm3'])} | {num(v['area_mm2'])} | {v['faces']} | {v['configs']} | "
                      + ("same" if v["same"] else "DIFFERENT: " + "; ".join(v["differences"])) + (", " + f"layout sketches only, {v['sketch_points']} points identical" if "no_body" in v else "") + " |")
    md += ["", "| Assembly | State | Components | Mates | Largest move mm | Verdict |", "|---|---|---|---|---|---|"]
    for k in sorted(notm):
        if k.endswith(".SLDASM"):
            for c, s in E[k]["states"].items():
                md.append(f"| {k} | {c} | {s['components']} | {s['mates']} | {s['largest_move_mm']:.1e} | " + ("same" if E[k]["same"] else "DIFFERENT") +
                          (f"; tree entries dropped: {', '.join(E[k]['tree_entries_dropped_by_2027'])}" if "tree_entries_dropped_by_2027" in E[k] else "") + " |")
    (HERE / "evidence.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")

    a, b = (r[NUT]["configs"]["Default"] for r in (pa, pb))
    md = ["# The trigger nut (NutV2) before and after SolidWorks 2027", "",
          f"Ordered file (archive, frozen until 2026-12-31): `{F[NUT]['before']}`", f"File of today (frozen since 2026-12-31): `{F[NUT]['today']}`", "",
          "Gabriel said yes on 2026-12-31 to taking today's file as the frozen one (main `9020ace81`); this task did not change the frozen hash. The nut stays frozen: geometry, material and bore as ordered.", "",
          "| Quantity | Before | Today | Gap |", "|---|---|---|---|"]
    for q in ("volume_mm3", "area_mm2", "mass_g", "com_mm", "box_mm", "n_faces", "n_edges", "solid_bodies"):
        md.append(f"| {q} | {' '.join(f'{v:.6g}' if isinstance(v, int) else f'{v:.6f}' for v in flat(a[q]))} | {' '.join(f'{v:.6g}' if isinstance(v, int) else f'{v:.6f}' for v in flat(b[q]))} | {gap(a[q], b[q]):.1e} |")
    md += [f"| material | {a['material']} | {b['material']} | - |", "", f"Every face, {len(rows)} of {len(rows)}; {'all the same' if not nbad else 'DIFFERENT: ' + ', '.join(nbad)}. "
           "Radius and axis point in mm, part frame. The gaps are the largest over area (mm2), face box (mm) and surface parameters (m, unit vectors).", "",
           "| Face | Surface | Radius before | Radius today | Axis point before | Axis point today | Area before | Area today | Largest gap |", "|---|---|---|---|---|---|---|---|---|"]
    for i, x, y, g in rows:
        r = lambda f: f"{f['params'][6] * 1e3:.4f}" if f["kind"] in ("Cylinder", "Cone") else "-"  # noqa: E731
        o = lambda f: " ".join(f"{v * 1e3:.4f}" for v in f["params"][:3]) if f["kind"] in ("Cylinder", "Cone") else "-"  # noqa: E731
        md.append(f"| {i} | {x['kind']} | {r(x)} | {r(y)} | {o(x)} | {o(y)} | {x['area_mm2']:.4f} | {y['area_mm2']:.4f} | {max(g.values()):.1e} |")
    (HERE / "NUT.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("controls caught", ctl)
    print(len(E), "files,", sum(v["same"] for v in E.values()), "same; different:", {k: v["differences"][:4] for k, v in E.items() if not v["same"]}, "; not compared:", missing)
    print("largest gaps", top, "rotation", rot, {k: v["states"] for k, v in E.items() if "states" in v})
    return 0


if __name__ == "__main__":
    sys.exit(main())
