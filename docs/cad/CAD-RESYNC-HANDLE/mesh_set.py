"""CAD-RESYNC-HANDLE: the folding handle in mesh set px2_2026-12-27, in place of the swivel handle. Every other node keeps its vertices, triangles and matrix.

    python docs/cad/CAD-RESYNC-HANDLE/mesh_set.py exports   once: STEPs, places and screws' triangles copied into EXP (their sources are scratch folders)
    python docs/cad/CAD-RESYNC-HANDLE/mesh_set.py           the set, its web copy, mesh_set.json

Shapes: STEP of each part, exported 12-28 from the files whose hashes are in HANDLE-EASY-CAD's change log (checked here against OneDrive). Places: PX2.SLDASM, Load, read
by SolidWorks 12-28 21:01 (task BOW-EDITS-CAD). Screws, dowels, spacers and springs: SolidWorks' own triangles of that same read, already in frame B. Label: measured (CAD).
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402
from tools import mesh_pipeline as mp  # noqa: E402

SET, EXP = "px2_2026-12-27", ROOT / "data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE"
OLD = {"HandleMiddle#1", "HandleLeft#1", "HandleRight#1", "TopHandle#1", "HandleSwivel#1", *(f"M4x30#{i}" for i in range(1, 6)), *(f"M6x16#{i}" for i in range(1, 4))}
STEP = {**{f"Handle{n}-1": f"Handle{n}" for n in "Middle Left Right CheekLeft CheekRight BowPiece Key LinkShort Lever BoneLeft BoneRight WoodLeft WoodMiddle WoodRight".split()},
        "HandleLinkLong-1": "HandleLinkLong_Left", "HandleLinkLong-2": "HandleLinkLong_Right", **{f"HandlePin{n}-{i}": f"HandlePin{n}" for n in ("Long", "Short") for i in (1, 2)}}
TESS = ["HandleSpacer-1", "HandleSpacer-2", "HandleSpacer-3", "HandleSpring-1", "HandleSpring-2", "4x16 Dowel-1", "6x20 Dowel M4 Tapped-1", "M4x6 FlangeButton-1", "M4x30-1", "M4x30-3",
        "M5x20 LowHead-1", "M5x20 LowHead-2", "M5x20 LowHead-3", "M6x20-1", "M6x20-2", "M6x20-3", "M2.5x3 SetScrew-1", "M2.5x3 SetScrew-2", "M2.5x3 SetScrew-3", "M2.5x3 SetScrew-4",
        "M2.5x4 SetScrew-1", "M2.5x4 SetScrew-2", "M3x3 SetScrew-2", "M3x3 SetScrew-5", "M3x4 SetScrew-1"]
CONF = {"HandleLinkLong-1": "HandleLinkLong@Left", "HandleLinkLong-2": "HandleLinkLong@Right", "HandleSpring-1": "HandleSpring@Front", "HandleSpring-2": "HandleSpring@Rear"}
TOL, ANG = 0.05, 0.5                                                 # as the rest of the set


def exports():
    READ = Path("C:/PX2work/sw_jobs/BOW-EDITS-CAD")
    EXP.mkdir(parents=True)
    for s in sorted(set(STEP.values())):
        shutil.copyfile(Path("C:/PX2work/scratch/handle_step_1228") / f"{s}.step", EXP / f"{s}.step")
    pos = json.loads((READ / "real_px2.json").read_text())["Load"]["pos"]
    ends = json.loads(Path("C:/PX2work/wt2/w3/scratch/easy_cad/places_new.json").read_text())
    names = [*STEP, *TESS]
    (EXP / "places.json").write_text(json.dumps({
        "label": "measured (CAD, read by SolidWorks 2025)", "transform": "SolidWorks array: 9 rotation terms by columns, then the origin in m",
        "load_B": {"what": "PX2.SLDASM, Load: part to frame B; read 12-28 21:01, sw_jobs/BOW-EDITS-CAD/real_px2.json", "places": {n: pos[f"A. Handles-1/{n}"][:12] for n in names}},
        "handles_in_load_B": pos["A. Handles-1"][:12],
        **{k: {"what": f"A. Handles.SLDASM, {k}: part to assembly; read 12-28 by HANDLE-EASY-CAD (places_new.json)", "places": {n: ends[k][n][:12] for n in names}} for k in ("Down", "Folded")}}, indent=1) + "\n", encoding="utf-8", newline="\n")
    z = np.load(READ / "real_tess.npz")
    np.savez_compressed(EXP / "small_parts_B.npz", **{n: z[f"A. Handles-1~{n}"].astype(np.float32) for n in TESS})


def mat(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


def meshes():
    import cascadio
    P = json.loads((EXP / "places.json").read_text(encoding="utf-8"))["load_B"]["places"]
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for c, s in STEP.items():
            raw = Path(td) / f"{s}.glb"
            if not raw.exists():
                assert cascadio.step_to_glb(str(EXP / f"{s}.step"), str(raw), tol_linear=TOL, tol_angular=ANG, merge_primitives=True) == 0
            src = trimesh.load(str(raw), force="scene", process=False)
            m = trimesh.util.concatenate([src.geometry[src.graph[n][1]].copy().apply_transform(src.graph[n][0]) for n in src.graph.nodes_geometry])
            out[c] = m.apply_scale(1000.0).apply_transform(mat(P[c]))
    z = np.load(EXP / "small_parts_B.npz")
    for c in TESS:
        t = z[c].astype(float)
        m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3), process=False)
        m.merge_vertices(digits_vertex=4)
        m.update_faces(m.nondegenerate_faces())
        out[c] = trimesh.graph.smooth_shade(m, angle=0.6)              # round faces smooth, edges sharp, as the CAD's own normals do
    return out


def main():
    d = ROOT / "data/meshes" / SET
    man = json.loads((d / "parts.json").read_text(encoding="utf-8"))
    before = {"sha256": mp.sha256(d / "px2.glb"), "bytes": (d / "px2.glb").stat().st_size, "n_parts": man["n_parts"], "n_faces": man["n_faces"]}
    assert OLD <= {p["node"] for p in man["parts"]}, "already done"
    old, out = trimesh.load(d / "px2.glb", force="scene", process=False), trimesh.Scene()
    new, count, rows = meshes(), {}, []
    REC = json.loads((ROOT / "data/cad_sync/records/2026-12-28_resynchandle.json").read_text(encoding="utf-8"))["parts"]     # the CAD's materials (sync.py record, before this)
    for c in sorted(new, key=lambda c: (c.rsplit("-", 1)[0], int(c.rsplit("-", 1)[1]))):
        prod = c.rsplit("-", 1)[0]
        count[prod] = count.get(prod, 0) + 1
        cls, sld = mp.material_for(prod)
        b = new[c].bounds
        q = REC[CONF.get(c, prod)]
        rows.append({"node": f"{prod}#{count[prod]}", "product": prod, "occurrence": count[prod], "assembly": "A. Handles", "step_nauo": None, "cad_component": c,
                     "bbox_B": [[round(float(v), 3) for v in q] for q in b], "faces": int(len(new[c].faces)), "material_class": cls, "sldmat_material": q["material"] or sld, "material_provenance": "assumed" if "note" in q or not q["material"] else "measured"})
    byname = {r["node"]: new[r["cad_component"]] for r in rows}
    parts = [p for p in man["parts"] if p["node"] not in OLD]
    kept = {p["node"] for p in parts}
    assert not kept & set(byname)
    parts += rows
    out.graph.update(frame_to="PX2", frame_from=out.graph.base_frame)
    groups = set()
    for p in parts:
        n = p["node"]
        if n in kept:
            T, g = old.graph[n]
            assert np.array_equal(T, np.eye(4)), n
            m = old.geometry[g].copy(include_cache=True)          # with the file's own normals
        else:
            m = byname[n]
        m.visual = trimesh.visual.ColorVisuals(m)
        par = "PX2" if p["assembly"] == "PX2" else f"asm:{p['assembly']}"
        if par != "PX2" and par not in groups:
            out.graph.update(frame_to=par, frame_from="PX2")
            groups.add(par)
        out.add_geometry(m, node_name=n, geom_name=n, parent_node_name=par)
    data = out.export(file_type="glb", include_normals=True)
    chk = trimesh.load(trimesh.util.wrap_as_stream(data), file_type="glb", force="scene", process=False)
    worst = 0.0
    for n in kept:
        a, b = (s.geometry[s.graph[n][1]] for s in (old, chk))
        assert np.array_equal(a.vertices, b.vertices) and np.array_equal(a.faces, b.faces) and np.array_equal(old.graph[n][0], chk.graph[n][0]), n
        worst = max(worst, float(np.abs(a.vertex_normals - b.vertex_normals).max()))
    assert worst < 1e-6, worst                                       # normals: float32 rounding only
    man.pop("carried_over", None)
    man.update(parts=parts, n_parts=len(parts), n_faces=sum(p["faces"] for p in parts), assemblies=sorted({p["assembly"] for p in parts}))
    man["handle"] = {"task": "CAD-RESYNC-HANDLE", "exports": EXP.relative_to(ROOT).as_posix(), "nodes": sorted(byname), "replaces": sorted(OLD),
                     "why": "the folding handle's final parts (HANDLE-EASY-CAD, 12-28) in place of the swivel handle; every other node as it was"}
    (d / "px2.glb").write_bytes(data)
    (d / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    mp.mirror(SET, cs.TWIN_BUILD)
    assert not mp.mirror_differences()
    rep = {"label": "measured (CAD exports)", "before": before, "after": {"sha256": mp.sha256(d / "px2.glb"), "bytes": len(data), "n_parts": man["n_parts"], "n_faces": man["n_faces"]},
           "nodes_unchanged": len(kept), "volume_mm3": {r["node"]: round(abs(float(byname[r["node"]].volume)), 1) for r in rows}}
    (HERE / "mesh_set.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rep, indent=1))
    print({r["node"]: r["material_class"] for r in rows})


if __name__ == "__main__":
    exports() if "exports" in sys.argv else main()
