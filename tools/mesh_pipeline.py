"""PX2 mesh pipeline: CAD STEP export -> one mesh per component, frame B, mm.

One command, no manual step:

    python -m tools.mesh_pipeline                 # convert the default STEP, write data/meshes/<id>/
    python -m tools.mesh_pipeline --step <file>   # any other export
    python -m tools.mesh_pipeline --mirror-only   # only refresh the copy the web app serves
    python -m tools.mesh_pipeline --check-mirror  # exit 1 if the served copy differs from data/meshes
    python -m tools.mesh_pipeline --step <file> --id <id> --snapshot <json> --build p2_pick
                                                  # a later export for a twin build (TWIN-13): the index keeps
                                                  # its default and maps the build to this mesh set

Output, in ``data/meshes/<id>/``:
  * ``px2.glb``    one node per component occurrence, named ``<CAD product name>#<occurrence>``,
                   grouped under its sub-assembly node, vertices in frame B millimetres
                   (no transform left on any node).
  * ``parts.json`` manifest: source file and hash, frame check, per-part bbox in B, face count,
                   material class and the provenance of that material assignment.

The app only serves ``px2_twin/web/``, so the result is also mirrored to
``px2_twin/web/3d/meshes/<id>/``. That mirror is committed (a clone must show the 3D view with
no command to run); git stores the identical files once. A test fails if the mirror and
``data/meshes`` differ. The mirror goes away when the API mounts ``data/meshes`` at ``/meshes``
(request to CORE; the viewer already looks there first).

Libraries: ``cascadio`` (OpenCASCADE STEP -> GLB) and ``trimesh``; where cascadio cannot load (MSI, Application
Control, 12-14) ``gmsh`` (tools/step_gmsh.py) makes the same per-occurrence meshes.
Units: SolidWorks STEP is in mm; cascadio writes glTF metres; we scale back to mm here.
Frame: SolidWorks assembly world of PX2.SLDASM in the Load configuration == frame B
(``px2_twin/core/frames.py``). This is checked, not assumed: the cam axle dowel (``6X25``)
centre must land on ``load_pose.axle_B`` of the CAD snapshot within ``FRAME_TOL_MM``.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
MESH_DIR = REPO / "data" / "meshes"
WEB_MIRROR_DIR = REPO / "px2_twin" / "web" / "3d" / "meshes"
SNAPSHOT_DEFAULT = REPO / "data" / "cad_snapshots" / "2026-11-29_baseline.json"
LOCAL_JSON = Path(r"C:\PX2work\local.json")

FRAME_TOL_MM = 0.05
PIPELINE_VERSION = "1.0.0"

# ---------------------------------------------------------------------------------------------
# Material classes. STEP AP203 carries no material, so every assignment below is a name rule:
# provenance "assumed". VIS-02 replaces this with the material assigned in the CAD.
# The sldmat file (PX2 Materials) only defines the custom materials (GFRP, Dyneema, iglidur,
# TPU); aluminium and steel come from the SolidWorks standard library, alloy not exported.
# ---------------------------------------------------------------------------------------------
MATERIAL_RULES: list[tuple[str, str, str | None]] = [
    # (regex on product name, material class, sldmat material name if it exists there)
    (r"String\^|Spring\^|^(Load|Preload)(PrimaryString|Cable[PM])_ext$", "dyneema", "Dyneema (UHMWPE fibre)"),
    (r"Limb$|25mm Limb", "gfrp", "GFRP UD glass-epoxy (bow limb)"),
    (r"LimbCushion", "tpu", "TPU 95A"),
    (r"^HandleSeal$", "tpu", None),  # the folding handle's printed soft strip, 98A (CAD-RESYNC-REAR)
    # trigger small parts (CAD-D5, docs/cad/CAD-D5.md section 3: Alloy Steel; EccentricBush 7075-T6; CAD-SAFE / CAD-E)
    (r"^(StopPin2x24|SafetyStopBolt|SafetyBolt|SafetyDetentWire|DetentWire|TriggerPlunger|TriggerSpring|SearSpring)$", "steel", None),
    (r"^Magnet \d", "steel", None),  # nickel-plated magnets (CAD-RESYNC-BOW)
    (r"^(BoltHoldSpring|DIN6799_EClip_2mm)$", "steel", None),
    (r"^(BoltHoldArm|BoltHoldBracket)$", "aluminium", None),
    (r"^EccentricBush$", "aluminium", None),
    (r"^Sear", "steel", None),  # preset latch.sear_material_name = 4140 steel
    (r"IgliCoating|Oblong Slider", "iglidur", "iglidur G"),
    (r"^Handle(Wood(Left|Middle|Right)|Cheek(Left|Right))$", "wood", None),  # folding handle: Teak in the CAD
    (r"^Handle(Pin(Long|Short)|Spring)$", "steel", None),
    (r"^(Mirror)?M\d|Dowel|^(Mirror)?\d+[xX]\d|Washer|Nut$|Nut_|^M\d Nut", "steel", None),
    (r"Plate|Slider|Spacer|Handle|Riser|Clamp|Holder|Retainer|Cam|Nut|Sear|Trigger|Tilt|"
     r"Lock|Guide|Tensioner|Knob|Support|Swivel", "aluminium", None),
]


def material_for(product: str) -> tuple[str, str | None]:
    for pat, cls, sld in MATERIAL_RULES:
        if re.search(pat, product):
            return cls, sld
    return "unassigned", None


# ---------------------------------------------------------------------------------------------
# STEP assembly structure (names). cascadio keeps the NAUO ids as node names; the product
# names live in PRODUCT entities. We resolve NAUO -> (parent product, child product).
# ---------------------------------------------------------------------------------------------
_ENT = re.compile(r"#(\d+)\s*=\s*([A-Z_0-9]+)\s*\((.*)\)\s*$", re.S)


def _refs(s: str) -> list[int]:
    return [int(x) for x in re.findall(r"#(\d+)", s)]


def parse_step_structure(step_path: Path) -> dict:
    text = step_path.read_bytes().decode("latin-1")
    data = text.split("DATA;", 1)[1]
    products: dict[int, str] = {}
    pdf_to_product: dict[int, int] = {}
    pd_to_pdf: dict[int, int] = {}
    nauo: dict[str, tuple[int, int]] = {}
    for stmt in data.split(";"):
        stmt = stmt.strip()
        if not stmt.startswith("#"):
            continue
        m = _ENT.match(stmt)
        if not m:
            continue
        eid, kind, body = int(m.group(1)), m.group(2), m.group(3)
        if kind == "PRODUCT":
            name = re.match(r"\s*'((?:[^']|'')*)'", body).group(1).replace("''", "'")
            products[eid] = name
        elif kind.startswith("PRODUCT_DEFINITION_FORMATION"):
            pdf_to_product[eid] = _refs(body)[-1]
        elif kind == "PRODUCT_DEFINITION":
            pd_to_pdf[eid] = _refs(body)[0]
        elif kind == "NEXT_ASSEMBLY_USAGE_OCCURRENCE":
            nid = re.match(r"\s*'([^']*)'", body).group(1)
            r = _refs(body)
            nauo[nid] = (r[0], r[1])

    def pd_name(pd: int) -> str:
        return products[pdf_to_product[pd_to_pdf[pd]]]

    occ = {k: {"parent": pd_name(p), "product": pd_name(c)} for k, (p, c) in nauo.items()}
    # the top product: a parent that is nobody's child. SolidWorks names it after the export file
    # (PX2 for PX2.STEP, PX2_2026-12-04 for PX2_2026-12-04.STEP); the mesh calls it PX2 either way.
    children = {o["product"] for o in occ.values()}
    roots = sorted({o["parent"] for o in occ.values()} - children)
    header_time = re.search(r"FILE_NAME\s*\(\s*'[^']*'\s*,\s*'([^']*)'", text)
    return {
        "occurrences": occ,
        "n_products": len(products),
        "roots": roots,
        "header_time": header_time.group(1) if header_time else None,
    }


# ---------------------------------------------------------------------------------------------
def default_step_path() -> Path:
    try:
        if LOCAL_JSON.exists():
            od = json.loads(LOCAL_JSON.read_text(encoding="utf-8")).get("onedrive_px2")
            if od:
                return Path(od) / "STEP" / "PX2.STEP"
    except OSError:
        pass
    return Path.home() / "OneDrive" / "PX2" / "STEP" / "PX2.STEP"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frame_check(parts: list[dict], snapshot_path: Path) -> dict:
    """The cam axle dowel centre (XY) must sit on snapshot load_pose.axle_B (+Y side)."""
    snap = json.loads(snapshot_path.read_text(encoding="utf-8"))
    ref = snap["load_pose"]["axle_B"]
    cands = [p for p in parts if p["product"] == "6X25" and p["bbox_B"][0][1] > 0]
    if not cands:
        return {"status": "NOT_RUN", "reason": "no 6X25 occurrence on +Y", "reference": ref}
    b = np.asarray(cands[0]["bbox_B"])
    centre = ((b[0] + b[1]) / 2.0)[:2]
    d = float(np.hypot(centre[0] - ref[0], centre[1] - ref[1]))
    return {
        "what": "cam axle dowel 6X25 (+Y) bbox centre XY vs snapshot load_pose.axle_B",
        "snapshot": snapshot_path.name,
        "reference_B": ref,
        "measured_B": [round(float(centre[0]), 3), round(float(centre[1]), 3)],
        "distance_mm": round(d, 4),
        "tolerance_mm": FRAME_TOL_MM,
        "status": "PASS" if d <= FRAME_TOL_MM else "FAIL",
        "meaning": "PASS: export is frame B, Load configuration (P would be off by 5.24 mm in x)",
    }


def _gmsh_version() -> str:
    try:
        import gmsh
        return str(getattr(gmsh, "__version__", "?"))
    except Exception:  # noqa: BLE001
        return "?"


def convert(step: Path, mesh_id: str, out_root: Path, tol_linear: float, tol_angular: float,
            snapshot: Path) -> Path:
    import trimesh

    out_dir = out_root / mesh_id
    out_dir.mkdir(parents=True, exist_ok=True)
    structure = parse_step_structure(step)
    occ = structure["occurrences"]
    roots = set(structure.get("roots", []))

    try:
        import cascadio
        library = "cascadio (OpenCASCADE) + trimesh"
    except (ImportError, OSError) as e:  # TWIN-MESH 12-14: Application Control refuses cascadio's core on the MSI
        cascadio = None
        library = (f"gmsh {_gmsh_version()} (OpenCASCADE import, gmsh surface mesher, tools/step_gmsh.py) + trimesh; "
                   f"cascadio not loadable here: {str(e)[:120]}")
        print(f"cascadio not loadable ({e}); using the gmsh fallback (tools/step_gmsh.py)", flush=True)

    items: list[tuple[str, str, "trimesh.Trimesh"]] = []  # (STEP NAUO node, geometry name, mesh in mm frame B)
    if cascadio is not None:
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw.glb"
            rc = cascadio.step_to_glb(str(step), str(raw), tol_linear=tol_linear,
                                      tol_angular=tol_angular, merge_primitives=True)
            if rc != 0 or not raw.exists():
                raise RuntimeError(f"cascadio failed on {step} (rc={rc})")
            # process=False keeps OpenCASCADE's per-B-rep-face vertices, so normals stay sharp at edges
            src = trimesh.load(str(raw), force="scene", process=False)
        g = src.graph
        for node in g.nodes_geometry:
            T, gname = g[node]
            mesh = src.geometry[gname].copy()
            mesh.apply_transform(T)
            mesh.apply_scale(1000.0)  # glTF metres -> mm, frame B
            items.append((node, gname, mesh))
    else:
        from tools.step_gmsh import step_meshes

        for node, r in step_meshes(step, occ, tol_angular=tol_angular, tol_linear=tol_linear).items():
            items.append((node, r["product"], trimesh.Trimesh(r["vertices"], r["faces"], process=False)))

    out = trimesh.Scene()
    root = "PX2"
    out.graph.update(frame_to=root, frame_from=out.graph.base_frame)
    group_nodes: dict[str, str] = {}
    counter: dict[str, int] = defaultdict(int)
    parts: list[dict] = []
    for node, gname, mesh in sorted(items, key=lambda it: int(re.sub(r"\D", "", it[0]) or 0)):
        info = occ.get(node)
        product = info["product"] if info else gname
        parent_product = info["parent"] if info else "PX2"
        if parent_product in roots:
            parent_product = "PX2"  # the assembly world (frame B), whatever the export file is called
        counter[product] += 1
        name = f"{product}#{counter[product]}"
        mesh.units = "mm"
        mesh.visual = trimesh.visual.ColorVisuals(mesh)  # drop source colours; looks are the viewer's
        if parent_product == "PX2":
            pnode = root
        else:
            pnode = group_nodes.get(parent_product)
            if pnode is None:
                pnode = f"asm:{parent_product}"
                out.graph.update(frame_to=pnode, frame_from=root)
                group_nodes[parent_product] = pnode
        out.add_geometry(mesh, node_name=name, geom_name=name, parent_node_name=pnode)
        cls, sld = material_for(product)
        b = mesh.bounds
        parts.append({
            "node": name,
            "product": product,
            "occurrence": counter[product],
            "assembly": parent_product,
            "step_nauo": node,
            "bbox_B": [[round(float(v), 3) for v in b[0]], [round(float(v), 3) for v in b[1]]],
            "faces": int(len(mesh.faces)),
            "material_class": cls,
            "sldmat_material": sld,
            "material_provenance": "assumed",
        })

    glb_path = out_dir / "px2.glb"
    glb_path.write_bytes(out.export(file_type="glb", include_normals=True))

    fc = frame_check(parts, snapshot)
    stat = step.stat()
    manifest = {
        "id": mesh_id,
        "pipeline": f"tools/mesh_pipeline.py {PIPELINE_VERSION}",
        "generated": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": {
            "file": step.name,
            "bytes": stat.st_size,
            "sha256": sha256(step),
            "step_header_time": structure["header_time"],
            "n_products": structure["n_products"],
            "root_product": structure["roots"][0] if len(structure["roots"]) == 1 else structure["roots"],
        },
        "frame": "B",
        "units": "mm",
        "pose": "as exported (Load configuration if frame_check PASS)",
        "tessellation": {"tol_linear_mm": tol_linear, "tol_angular_rad": tol_angular,
                         "library": library},
        "frame_check": fc,
        "materials_note": ("STEP carries no material. Classes come from name rules in "
                           "tools/mesh_pipeline.py MATERIAL_RULES: provenance assumed."),
        "assemblies": sorted(set(p["assembly"] for p in parts)),
        "n_parts": len(parts),
        "n_faces": int(sum(p["faces"] for p in parts)),
        "parts": parts,
    }
    with open(out_dir / "parts.json", "w", encoding="utf-8", newline="\n") as f:  # LF (the 11-15 set is CRLF)
        f.write(json.dumps(manifest, indent=1))
    return out_dir


def mirror(mesh_id: str | None, build: str | None = None) -> list[str]:
    """Copy data/meshes/<id>/ to the web-served folder and write its index.

    Index: ``default`` (the mesh set of the preset view), ``ids`` and, when a twin build has its own export,
    ``builds`` {build name: mesh id} (TWIN-13; the viewer's ``?build=`` mode loads that set). Without ``build``
    the given mesh becomes the default (the behaviour before TWIN-13); with it, the default is kept and the
    build is mapped to the mesh. An existing ``builds`` map is kept either way."""
    ids = sorted(p.name for p in MESH_DIR.iterdir() if (p / "parts.json").exists()) if MESH_DIR.exists() else []
    if mesh_id and mesh_id not in ids:
        raise FileNotFoundError(f"data/meshes/{mesh_id} does not exist")
    WEB_MIRROR_DIR.mkdir(parents=True, exist_ok=True)
    for i in ids:
        dst = WEB_MIRROR_DIR / i
        dst.mkdir(exist_ok=True)
        for f in ("px2.glb", "parts.json"):
            shutil.copy2(MESH_DIR / i / f, dst / f)
    idx_path = WEB_MIRROR_DIR / "index.json"
    old = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}
    builds = {b: m for b, m in (old.get("builds") or {}).items() if m in ids}
    if build:
        builds[build] = mesh_id
        default = old.get("default") if old.get("default") in ids else mesh_id
    else:
        default = mesh_id or (old.get("default") if old.get("default") in ids else (ids[-1] if ids else None))
    idx = {"default": default, "ids": ids}
    if builds:
        idx["builds"] = dict(sorted(builds.items()))
    with open(idx_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(idx, indent=1))
    return ids


def mirror_differences() -> list[str]:
    """Files of data/meshes/<id>/ whose served copy is missing or differs (empty list = in sync)."""
    bad: list[str] = []
    ids = sorted(p.name for p in MESH_DIR.iterdir() if (p / "parts.json").exists()) if MESH_DIR.exists() else []
    for i in ids:
        for f in ("px2.glb", "parts.json"):
            src, dst = MESH_DIR / i / f, WEB_MIRROR_DIR / i / f
            if not dst.exists() or sha256(src) != sha256(dst):
                bad.append(f"{i}/{f}")
    idx = WEB_MIRROR_DIR / "index.json"
    if not idx.exists():
        bad.append("index.json")
    else:
        j = json.loads(idx.read_text(encoding="utf-8"))
        if (j.get("ids") != ids or j.get("default") not in ids
                or any(m not in ids for m in (j.get("builds") or {}).values())):
            bad.append("index.json")
    return bad


def default_id(step: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9]+", "_", step.stem).strip("_").lower()
    date = _dt.date.fromtimestamp(step.stat().st_mtime).isoformat()
    return f"{stem}_{date}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", type=Path, default=None, help="STEP export (default: <onedrive_px2>/STEP/PX2.STEP)")
    ap.add_argument("--id", default=None, help="mesh set id (default: <stem>_<file date>)")
    ap.add_argument("--out", type=Path, default=MESH_DIR)
    ap.add_argument("--tol-linear", type=float, default=0.05, help="chordal deflection, mm")
    ap.add_argument("--tol-angular", type=float, default=0.5, help="angular deflection, rad")
    ap.add_argument("--snapshot", type=Path, default=SNAPSHOT_DEFAULT)
    ap.add_argument("--mirror-only", action="store_true", help="only refresh px2_twin/web/3d/meshes/")
    ap.add_argument("--check-mirror", action="store_true", help="compare the served copy with data/meshes")
    ap.add_argument("--build", default=None,
                    help="twin build this export draws (e.g. p2_pick): the index maps it to this mesh set and "
                         "keeps its default")
    a = ap.parse_args(argv)

    if a.check_mirror:
        bad = mirror_differences()
        print("served mesh copy in sync" if not bad else f"served mesh copy differs: {bad}")
        return 1 if bad else 0

    if a.mirror_only:
        ids = mirror(a.id, a.build)
        print(f"mirrored {ids} -> {WEB_MIRROR_DIR}")
        return 0

    step = a.step or default_step_path()
    if not step.exists():
        print(f"STEP not found: {step}", file=sys.stderr)
        return 2
    mesh_id = a.id or default_id(step)
    out_dir = convert(step, mesh_id, a.out, a.tol_linear, a.tol_angular, a.snapshot)
    man = json.loads((out_dir / "parts.json").read_text(encoding="utf-8"))
    print(f"{man['n_parts']} parts, {man['n_faces']} faces -> {out_dir}")
    print(f"frame check: {man['frame_check']['status']} "
          f"(d = {man['frame_check'].get('distance_mm')} mm)")
    unassigned = [p["node"] for p in man["parts"] if p["material_class"] == "unassigned"]
    if unassigned:
        print(f"material class unassigned: {unassigned}")
    if a.out.resolve() == MESH_DIR.resolve():
        mirror(mesh_id, a.build)
    return 0 if man["frame_check"]["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
