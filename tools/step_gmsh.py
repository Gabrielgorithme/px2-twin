"""STEP -> per-occurrence triangle meshes with gmsh (OpenCASCADE import + gmsh surface mesher).

TWIN-MESH (2026-12-14): the fallback of tools/mesh_pipeline.py when `cascadio` cannot be loaded. On the MSI, Windows
Application Control started refusing cascadio's compiled core on 12-14 ("DLL load failed while importing _core: An
Application Control policy has blocked this file"); gmsh's DLL still loads. The output is the same as what
mesh_pipeline reads from cascadio's GLB: one triangle mesh per leaf STEP occurrence (the NAUO id the GLB node was
named after), in frame B, millimetres, with per-B-rep-face vertices (sharp normals at edges).

How a volume finds its occurrence: gmsh's `Geometry.OCCImportLabels` names each solid with its label path
(`Shapes/<root>/NAUO1/A. Arm/NAUO228/PlateArm`): the last NAUO in the path is the occurrence. Unlabelled solids
(the extra bodies of a multi-body part, or every body of one) are placed by assign_owners; a solid named only `Shapes/<product>` (the root-level sketch-swept strings) takes the one occurrence of that
product in the STEP structure (an error if the product is used more than once).

Mesh size: curvature-driven (`MinimumCirclePoints` points per full circle: the angular tolerance's, at least 32), capped by
`size_max_mm` on flat faces, sizes not extended inward from the boundary (keeps flat faces coarse), one thread
(gmsh's multithreaded 2D mesher crashed on this STEP). It does not reproduce OpenCASCADE's BRepMesh triangle for triangle: the frame check,
the part map and the viewer self-test are what validate a set made this way.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

_NAUO = re.compile(r"^NAUO\d+$")


def _num(nauo: str) -> int:
    return int(nauo[4:])


def _named(name: str, by_product: dict[str, list[str]]) -> tuple[str, str] | None:
    """(nauo, product) from a gmsh label path, or None for an unlabelled solid."""
    parts = [p for p in name.split("/") if p]
    nauos = [i for i, p in enumerate(parts) if _NAUO.match(p)]
    if nauos:
        i = nauos[-1]
        return parts[i], parts[i + 1] if i + 1 < len(parts) else parts[i]
    if len(parts) == 2 and parts[0] == "Shapes":
        occ = by_product.get(parts[1], [])
        if len(occ) == 1:
            return occ[0], parts[1]
        raise RuntimeError(f"gmsh solid {name!r}: product used {len(occ)} times in the STEP, cannot place it")
    return None


def assign_owners(names: list[str], occurrences: dict[str, dict]) -> list[tuple[str, str]]:
    """The occurrence of every solid, in gmsh's order. An unlabelled run of solids belongs to the one leaf occurrence
    that no labelled solid names and whose NAUO number lies between the labelled solids around the run (a multi-body
    part whose solids all came unlabelled, e.g. the Sear); with no such occurrence it continues the solid before it
    (the extra bodies of a multi-body part). More than one candidate is an error, never a guess."""
    by_product: dict[str, list[str]] = {}
    for k, o in occurrences.items():
        by_product.setdefault(o["product"], []).append(k)
    parents = {o["parent"] for o in occurrences.values()}
    leaves = {k for k, o in occurrences.items() if o["product"] not in parents}
    lab = [_named(n, by_product) for n in names]
    named = {x[0] for x in lab if x is not None}
    out: list[tuple[str, str] | None] = list(lab)
    i = 0
    while i < len(lab):
        if lab[i] is not None:
            i += 1
            continue
        j = i
        while j < len(lab) and lab[j] is None:
            j += 1
        lo = _num(lab[i - 1][0]) if i > 0 and _NAUO.match(lab[i - 1][0]) else -1
        hi = _num(lab[j][0]) if j < len(lab) and _NAUO.match(lab[j][0]) else 10 ** 9
        cand = sorted(k for k in leaves - named if lo < _num(k) < hi)
        if len(cand) == 1:
            own = (cand[0], occurrences[cand[0]]["product"])
        elif not cand and i > 0:
            own = lab[i - 1]
        else:
            raise RuntimeError(f"gmsh solids {i}-{j - 1} unlabelled: {len(cand)} candidate occurrences {cand[:6]}")
        for k in range(i, j):
            out[k] = own
        i = j
    return out  # type: ignore[return-value]


# the cams' R3.5 hole at 32 points per circle: 2*pi*3.5/32 = 0.687 mm (twin_partmap's hole fit needs |dr| < 0.1 mm;
# 13 points put the holes 0.1-0.15 mm under radius, 32 everywhere fitted them but made a 60 MB GLB)
FINE_MM = {"LeftCam": 0.65, "MirrorLeftCam": 0.65}


def _max_curvature(gmsh, dim: int, tag: int, n: int = 7) -> float:
    """Largest curvature (1/mm) of a curve or surface over an n (x n) grid of its parameter range; 0 for a plane/line."""
    if dim == 2 and gmsh.model.getType(2, tag) == "Plane":
        return 0.0
    if dim == 1 and gmsh.model.getType(1, tag) == "Line":
        return 0.0
    try:
        lo, hi = gmsh.model.getParametrizationBounds(dim, tag)
        if dim == 1:
            u = np.linspace(lo[0], hi[0], n)
            par = u
        else:
            u, v = np.meshgrid(np.linspace(lo[0], hi[0], n), np.linspace(lo[1], hi[1], n))
            par = np.c_[u.ravel(), v.ravel()].ravel()
        k = np.abs(np.asarray(gmsh.model.getCurvature(dim, tag, list(par)), dtype=float))
        k = k[np.isfinite(k)]
        return float(k.max()) if len(k) else 0.0
    except Exception:
        return 0.0


def orient_flips(v: np.ndarray, f: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Which triangles to reverse so every closed body of a part is wound consistently with outward normals.

    gmsh's triangles follow each surface's own parametrisation, and the sign getBoundary gives did not make them
    consistent: 199 of 231 parts of the first 12-14 set had the wrong volume (the limb -9041 mm3 for +41393). `f` indexes
    the per-face vertices `v`; `g` is the same triangles in gmsh's global node tags (shared along B-rep edges), so the
    merged mesh is connected across faces: trimesh's fix_winding makes neighbours agree, fix_inversion turns each body
    outward."""
    import trimesh

    tags, inv = np.unique(g.ravel(), return_inverse=True)
    vm = np.zeros((len(tags), 3))
    vm[inv] = v[f.ravel()]
    m = trimesh.Trimesh(vertices=vm, faces=inv.reshape(-1, 3), process=False)
    before = m.faces.copy()
    trimesh.repair.fix_winding(m)
    trimesh.repair.fix_inversion(m, multibody=True)
    after = m.faces
    same = np.zeros(len(before), dtype=bool)
    for k in range(3):  # a cyclic rotation is the same winding
        same |= (np.roll(before, k, axis=1) == after).all(axis=1)
    return ~same


