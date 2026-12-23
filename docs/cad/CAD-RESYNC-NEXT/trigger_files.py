"""CAD-RESYNC-NEXT: the derived files behind TRIG-STOP-TRIM's trigger halves, TENSIONER-SLOT-NOSE's Tensioner and the
handles' nose break, re-made without SolidWorks from exports of the saved parts:

  halves    docs/fe/inputs/Trigger{Left,Right}_2026-12-22.step  copies of TRIG-STOP-TRIM's STEP of the saved parts
            docs/cad/CAD-STALE/trig{L,R}_faces_2026-12-22.json  their z-normal planar faces (CAD-STALE's faces_file format)
  envelope  docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-22.json  the 12-21 file with the Tensioner and HandleLeft
            silhouettes taken from the new mesh set; the plates' files are unchanged since that read (SHA-256 checked)

Each recipe is first run on the old geometry and compared with the old file (method check). The old files stay.

    python docs/cad/CAD-RESYNC-NEXT/trigger_files.py halves | envelope   -> trigger_files.json
Labels: measured (CAD exports; triangulation chord 0.0002 mm for the halves, the mesh set's for the envelope).
"""
import datetime as dt
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
PX2 = Path("C:/Users/gabri/OneDrive/PX2")
STALE = ROOT / "docs/cad/CAD-STALE"
TRIM = ROOT / "docs/cad/TRIG-STOP-TRIM"
OUT = HERE / "trigger_files.json"
CLIP = box(-245, -60, -165, 40)
NOW = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def src(cad, basis):
    p = PX2 / cad
    return {"cad": cad, "sha256": sha(p), "mtime": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            "basis": basis}


def mesh(step):
    import cascadio
    import trimesh
    out = ROOT / "scratch" / "rn" / (Path(step).stem + ".glb")
    out.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(step), str(out), 2e-4, 0.02)
    m = trimesh.load(out, force="mesh")
    m.apply_scale(1000.0)
    return m


def faces(m):
    """z -> loops of the planar faces normal to z, part model frame, CAD-D3 / CAD-STALE format."""
    V, F = np.asarray(m.vertices), np.asarray(m.faces)
    T = V[F]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(n, axis=1)
    flat = (a > 1e-10) & (np.abs(np.abs(n[:, 2]) - a) < 1e-6 * a)
    out = {}
    for z in sorted(set(np.round(T[flat][:, 0, 2], 3))):
        t = T[flat & (np.abs(T[:, 0, 2] - z) < 2e-3)]
        U = unary_union([Polygon(x[:, :2]).buffer(1e-6) for x in t]).buffer(-1e-6)
        key = str(round(float(np.median(t[:, :, 2])), 4))
        for g in getattr(U, "geoms", [U]):
            if g.area < 1e-3:
                continue
            out.setdefault(key, []).append({"outer": True, "poly_area_mm2": round(g.area, 3),
                                            "edges": [[[round(x, 4), round(y, 4)] for x, y in g.exterior.coords]]})
            for h in g.interiors:
                out[key].append({"outer": False, "edges": [[[round(x, 4), round(y, 4)] for x, y in h.coords]]})
    return out


def shape(fs):
    lv = {}
    for z, loops in fs.items():
        o = unary_union([Polygon(l["edges"][0]).buffer(0) for l in loops if l["outer"]])
        i = [Polygon(l["edges"][0]).buffer(0) for l in loops if not l["outer"]]
        g = o.difference(unary_union(i)) if i else o
        k = round(float(z), 3)
        lv[k] = lv[k].union(g) if k in lv else g
    return lv


def compare(a, b):
    A, B = shape(a), shape(b)
    return {"levels_only_in_one": sorted(set(A) ^ set(B)),
            "area_mm2": {str(z): [round(A[z].area, 3), round(B[z].area, 3)] for z in sorted(set(A) & set(B))},
            "worst_symmetric_difference_mm2": round(max(A[z].symmetric_difference(B[z]).area for z in set(A) & set(B)), 3)}


