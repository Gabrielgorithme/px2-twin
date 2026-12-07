"""tools/fe: the case description (plain dicts, JSON-able), its helpers, materials, settings and the cache key.

Units mm, N, MPa. A case is a dict; the helpers below only build the small dicts that go in it.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
from pathlib import Path

VERSION = "1.0"  # part of the cache key: bump when a change in tools/fe changes results
REPO = Path(__file__).resolve().parents[2]


class FEError(Exception):
    """One plain line saying what to fix."""


# E (MPa), nu, Sy (MPa). The Sy values are the project's allowables for static yield (docs/as_size_fe/common.py).
MATERIALS = {
    "6061-T6": dict(E=68900.0, nu=0.33, Sy=276.0),
    "7075-T6": dict(E=71700.0, nu=0.33, Sy=503.0),
    "steel": dict(E=210000.0, nu=0.30, Sy=None),
}


def settings() -> dict:
    env = os.environ
    px = Path("C:/PX2work")
    return dict(
        ccx_local=env.get("PX2_CCX", str(px / "tools_ext/prepomax/PrePoMax v3.0.0/Solver/ccx_dynamic.exe")),
        ccx_winder=env.get("PX2_CCX_WINDER", r"C:\PX2work\tools_ext\ccx_solver\ccx_dynamic.exe"),
        ssh_config=env.get("PX2_FE_SSH_CONFIG", str(px / "run2_state/winder/ssh_config")),
        ssh_host=env.get("PX2_FE_SSH_HOST", "winder"),
        winder_jobs=r"C:\PX2work\fe_jobs",
        cache=Path(env.get("PX2_FE_CACHE", str(px / "fe_cache" if px.exists() else REPO / "scratch" / "fe_cache"))),
        threads_local=int(env.get("PX2_FE_THREADS", "4")),
        threads_winder=int(env.get("PX2_FE_THREADS_WINDER", "6")),
    )


# ---- selectors: which boundary faces (or nodes) of the mesh. Keys in one dict are ANDed; a list of dicts is ORed.
def plane(axis: str, value: float, **kw) -> dict:
    """Faces lying in the plane axis = value, e.g. plane("x", 0)."""
    return {"plane": [axis, float(value)], **kw}


def box(lo, hi, **kw) -> dict:
    """Faces with every node inside the box lo..hi."""
    return {"box": [list(map(float, lo)), list(map(float, hi))], **kw}


def cyl(point, axis, r: float, **kw) -> dict:
    """Faces on the cylinder of radius r about the line through point along axis (a bore or a pin surface)."""
    return {"cyl": [list(map(float, point)), list(map(float, axis)), float(r)], **kw}


def ball(centre, r: float, **kw) -> dict:
    """Faces (or nodes) within r of centre."""
    return {"ball": [*map(float, centre), float(r)], **kw}


# extra selector keys, passed as keywords: body=<volume index>, normal=[nx, ny, nz] (outward normal within 60 deg),
# tol=<mm> (default 1e-3), centroid=True (a face is in when its centre is: for a patch smaller than the elements).


def fix(on, dofs: str = "xyz", value: float = 0.0, cyl=None) -> dict:
    """Hold the faces: dofs "xyz" (clamp), or one or two letters (a symmetry plane, a sliding support). A non-zero
    value is a prescribed displacement (mm). cyl=[point, axis]: dofs in cylindrical axes about that line, "x" radial,
    "y" tangential, "z" axial (fix(bore, "x", cyl=...) = a rigid frictionless pin, two-way)."""
    d = {"on": on, "dofs": dofs, "value": float(value)}
    if cyl is not None:
        d["cyl"] = [list(map(float, cyl[0])), list(map(float, cyl[1]))]
    return d


def force(on, F) -> dict:
    """Total force F (N, vector) spread uniformly over the faces."""
    return {"on": on, "force": list(map(float, F))}


def pressure(on, p: float) -> dict:
    """Pressure p (MPa) on the faces, positive pushing into the material (negative pulls)."""
    return {"on": on, "pressure": float(p)}


def bearing(on, F) -> dict:
    """Total force F (N, vector) pressed onto the faces as a pin or a cord does: pressure only where the surface
    faces the load, proportional to the cosine of the angle (the usual bore-bearing assumption)."""
    return {"on": on, "bearing": list(map(float, F))}


def rot_inertia(origin, axis, torque_Nmm: float, body: int | None = None) -> dict:
    """D'Alembert angular-acceleration body force yielding zero net force and exact torque_Nmm about axis."""
    d: dict = {"origin": list(map(float, origin)), "axis": list(map(float, axis)), "torque_Nmm": float(torque_Nmm)}
    if body is not None:
        d["body"] = int(body)
    return {"rot_inertia": d}


