"""CAD-RESYNC-LAST: the derived geometry files behind his 12-25 CAD, re-made from read-only STEP copies of the saved parts
(sw_export.py -> sw_export.json) with the recipes of the resyncs before; the old files stay.

  steps     docs/fe/inputs/<part>_2026-12-25.step (the two plates in frame B, the old copies' affine), old against new
  halves    docs/cad/CAD-STALE/trig{L,R}_faces_2026-12-25.json      (CAD-RESYNC-NEXT's trigger_files.faces)
  sear      sear_cad_profiles / sear_vs_nut_2026-12-25.json here, CAD-STALE/sear_rest_2026-12-25.json (CAD-RESYNC-1220's sear_files)
  envelope  docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-25.json (changed neighbours from mesh set px2_2026-12-25)

    python docs/cad/CAD-RESYNC-LAST/derived_files.py steps | halves | sear | envelope     -> derived_files.json
Labels: measured (CAD exports).
"""
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in ("", "docs/cad/CAD-RESYNC-1219", "docs/cad/CAD-RESYNC-1220", "docs/cad/CAD-RESYNC-NEXT"):
    sys.path.insert(0, str(ROOT / p))
import trigger_files as T  # noqa: E402

STEPS, OUT, TASK, DAY = ROOT / "scratch/last/steps", HERE / "derived_files.json", "CAD-RESYNC-LAST", "2026-12-25"
SW = json.loads((HERE / "sw_export.json").read_text(encoding="utf-8"))
NOW = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
INP = ROOT / "docs/fe/inputs"


def steps():
    import gmsh

    import fe_steps as F
    olds = {"SliderBody_MidPlate2": ("SliderBody_MidPlate2_frameB_2026-12-20.step", "handle"),
            "SliderBody_OutPlateV2": ("SliderBody_OutPlateV2_frameB_2026-12-20.step", "cock"),
            "Tensioner": ("Tensioner_2026-12-22_nose.step", None), "TriggerLeft": ("TriggerLeft_2026-12-22.step", None),
            "TriggerRight": ("TriggerRight_2026-12-22.step", None)}
    rep = {}
    for part, (old, kind) in olds.items():
        dst = INP / f"{part}{'_frameB' if kind else ''}_{DAY}.step"
        if kind:
            F.read(STEPS / f"{part}.step", F.affine(kind), dst)
        else:
            shutil.copyfile(STEPS / f"{part}.step", dst)
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            occ = gmsh.model.occ
            a, b = occ.importShapes(str(INP / old)), occ.importShapes(str(dst))
            vol = lambda q: sum(occ.getMass(3, t) for d, t in q if d == 3)  # noqa: E731
            va, vb = vol(a), vol(b)
            r = {"new": f"docs/fe/inputs/{dst.name}", "volume_mm3_old_new": [round(va, 3), round(vb, 3)], "sw_volume_mm3": SW[part]["mass_props"]["volume_mm3"]}
            for k, (x, y) in {"removed_mm3": (a, b), "added_mm3": (b, a)}.items():
                c, _ = occ.cut(x, y, removeObject=False, removeTool=False)
                r[k] = round(vol(c), 4)
                r[k.replace("_mm3", "_boxes")] = [[round(v, 2) for v in occ.getBoundingBox(3, t)] for d, t in c if d == 3 and occ.getMass(3, t) > 0.005][:6]
        finally:
            gmsh.finalize()
        if r["removed_mm3"] > 0.5 * va:                            # the OCC cut of two nearly equal solids failed: no difference to report
            r = {k: v for k, v in r.items() if not k.startswith(("removed", "added"))} | {"difference": "OCC boolean failed; volumes only"}
        assert abs(vb - r["sw_volume_mm3"]) < 1e-3 * vb, (part, vb)
        rep[part] = r
        print(part, r, flush=True)
    return rep


def halves():
    rep = {}
    for part, tag in (("TriggerLeft", "trigL"), ("TriggerRight", "trigR")):
        old = json.loads((T.STALE / f"{tag}_faces_2026-12-22.json").read_text(encoding="utf-8"))
        s = T.src(f"Components/{part}.SLDPRT", f"hashed by {TASK}'s read-only STEP export (docs/cad/{TASK}/sw_export.json)")
        assert s["sha256"] == SW[part]["sha256"]
        new = T.faces(T.mesh(INP / f"{part}_{DAY}.step"))
        rep[part] = {"method_check_old_step_vs_old_file": T.compare(old["faces"], T.faces(T.mesh(INP / f"{part}_2026-12-22.step"))),
                     "old_file_vs_new": T.compare(old["faces"], new)}
        d = {"source": {**old["source"], "read_on": NOW, "task": TASK, "how": f"docs/cad/{TASK}/derived_files.py on the STEP of the saved part",
                        "files": [s], "previous": f"docs/cad/CAD-STALE/{tag}_faces_2026-12-22.json"}, "faces": new}
        (T.STALE / f"{tag}_faces_{DAY}.json").write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