def halves():
    rep = {}
    for part, tag in (("TriggerLeft", "trigL"), ("TriggerRight", "trigR")):
        old = json.loads((STALE / f"{tag}_faces_2026-12-19.json").read_text(encoding="utf-8"))
        s = src(f"Components/{part}.SLDPRT", "hashed by CAD-RESYNC-NEXT; equals TRIG-STOP-TRIM's saved part (change log), "
                f"whose STEP docs/cad/TRIG-STOP-TRIM/{part}_saved.step the faces are cut from")
        assert s["sha256"].startswith({"TriggerLeft": "938ab52d002c717d", "TriggerRight": "c3b385812257cd41"}[part])
        step = ROOT / f"docs/fe/inputs/{part}_2026-12-22.step"
        shutil.copyfile(TRIM / f"{part}_saved.step", step)
        new = faces(mesh(step))
        rep[part] = {"method_check_old_step_vs_old_file": compare(old["faces"], faces(mesh(TRIM / f"{part}_before.step"))),
                     "old_file_vs_new": compare(old["faces"], new), "step_volume_mm3": round(float(mesh(step).volume), 3)}
        d = {"source": {**old["source"], "read_on": NOW, "task": "CAD-RESYNC-NEXT",
                        "how": "docs/cad/CAD-RESYNC-NEXT/trigger_files.py on the STEP of the saved part", "files": [s],
                        "previous": f"docs/cad/CAD-STALE/{tag}_faces_2026-12-19.json"}, "faces": new}
        (STALE / f"{tag}_faces_2026-12-22.json").write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


def envelope(new_set="px2_2026-12-22", old_set="px2_2026-12-21"):
    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    d = json.loads((STALE / "trigger_zone_envelope_2026-12-21.json").read_text(encoding="utf-8"))
    uni = lambda q: unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in q])

    def sil(mesh_set, node):
        m = CC._mesh(CC._scene(mesh_set), node)
        return CO._project_y(m.vertices, m.faces).intersection(CLIP), [round(float(v), 4) for v in m.bounds[:, 1]]

    rep, files = {}, []
    for n in d["neighbours"]:
        part = n["name"].rsplit("-", 1)[0]
        if part not in ("Tensioner", "HandleLeft"):
            continue
        was = uni(n["silhouette_B_clipped"])
        old, _ = sil(old_set, part + "#1")
        new, yr = sil(new_set, part + "#1")
        rep[part] = {"method_check_old_mesh_vs_old_file_mm2": round(was.symmetric_difference(old).area, 3),
                     "area_mm2": [round(was.area, 3), round(new.area, 3)], "added_mm2": round(new.difference(was).area, 3),
                     "removed_mm2": round(was.difference(new).area, 3)}
        gs = [g for g in getattr(new.simplify(0.005), "geoms", [new.simplify(0.005)]) if g.area > 1e-3]
        n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in g.exterior.coords],
                                      "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in g.interiors]} for g in gs]
        n.update(area_in_clip_mm2=round(new.area, 3), y_range_B=yr)
    for f in d["source"]["files"]:
        s = src(f["cad"], "")
        moved = s["sha256"] != f["sha256"]
        assert moved == f["cad"].endswith(("/Tensioner.SLDPRT", "/HandleLeft.SLDPRT")), f["cad"]
        s["basis"] = (f"hashed by CAD-RESYNC-NEXT; silhouette from mesh set {new_set}" if moved
                      else "unchanged since the 12-21 file (same SHA-256)")
        files.append(s)
    d["source"].update(read_on=NOW, task="CAD-RESYNC-NEXT", files=files, previous="docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json",
                       how="docs/cad/CAD-RESYNC-NEXT/trigger_files.py: the 12-21 file with Tensioner and HandleLeft from the new mesh set")
    (STALE / "trigger_zone_envelope_2026-12-22.json").write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res[sys.argv[1]] = globals()[sys.argv[1]]()
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res[sys.argv[1]], indent=1))