def contact(slave, master, mu: float = 0.0, k: float | None = None) -> dict:
    """Surface-to-surface contact. slave: the finer or softer or convex side. mu: friction. k: contact stiffness
    MPa/mm (default 20 x the softer E; raise it if the penetration printed is not small)."""
    return {"slave": slave, "master": master, "mu": float(mu), "k": k}


def tie(a, b, dofs: str = "xyz") -> dict:
    """Tie two face sets (on different bodies) by their mean displacement: mean u over a = mean u over b, per dof.
    A screw through a spacer between two plates, a pin joint: it passes force, not moment, between the sets."""
    return {"a": a, "b": b, "dofs": dofs}


DEFAULTS = dict(
    name="case", material="7075-T6", fix=[], loads=[], contacts=[], h=None, h_peak=None, refine=[], fields=[],
    curvature=12, peak_in=None, clamp_skip=None, allowable=None, converge=True, tol_pct=5.0, nlgeom=False,
    algo3d=1, first_inc=0.25,
)


def normalise(case: dict) -> dict:
    unknown = set(case) - set(DEFAULTS) - {"geometry", "ties", "second_order_linear", "high_order_optimize", "mesh_threads"}   # optional keys left out of DEFAULTS so older cache keys stay valid
    if unknown:
        raise FEError(f"unknown case key(s) {sorted(unknown)}; allowed: geometry, {', '.join(sorted(DEFAULTS))}")
    if "geometry" not in case:
        raise FEError("the case has no 'geometry' (a STEP path, {'part': twin node}, {'box': ...}, {'extrude': ...} or {'py': 'module:function'})")
    c = {**DEFAULTS, **case}
    if isinstance(c["geometry"], (str, Path)):
        c["geometry"] = {"step": str(c["geometry"])}
    if not re.fullmatch(r"[A-Za-z0-9_\-]{1,60}", str(c["name"])):
        raise FEError(f"case name {c['name']!r}: use letters, digits, _ and - only (it names files here and on Winder)")
    if not c["fix"]:
        raise FEError("the case has no 'fix': hold the part somewhere (fe.fix(selector, 'xyz'))")
    return json.loads(json.dumps(c))  # tuples -> lists, checks it is JSON-able


def materials_of(c: dict, n_bodies: int) -> list[dict]:
    m = c["material"]
    ms = m if isinstance(m, list) else [m] * n_bodies
    if len(ms) != n_bodies:
        raise FEError(f"'material' lists {len(ms)} materials but the geometry has {n_bodies} solid bodies")
    out = []
    for x in ms:
        if isinstance(x, str):
            if x not in MATERIALS:
                raise FEError(f"unknown material '{x}'; known: {', '.join(MATERIALS)} (or give a dict E, nu, Sy)")
            x = {"name": x, **MATERIALS[x]}
        out.append({"name": x.get("name", "custom"), "E": float(x["E"]), "nu": float(x["nu"]), "Sy": x.get("Sy"),
                    "plastic": x.get("plastic")})
    return out


def _file_hash(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def py_callable(spec: str):
    mod, _, fn = spec.partition(":")
    try:
        return getattr(importlib.import_module(mod), fn)
    except Exception as e:  # noqa: BLE001
        raise FEError(f"bad geometry: cannot import '{spec}' ({type(e).__name__}: {e})") from None


def geometry_fingerprint(g: dict) -> str:
    """What the geometry depends on besides the dict itself: the content of the files behind it."""
    if "step" in g:
        p = Path(g["step"])
        if not p.exists():
            raise FEError(f"bad geometry: STEP file not found: {p}")
        return _file_hash(p)
    if "py" in g:
        f = py_callable(g["py"])
        return _file_hash(Path(importlib.import_module(f.__module__).__file__))
    if "part" in g:
        from .twin import _sha, mesh_set_info
        minus = list(g.get("minus", [])) + [p for a in g.get("also", []) for p in a.get("minus", [])]
        return "|".join([mesh_set_info(g.get("mesh_set"))["glb_sha256"]] + [_sha(Path(p)) for p in minus])
    return ""


def cache_key(c: dict, where: str = "winder") -> str:
    """Hash of everything a result depends on, plus the machine when it is not Winder (the default), so a local
    run is a real local run and not Winder's cached result."""
    parts = [VERSION, c, geometry_fingerprint(c["geometry"])] + ([where] if where != "winder" else [])
    blob = json.dumps(parts, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]
