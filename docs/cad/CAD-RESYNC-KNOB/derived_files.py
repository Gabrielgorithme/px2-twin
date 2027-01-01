"""CAD-RESYNC-KNOB: the two derived files behind the Tensioner saved 2027-01-01, with docs/cad/CAD-RESYNC-BOW/derived_files.py's recipes. The old files stay.

  steps     docs/fe/inputs/Tensioner_2027-01-01.step, old against new
  envelope  docs/cad/CAD-STALE/trigger_zone_envelope_2027-01-01.json (from mesh set px2_2027-01-01)

    python docs/cad/CAD-RESYNC-KNOB/derived_files.py steps envelope     -> derived_files.json
Labels: measured (CAD exports)."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("last_derived_files", ROOT / "docs/cad/CAD-RESYNC-LAST/derived_files.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

T, TASK, OLD, DAY = L.T, "CAD-RESYNC-KNOB", "2026-12-30", "2027-01-01"
ENV, OUT = "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json", HERE / "derived_files.json"
SW = json.loads((HERE / "sw_export.json").read_text(encoding="utf-8"))


def steps():
    import gmsh
    dst = L.INP / f"Tensioner_{DAY}.step"
    shutil.copyfile(HERE / "steps/Tensioner.step", dst)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        v = [sum(gmsh.model.occ.getMass(3, t) for d, t in gmsh.model.occ.importShapes(str(p)) if d == 3) for p in (L.INP / f"Tensioner_{OLD}.step", dst)]
    finally:
        gmsh.finalize()
    sw = SW["Tensioner"]["mass_props"]["volume_mm3"]
    assert abs(v[1] - sw) < 1e-3 * sw, (v, sw)
    return {"Tensioner": {"new": f"docs/fe/inputs/{dst.name}", "old": f"Tensioner_{OLD}.step", "volume_mm3_old_new": [round(x, 3) for x in v], "sw_volume_mm3": sw}}


def envelope():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    d = json.loads((ROOT / ENV.format(OLD)).read_text(encoding="utf-8"))
    uni = lambda q: unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in q])  # noqa: E731

    def sil(ms, node):
        m = CC._mesh(CC._scene(ms), node)
        return CO._project_y(m.vertices, m.faces).intersection(T.CLIP), [round(float(v), 4) for v in m.bounds[:, 1]]

    rep, left = {}, [str(n) for n in CC._scene("px2_2027-01-01").graph.nodes_geometry]
    for n in d["neighbours"]:
        part = n["name"].rsplit("-", 1)[0]
        if part + "#1" not in left:
            rep[n["name"]] = "not a node of the new set: kept as it was"
            continue
        was = uni(n["silhouette_B_clipped"])
        old, _ = sil("px2_2026-12-30", part + "#1")
        new, yr = sil(f"px2_{DAY}", part + "#1")
        rep[n["name"]] = {"method_check_old_mesh_vs_old_file_mm2": round(was.symmetric_difference(old).area, 3), "area_mm2": [round(was.area, 3), round(new.area, 3)],
                          "added_mm2": round(new.difference(old).area, 3), "removed_mm2": round(old.difference(new).area, 3)}
        g = new.simplify(0.005)
        n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords],
                                      "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]} for q in getattr(g, "geoms", [g]) if q.area > 1e-3]
        n.update(area_in_clip_mm2=round(new.area, 3), y_range_B=yr)
    for f in d["source"]["files"]:
        f.update({k: v for k, v in T.src(f["cad"], "").items() if k != "basis"}, basis=f"hashed by {TASK}; silhouette from mesh set px2_{DAY}")
    d["source"].update(read_on=L.NOW, task=TASK, previous=ENV.format(OLD), how=f"docs/cad/{TASK}/derived_files.py: the 12-30 file with every part from the new mesh set")
    (ROOT / ENV.format(DAY)).write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = globals()[a]()
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        res[a] = r
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(r, indent=1), flush=True)