def sear():
    import sear_files as S
    S.HERE, S.OLD_REST, S.NEW_REST = HERE, T.STALE / "sear_rest_2026-12-21.json", T.STALE / f"sear_rest_{DAY}.json"
    S.LABEL = S.LABEL.replace("SEAR-EDGE (12-21 02:36, R0.75 layer-step rounds", "SEAR-ROUNDS-CAD (12-24, nose corner R1.5, axle lugs R2.2")
    S.main(str(STEPS / "Sear.step"), str(HERE / "sw_export.json"))
    chk = json.loads((HERE / "sear_rest_check.json").read_text(encoding="utf-8"))
    (HERE / "sear_rest_check.json").unlink()                       # kept in derived_files.json
    for f in (f"sear_cad_profiles_2026-12-21.json", "sear_vs_nut_2026-12-21.json"):
        (HERE / f).rename(HERE / f.replace("2026-12-21", DAY))
    for p in (S.NEW_REST, *(HERE / f"sear_{n}_{DAY}.json" for n in ("cad_profiles", "vs_nut"))):
        t = p.read_text(encoding="utf-8")
        d = json.loads(t)
        q = json.dumps(d["source"]).replace("CAD-RESYNC-1220's", f"{TASK}'s").replace("sw_export_2026-12-21.json", "sw_export.json")
        q = q.replace("docs/cad/CAD-RESYNC-1220/sear_files.py", f"docs/cad/{TASK}/derived_files.py sear")
        q = q.replace('"task": "CAD-RESYNC-1220"', f'"task": "{TASK}"').replace("sear_rest_2026-12-19.json", "sear_rest_2026-12-21.json").replace("the 12-19 file", "the 12-21 file")
        d["source"] = json.loads(q)
        if "check_vs_2026-12-19" in d:
            d["check_vs_2026-12-21"] = d.pop("check_vs_2026-12-19")
        p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    return chk


def envelope():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    d = json.loads((T.STALE / "trigger_zone_envelope_2026-12-22.json").read_text(encoding="utf-8"))
    uni = lambda q: unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in q])  # noqa: E731
    files = [T.src(f["cad"], "") for f in d["source"]["files"]]
    moved = {s["cad"].split("/")[-1][:-7] for s, f in zip(files, d["source"]["files"]) if s["sha256"] != f["sha256"]}
    for s in files:
        s["basis"] = (f"hashed by {TASK}; silhouette compared with (Tensioner: taken from) mesh set px2_{DAY}" if s["cad"].split("/")[-1][:-7] in moved
                      else "unchanged since the 12-22 file (same SHA-256)")

    def sil(mesh_set, node):
        m = CC._mesh(CC._scene(mesh_set), node)
        return CO._project_y(m.vertices, m.faces).intersection(T.CLIP), [round(float(v), 4) for v in m.bounds[:, 1]]

    rep = {"moved": sorted(moved)}
    for n in d["neighbours"]:
        part = n["name"].rsplit("-", 1)[0]
        if part not in moved and part.replace("Mirror", "", 1) not in moved:
            continue
        was = uni(n["silhouette_B_clipped"])
        old, _ = sil("px2_2026-12-22", part + "#1")
        new, yr = sil(f"px2_{DAY}", part + "#1")
        rep[n["name"]] = {"method_check_old_mesh_vs_old_file_mm2": round(was.symmetric_difference(old).area, 3), "area_mm2": [round(was.area, 3), round(new.area, 3)],
                          "mesh_old_to_new_added_mm2": round(new.difference(old).area, 3), "mesh_old_to_new_removed_mm2": round(old.difference(new).area, 3)}
        if new.symmetric_difference(old).area < 1e-3:              # shape unchanged (sketch upkeep): the old exact outline stays
            rep[n["name"]]["kept"] = "the 12-22 outline: old and new mesh silhouettes are the same"
            continue
        g = new.simplify(0.005)
        n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords],
                                      "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]}
                                     for q in getattr(g, "geoms", [g]) if q.area > 1e-3]
        n.update(area_in_clip_mm2=round(new.area, 3), y_range_B=yr)
    d["source"].update(read_on=NOW, task=TASK, files=files, previous="docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-22.json",
                       how=f"docs/cad/{TASK}/derived_files.py: the 12-22 file with the changed parts from the new mesh set")
    (T.STALE / f"trigger_zone_envelope_{DAY}.json").write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = globals()[a]()
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        res[a] = r
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(r, indent=1), flush=True)