def step_meshes(step: Path, occurrences: dict[str, dict], tol_angular: float = 0.5,
                size_max_mm: float = 20.0, size_min_mm: float = 0.2, threads: int = 1,
                circle_points: int = 32, fine_mm: dict[str, float] | None = None,
                tol_linear: float | None = 0.05, curved_algorithm: int = 1,
                curved_tol_factor: float = 0.5) -> dict[str, dict]:
    """{nauo: {"product": str, "vertices": (n,3) mm frame B, "faces": (m,3) int}} for every leaf occurrence.

    `fine_mm` {product: size mm}: a size cap on the curved faces (and every edge) of that product's solids only, so
    its holes come out round in the part map's sections without refining the whole assembly. Default FINE_MM.
    `tol_linear` (mm): chordal deflection, cascadio's tol_linear (mesh_pipeline default 0.05). gmsh has no such option:
    every curved curve and surface gets a size cap sqrt(8 r tol) from its largest sampled curvature (1/r). Without it,
    13 points per circle sag 2.9 % of r (0.49 mm on R17), and tools/fe/twin.py's display-mesh self-check (corner nodes
    within 0.1 mm of the twin surface) failed on SliderBody_MidPlateV2 at 0.50 mm (TWIN-MESH session 2)."""
    if fine_mm is None:
        fine_mm = FINE_MM
    import gmsh

    gmsh.initialize(["gmsh", "-nopopup"])
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", threads)
        gmsh.option.setNumber("Geometry.OCCImportLabels", 1)
        gmsh.model.occ.importShapes(str(step), highestDimOnly=True)
        gmsh.model.occ.synchronize()
        # at least `circle_points` per full circle: at 13 (tol_angular 0.5) the chords of the mesh sections put the cam's
        # R3.5 / R5 holes 0.1-0.15 mm under radius and twin_partmap's hole fit (|dr| < 0.1) fails; 32 points sag 0.48 % (0.024 mm on R5)
        # TWIN-MESH session 1: 32 for both options fitted the cams (residual 0.0001 / 0.0008 mm) but made 2.29 M
        # triangles (60 MB GLB, 12-12 cascadio set 280 k / 8.4 MB). Now 32 on circle edges only, surface curvature at
        # the angular tolerance's 13 points: 688 k triangles, 20 MB, but the cam fit failed (cylinder interiors at 13).
        # Session 2: plus the FINE_MM cap on the cams' curved faces only.
        n_curv = max(6, int(math.ceil(2 * math.pi / tol_angular)))
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", n_curv)
        gmsh.option.setNumber("Mesh.MinimumCirclePoints", max(circle_points, n_curv))
        gmsh.option.setNumber("Mesh.MeshSizeMax", size_max_mm)
        gmsh.option.setNumber("Mesh.MeshSizeMin", size_min_mm)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.option.setNumber("Mesh.Algorithm", 6)
        vols = [vt for _, vt in gmsh.model.getEntities(3)]
        owners = assign_owners([gmsh.model.getEntityName(3, vt) for vt in vols], occurrences)
        # per-product size cap (TWIN-MESH session 2): only the cams need 32 points per circle on their hole cylinders
        cap: dict[tuple[int, int], float] = {}
        for vt, (_, product) in zip(vols, owners):
            h = fine_mm.get(product)
            if h is None:
                continue
            for _, st in gmsh.model.getBoundary([(3, vt)], oriented=False, recursive=False):
                st = abs(st)
                if gmsh.model.getType(2, st) != "Plane":
                    cap[(2, st)] = min(h, cap.get((2, st), h))
                for _, ct in gmsh.model.getBoundary([(2, st)], oriented=False, recursive=False):
                    cap[(1, abs(ct))] = min(h, cap.get((1, abs(ct)), h))
        if tol_linear:
            for dim in (1, 2):
                for _, tg in gmsh.model.getEntities(dim):
                    k = _max_curvature(gmsh, dim, tg)
                    if k > 1e-6:
                        # TWIN-MESH session 3: curved faces at half the tolerance and meshed with MeshAdapt. The
                        # frontal-Delaunay (6) ignored the cap across thin curved strips: a 2 mm tall R13 wall of
                        # SliderBody_MidPlateV2 got 6.9 mm edges (31 deg), sag 0.47 mm, and the FE display
                        # self-check (0.1 mm) refused it at 0.27 mm. MidPlate alone: Delaunay (5) 0.154 mm,
                        # MeshAdapt (1) 0.093 mm at the full tolerance, +4 % triangles.
                        h = math.sqrt(8.0 * tol_linear * (curved_tol_factor if dim == 2 else 1.0) / k)
                        cap[(dim, tg)] = min(h, cap.get((dim, tg), h))
                        if dim == 2 and curved_algorithm:
                            gmsh.model.mesh.setAlgorithm(2, tg, curved_algorithm)
        if cap:
            gmsh.model.mesh.setSizeCallback(lambda dim, tag, x, y, z, lc: min(lc, cap.get((dim, tag), lc)))
        gmsh.model.mesh.generate(2)

        out: dict[str, dict] = {}
        for vt, (nauo, product) in zip(vols, owners):
            rec = out.setdefault(nauo, {"product": product, "v": [], "f": [], "n": 0})
            for _, st in gmsh.model.getBoundary([(3, vt)], oriented=True, recursive=False):
                etypes, _, enodes = gmsh.model.mesh.getElements(2, abs(st))
                tri = None
                for et, en in zip(etypes, enodes):
                    if et == 2:  # 3-node triangle
                        tri = np.asarray(en, dtype=np.int64).reshape(-1, 3)
                if tri is None or not len(tri):
                    continue
                ntags, coords, _ = gmsh.model.mesh.getNodes(2, abs(st), includeBoundary=True)
                idx = {int(t): i for i, t in enumerate(ntags)}
                xyz = np.asarray(coords, dtype=float).reshape(-1, 3)
                local = np.vectorize(idx.__getitem__)(tri)
                if st < 0:
                    local = local[:, ::-1]
                    tri = tri[:, ::-1]
                rec["v"].append(xyz)
                rec["f"].append(local + rec["n"])
                rec.setdefault("g", []).append(tri)
                rec["n"] += len(xyz)
        res = {}
        for nauo, r in out.items():
            if not r["f"]:
                continue
            v, f = np.vstack(r["v"]), np.vstack(r["f"])
            flip = orient_flips(v, f, np.vstack(r["g"]))  # consistent outward winding per closed body
            f[flip] = f[flip][:, ::-1]
            res[nauo] = {"product": r["product"], "vertices": v, "faces": f}
        return res
    finally:
        gmsh.finalize()
