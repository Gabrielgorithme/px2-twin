"""CAD-RESYNC-BOW: the derived geometry files behind his CAD of 12-29, from the read-only STEP copies in steps/ (sw_export.json), with CAD-RESYNC-LAST's
recipes (docs/cad/CAD-RESYNC-LAST/derived_files.py), and the cam's mass record. The old files stay.

    python docs/cad/CAD-RESYNC-BOW/derived_files.py steps | halves | sear | envelope | cam     -> derived_files.json
Labels: measured (CAD exports); masses CAD volume x database density (assumed).
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("last_derived_files", ROOT / "docs/cad/CAD-RESYNC-LAST/derived_files.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
T, TASK, OLD, DAY = L.T, "CAD-RESYNC-BOW", "2026-12-25", "2026-12-29"
L.HERE, L.STEPS, L.OUT, L.TASK, L.DAY = HERE, HERE / "steps", HERE / "derived_files.json", TASK, DAY
SW = L.SW = json.loads((HERE / "sw_export.json").read_text(encoding="utf-8"))
INP, ENV = L.INP, "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json"


def steps():
    import shutil

    import fe_steps as F
    import gmsh
    olds = {"SliderBody_OutPlateV2": (f"SliderBody_OutPlateV2_frameB_{OLD}.step", "cock"), "Tensioner": ("Tensioner_2026-12-27.step", None),
            "TriggerLeft": (f"TriggerLeft_{OLD}.step", None), "TriggerRight": (f"TriggerRight_{OLD}.step", None)}
    rep = {}
    for part, (old, kind) in olds.items():
        dst = INP / f"{part}{'_frameB' if kind else ''}_{DAY}.step"
        if kind:
            F.read(HERE / f"steps/{part}.step", F.affine(kind), dst)
        else:
            shutil.copyfile(HERE / f"steps/{part}.step", dst)
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            occ = gmsh.model.occ
            v = [sum(occ.getMass(3, t) for d, t in occ.importShapes(str(p)) if d == 3) for p in (INP / old, dst)]
        finally:
            gmsh.finalize()
        sw = SW[part]["mass_props"]["volume_mm3"]
        assert abs(v[1] - sw) < 1e-3 * sw, (part, v, sw)
        rep[part] = {"new": f"docs/fe/inputs/{dst.name}", "old": old, "volume_mm3_old_new": [round(x, 3) for x in v], "sw_volume_mm3": sw}
    return rep


def halves():
    rep = {}
    for part, tag in (("TriggerLeft", "trigL"), ("TriggerRight", "trigR")):
        old = json.loads((T.STALE / f"{tag}_faces_{OLD}.json").read_text(encoding="utf-8"))
        s = T.src(f"Components/{part}.SLDPRT", f"hashed by {TASK}'s read-only STEP export (docs/cad/{TASK}/sw_export.json)")
        assert s["sha256"] == SW[part]["sha256"]
        new = T.faces(T.mesh(INP / f"{part}_{DAY}.step"))
        rep[part] = {"method_check_old_step_vs_old_file": T.compare(old["faces"], T.faces(T.mesh(INP / f"{part}_{OLD}.step"))), "old_file_vs_new": T.compare(old["faces"], new)}
        d = {"source": {**old["source"], "read_on": L.NOW, "task": TASK, "how": f"docs/cad/{TASK}/derived_files.py on the STEP of the saved part", "files": [s],
                        "previous": f"docs/cad/CAD-STALE/{tag}_faces_{OLD}.json"}, "faces": new}
        (T.STALE / f"{tag}_faces_{DAY}.json").write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


def sear():
    r = L.sear()
    for f in (T.STALE / f"sear_rest_{DAY}.json", *(HERE / f"sear_{n}_{DAY}.json" for n in ("cad_profiles", "vs_nut"))):
        t = f.read_text(encoding="utf-8").replace("SEAR-ROUNDS-CAD (12-24, nose corner R1.5, axle lugs R2.2", "the 12-29 read (saved 12-28; SEAR-ROUNDS-CAD's rounds")
        f.write_text(t, encoding="utf-8", newline="\n")
    return r


def envelope():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    d = json.loads((ROOT / ENV.format("2026-12-27")).read_text(encoding="utf-8"))
    uni = lambda q: unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in q])  # noqa: E731

    def sil(ms, node):
        m = CC._mesh(CC._scene(ms), node)
        return CO._project_y(m.vertices, m.faces).intersection(T.CLIP), [round(float(v), 4) for v in m.bounds[:, 1]]

    rep, left = {}, [str(n) for n in CC._scene("px2_2026-12-29").graph.nodes_geometry]
    for n in d["neighbours"]:
        part = n["name"].rsplit("-", 1)[0]
        if part + "#1" not in left:
            rep[n["name"]] = "not a node of the new set: kept as it was"
            continue
        was = uni(n["silhouette_B_clipped"])
        old, _ = sil("px2_2026-12-27", part + "#1")
        new, yr = sil(f"px2_{DAY}", part + "#1")
        rep[n["name"]] = {"method_check_old_mesh_vs_old_file_mm2": round(was.symmetric_difference(old).area, 3), "area_mm2": [round(was.area, 3), round(new.area, 3)],
                          "added_mm2": round(new.difference(old).area, 3), "removed_mm2": round(old.difference(new).area, 3)}
        g = new.simplify(0.005)
        n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords],
                                      "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]} for q in getattr(g, "geoms", [g]) if q.area > 1e-3]
        n.update(area_in_clip_mm2=round(new.area, 3), y_range_B=yr)
    for f in d["source"]["files"]:
        f.update({k: v for k, v in T.src(f["cad"], "").items() if k != "basis"}, basis=f"hashed by {TASK}; silhouette from mesh set px2_{DAY}")
    d["source"].update(read_on=L.NOW, task=TASK, previous=ENV.format("2026-12-27"), how=f"docs/cad/{TASK}/derived_files.py: the 12-27 file with every part from the new mesh set")
    (ROOT / ENV.format(DAY)).write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


def cam():
    import gmsh
    import numpy as np
    old = json.loads((ROOT / "data/cad_exports/2026-12-25_CAD-RESYNC-LAST_cam/cam_mass_properties.json").read_text(encoding="utf-8"))
    rep = {}

    def inertia(step, rho=2.81e-3):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            (t,) = [t for d, t in gmsh.model.occ.importShapes(str(step)) if d == 3]
            v, c = gmsh.model.occ.getMass(3, t), np.array(gmsh.model.occ.getCenterOfMass(3, t))
            i = np.array(gmsh.model.occ.getMatrixOfInertia(3, t)).reshape(3, 3)[2, 2]
            return v, c, i * rho, (i + v * (c[0] ** 2 + c[1] ** 2)) * rho
        finally:
            gmsh.finalize()

    chk = inertia(ROOT / "docs/cad/CAM-FLOW-CAD/LeftCam_saved.step")[3]
    rep["method_check_12-24_cam_g_mm2"] = {"this": round(chk, 2), "SolidWorks": 6968.306}
    for k, part in (("A. Cam-1/LeftCam-1", "LeftCam"), ("MirrorA. Cam-3/MirrorLeftCam-1", "MirrorLeftCam")):
        c, m = old["components"][k], SW[part]["mass_props"]
        v, com, izz, iax = inertia(HERE / f"steps/{part}.step")
        assert abs(v - m["volume_mm3"]) < 1e-3 * v and abs(com - m["com_mm"]).max() < 0.01, (part, v, com, m)
        was = {"mass_g": c["mass_g"], "I_axle_gmm2": c["part_frame"]["I_axle_gmm2"], "com_mm": c["part_frame"]["com_mm"]}
        c.pop("was_TWIN-MESH")
        c.update(mass_g=m["mass_g"], volume_mm3=m["volume_mm3"], sha256=SW[part]["sha256"], **{"was_CAD-RESYNC-LAST": was})
        c["part_frame"].update(com_mm=m["com_mm"], I_axle_gmm2=round(iax, 3), Izz_com_gmm2=round(izz, 3),
                               I_axle_source=f"OpenCASCADE on the STEP of the saved part (docs/cad/{TASK}/derived_files.py cam; the same on the 12-24 cam: {chk:.2f}, SolidWorks 6968.31)")
        rep[part] = {"old": was, "new": {"mass_g": m["mass_g"], "I_axle_gmm2": round(iax, 3), "com_mm": m["com_mm"]}}
    old["source"].update(task=TASK, date=DAY, cad="LeftCam.SLDPRT / MirrorLeftCam.SLDPRT as saved 12-28. Mass, volume, CoM: SolidWorks, read-only 12-29 (sw_export.json); inertia: OpenCASCADE on its STEP",
                         replaces="data/cad_exports/2026-12-25_CAD-RESYNC-LAST_cam/cam_mass_properties.json in p2_sized")
    out = ROOT / f"data/cad_exports/{DAY}_{TASK}_cam/cam_mass_properties.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = globals()[a]()
        res = json.loads(L.OUT.read_text(encoding="utf-8")) if L.OUT.exists() else {}
        res[a] = r
        L.OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(r, indent=1), flush=True)
