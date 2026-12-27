"""CAD-RESYNC-MOUNT: the derived geometry behind the 12-27 CAD: docs/fe/inputs/Tensioner_2026-12-27.step (byte copy of the read-only STEP) and
docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-27.json (CAD-RESYNC-LAST's method; HandleLeft stays the old handle, CAD-RESYNC-HANDLE's), then the rows of
data/cad_sync/derived.json: the handle's files keep the hash the twin really holds, so cad_stale goes on naming them until CAD-RESYNC-HANDLE.

    python docs/cad/CAD-RESYNC-MOUNT/derived_files.py files | rows      -> derived_files.json      (rows: once)
Labels: measured (CAD exports)."""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in ("", "docs/cad/CAD-RESYNC-1219", "docs/cad/CAD-RESYNC-1220", "docs/cad/CAD-RESYNC-NEXT"):
    sys.path.insert(0, str(ROOT / p))
TASK, OLD, DAY = "CAD-RESYNC-MOUNT", "2026-12-25", "2026-12-27"
NOW = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
F = json.loads((ROOT / "data/cad_sync/pending/2026-12-27_resyncmount.json").read_text(encoding="utf-8"))["cad_files"]["files"]
ENV = "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json"
HANDLE = ("Assemblies/A. Handles.SLDASM", "Components/Handle")


def files():
    import trigger_files as T
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    d = json.loads((ROOT / ENV.format(OLD)).read_text(encoding="utf-8"))
    uni = lambda q: unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in q])  # noqa: E731

    def sil(ms, node):
        m = CC._mesh(CC._scene(ms), node)
        return CO._project_y(m.vertices, m.faces).intersection(T.CLIP), [round(float(v), 4) for v in m.bounds[:, 1]]

    rep = {}
    for n in d["neighbours"]:
        part = n["name"].rsplit("-", 1)[0]
        if part.startswith("Handle"):
            rep[n["name"]] = "old handle kept (CAD-RESYNC-HANDLE)"
            continue
        was = uni(n["silhouette_B_clipped"])
        old, _ = sil(f"px2_{OLD}", part + "#1")
        new, yr = sil(f"px2_{DAY}", part + "#1")
        rep[n["name"]] = {"method_check_old_mesh_vs_old_file_mm2": round(was.symmetric_difference(old).area, 3), "area_mm2": [round(was.area, 3), round(new.area, 3)],
                          "added_mm2": round(new.difference(old).area, 3), "removed_mm2": round(old.difference(new).area, 3)}
        if new.symmetric_difference(old).area < 1e-3:
            continue
        g = new.simplify(0.005)
        n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords],
                                      "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]} for q in getattr(g, "geoms", [g]) if q.area > 1e-3]
        n.update(area_in_clip_mm2=round(new.area, 3), y_range_B=yr)
    for f in d["source"]["files"]:
        if not f["cad"].startswith(HANDLE):
            f.update(sha256=F[f["cad"]]["sha256"], basis=f"hashed by {TASK}'s read; silhouette from mesh set px2_{DAY}")
    d["source"].update(read_on=NOW, task=TASK, previous=ENV.format(OLD), how=f"docs/cad/{TASK}/derived_files.py: the 12-25 file with the changed parts from the new mesh set")
    (ROOT / ENV.format(DAY)).write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    (HERE / "derived_files.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rep, indent=1))


def rows():
    p = ROOT / "data/cad_sync/derived.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    by = {r["derived"]: r for r in d["rows"]}
    basis = f"hashed by the {TASK} cad_sync read (record 2026-12-27_resyncmount)"
    keep = "not taken: the twin still draws the handle of 12-25; CAD-RESYNC-HANDLE brings the new one"

    def add(new, old, why, what, extra="", readers=None):
        assert new not in by and (ROOT / new).exists(), new
        o = by[old]
        cads = {s["cad"]: s for s in o["sources"]}
        src = [{**s, "basis": keep} if c.startswith(HANDLE) else
               {"cad": c, "sha256": F[c]["sha256"], "mtime": dt.datetime.fromtimestamp(F[c]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis + extra} for c, s in cads.items() if c in F]
        if "meshes" in new:
            src += [{"cad": c, "sha256": f["sha256"], "mtime": dt.datetime.fromtimestamp(f["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}
                    for c, f in sorted(F.items()) if c not in cads and c in NEW]
        d["rows"].append({"derived": new, "what": what, "task": TASK, "read_on": NOW, "readers": readers or o["readers"], "sources": src})
        o["superseded_by"] = f"{new} ({TASK}, {DAY}: {why})"
        print(new, "<-", old, len(src), "sources; gone from the CAD:", [c for c in cads if c not in F])

    rec = json.loads((ROOT / "data/cad_sync/pending/2026-12-27_resyncmount.json").read_text(encoding="utf-8"))
    shown = {x["product"] for x in json.loads((ROOT / f"data/meshes/px2_{DAY}/parts.json").read_text(encoding="utf-8"))["parts"]}
    NEW = {q["file"] for n, q in rec["parts"].items() if n.split("@")[0] in shown}
    add(f"data/meshes/px2_{DAY}", f"data/meshes/px2_{OLD}", "p2_sized moved onto the 12-27 set, FE fields re-mapped; kept, nothing reads it as a build",
        f"the twin's 3D mesh set and FE part map (p2_sized, front page) from the 12-27 read, with the folding handle left out: its place holds the handle of 12-25 (docs/cad/{TASK}/mesh_set.py)")
    add(f"docs/fe/inputs/Tensioner_{DAY}.step", f"docs/fe/inputs/Tensioner_{OLD}.step", "the new cable mount (DRYFIRE-PARTS-CAD, MOUNT-TAKEUP); kept: input of committed FE results",
        "Tensioner of the new cable mount, plain knob hole; 29050.1 mm3; same solid as docs/cad/MOUNT-TAKEUP/Tensioner_hole.step, the solved one", f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)", ["new FE studies"])
    add(ENV.format(DAY), ENV.format(OLD), "the new Tensioner and the plates of PLATE-CAD", by[ENV.format(OLD)]["what"], f"; silhouette from mesh set px2_{DAY}")
    p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
