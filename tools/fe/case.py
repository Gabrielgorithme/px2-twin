"""tools/fe: the case description (plain dicts, JSON-able), its helpers, materials, settings and the cache key.

Units mm, N, MPa. A case is a dict; the helpers below only build the small dicts that go in it.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import platform
import re
from functools import lru_cache
from pathlib import Path

from px2_twin.core.allowables import SY_7075_MPA

VERSION = "1.0"  # part of the cache key: bump when a change in tools/fe changes results
REPO = Path(__file__).resolve().parents[2]


class FEError(Exception):
    """One plain line saying what to fix."""


# E (MPa), nu, Sy (MPa). The Sy values are the project's allowables for static yield. A material named by its string is
# not expanded in the cache key, so its Sy can change without a re-solve; a cached result keeps the u of its day.
MATERIALS = {
    "6061-T6": dict(E=68900.0, nu=0.33, Sy=276.0),
    "7075-T6": dict(E=71700.0, nu=0.33, Sy=SY_7075_MPA),
    "steel": dict(E=210000.0, nu=0.30, Sy=None),
}


# ---- which PC solves ------------------------------------------------------------------------------------------------
# One settings file, not in git: {"host": <ssh alias>, "ssh_config": <path>, "threads": <int>, "ram_gb": <number>}.
# Each value: its environment variable, else the file, else Winder's. No file = Winder. docs/fe/CALCULIX.md.
LOCAL_FILE = "C:/PX2work/local.json"                         # this PC's own settings, not in git
SOLVE_HOST_FILE = "C:/PX2work/run2_state/solve_host.json"    # PX2_SOLVE_HOST_FILE overrides (tests)
_SOLVE_HOST = {   # field: (environment variable, value without a file)
    "host": ("PX2_FE_SSH_HOST", "winder"),
    "ssh_config": ("PX2_FE_SSH_CONFIG", str(Path("C:/PX2work") / "run2_state/winder/ssh_config")),
    "threads": ("PX2_FE_THREADS_WINDER", 6),
    "ram_gb": ("PX2_WINDER_RAM_GB", 16.0),
}


@lru_cache(maxsize=None)
def _solve_host_file(path: str) -> dict | None:
    """The settings file, checked; None when there is none. Read once per process: a file changed under a running
    runner must not send the end of a solve to another PC than its start. It counts from the next start."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")     # PowerShell 5 writes a BOM
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as e:
        raise FEError(f"solve PC settings {path}: cannot be read ({type(e).__name__}); fix it, or move it away to use Winder") from None

    def bad(why: str) -> FEError:
        return FEError(f"solve PC settings {path}: {why}; fix it, or move it away to use Winder")
    try:
        d = json.loads(text)
    except ValueError as e:
        raise bad(f"not valid JSON ({e})") from None
    if not isinstance(d, dict):
        raise bad("must be one {...} object")
    missing = [k for k in _SOLVE_HOST if k not in d]
    if missing:
        raise bad(f"no {', '.join(missing)}")
    if not isinstance(d["host"], str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.\-]*", d["host"]):
        raise bad("host must be the alias in the ssh config (letters, digits, _ . -)")
    if not isinstance(d["ssh_config"], str) or not Path(d["ssh_config"]).is_file():
        raise bad("ssh_config is not an existing file")
    if type(d["threads"]) is not int or d["threads"] < 1:
        raise bad("threads must be a whole number, 1 or more")
    if type(d["ram_gb"]) not in (int, float) or not 4 <= d["ram_gb"] <= 1024:
        raise bad("ram_gb must be a number of GB, 4 or more")
    return {k: d[k] for k in _SOLVE_HOST}


def solve_host() -> dict:
    """The PC that where="winder" means: host, ssh_config, threads, ram_gb, and "source": where each came from
    ("environment", "file" or "default"). Raises FEError when the settings file is there but unusable."""
    f = _solve_host_file(os.environ.get("PX2_SOLVE_HOST_FILE", SOLVE_HOST_FILE))
    out: dict = {"source": {}}
    for k, (var, default) in _SOLVE_HOST.items():
        if var in os.environ:
            out[k], out["source"][k] = os.environ[var], "environment"
        elif f is not None:
            out[k], out["source"][k] = f[k], "file"
        else:
            out[k], out["source"][k] = default, "default"
    out["threads"], out["ram_gb"] = int(out["threads"]), float(out["ram_gb"])
    return out


def solve_host_line() -> str:
    """One line for the runner's log: the solve PC and where each value came from (no address, no key)."""
    h = solve_host()
    src = h["source"]
    path = os.environ.get("PX2_SOLVE_HOST_FILE", SOLVE_HOST_FILE)
    return (f"solve PC {h['host']} ({src['host']}), {h['threads']} threads ({src['threads']}), "
            f"{h['ram_gb']:g} GB RAM ({src['ram_gb']}), ssh config from {src['ssh_config']}; "
            f"settings file {path}{'' if _solve_host_file(path) else ' not there'}")


def this_pc() -> str:
    """This computer's name, as the solve PC gives its own ($env:COMPUTERNAME)."""
    return os.environ.get("COMPUTERNAME") or platform.node()


def solve_pc_label(host: str) -> str:
    """How messages name the solve PC: "Winder", or the alias of the PC that took over."""
    return "Winder" if host == "winder" else host


def this_pc_threads() -> int:
    """Threads of a solve on this PC: PX2_FE_THREADS, else "solve_threads" in C:/PX2work/local.json, else 4."""
    if v := os.environ.get("PX2_FE_THREADS"):
        return int(v)
    try:
        n = json.loads(Path(LOCAL_FILE).read_text(encoding="utf-8-sig")).get("solve_threads")
    except (OSError, ValueError, AttributeError):
        n = None
    return n if type(n) is int and n >= 1 else 4


def settings() -> dict:
    env = os.environ
    px = Path("C:/PX2work")
    sh = solve_host()
    return dict(
        ccx_local=env.get("PX2_CCX", str(px / "tools_ext/prepomax/PrePoMax v3.0.0/Solver/ccx_dynamic.exe")),
        ccx_winder=env.get("PX2_CCX_WINDER", r"C:\PX2work\tools_ext\ccx_solver\ccx_dynamic.exe"),
        ssh_config=sh["ssh_config"],
        ssh_host=sh["host"],
        winder_jobs=r"C:\PX2work\fe_jobs",
        cache=Path(env.get("PX2_FE_CACHE", str(px / "fe_cache" if px.exists() else REPO / "scratch" / "fe_cache"))),
        threads_local=this_pc_threads(),
        threads_winder=sh["threads"],
        # the runner's own Python on Winder for tools.fe.pyjob (made by run2/coord/winder_pyenv_setup.ps1)
        py_winder=env.get("PX2_PY_WINDER", r"C:\PX2work\winder_py\python\python.exe"),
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


def point(pt, **kw) -> dict:
    """Single nearest boundary node to pt [x, y, z] (for fe.fix / fe.stabilize minimal kinematic holds; optional
    body=, tol=). Never grabs a multi-node patch."""
    p = list(map(float, pt))
    if len(p) != 3:
        raise FEError(f"fe.point expects [x, y, z], got {pt!r}")
    return {"point": p, **kw}


# extra selector keys, passed as keywords: body=<volume index>, normal=[nx, ny, nz] (outward normal within 60 deg),
# tol=<mm> (default 1e-3), centroid=True (a face is in when its centre is: for a patch smaller than the elements).


def nodes(*inside, out=()) -> dict:
    """For fe.fix only: the nodes that lie in every one of the face sets `inside` and in none of `out`. No longer needed where a bore held with
    cyl= meets a mirror plane: since FE-CYL-PLANE the deck gives those nodes axes of their own (ccx.mixed_axes)."""
    return {"nodes_in": list(inside)} | ({"nodes_out": list(out)} if out else {})


def fix(on, dofs: str = "xyz", value: float = 0.0, cyl=None, stabilizer: bool | None = None,
        label: str | None = None, rect=None) -> dict:
    """Hold the faces (or single fe.point node): dofs "xyz" (clamp), or one or two letters (a symmetry plane, a sliding
    support). A non-zero value is a prescribed displacement (mm). cyl=[point, axis]: dofs in cylindrical axes about
    that line, "x" radial, "y" tangential, "z" axial (fix(bore, "x", cyl=...) = a rigid frictionless pin, two-way).
    stabilizer=True marks an auxiliary rigid-body restraint (fe.solve warns loudly if it carries > 2 % of applied load).
    rect=[e1, e2]: local Cartesian axes (*TRANSFORM, TYPE=R)."""
    if not dofs or any(ch not in "xyz" for ch in dofs):
        raise FEError(f"fix dofs must be letters from 'xyz', got {dofs!r}")
    if cyl is not None and rect is not None:
        raise FEError("fix cannot set both 'cyl' and 'rect' transforms on the same constraint")
    d = {"on": on, "dofs": dofs, "value": float(value)}
    if cyl is not None:
        d["cyl"] = [list(map(float, cyl[0])), list(map(float, cyl[1]))]
    if rect is not None:
        d["rect"] = [list(map(float, rect[0])), list(map(float, rect[1]))]
    if stabilizer is not None:
        d["stabilizer"] = bool(stabilizer)
    if label is not None:
        d["label"] = str(label)
    return d


def stabilize(pt_or_sel, dofs: str = "xyz", *, body: int | None = None, label: str | None = None,
              tol: float | None = None) -> dict:
    """Minimal single-node auxiliary restraint (stabilizer=True). Pass [x, y, z] (wrapped in fe.point so only ONE
    boundary node is held, never a 96-node ball patch) or an explicit selector dict."""
    if isinstance(pt_or_sel, (list, tuple)) and len(pt_or_sel) == 3 and all(isinstance(v, (int, float)) for v in pt_or_sel):
        kw = {}
        if body is not None:
            kw["body"] = int(body)
        if tol is not None:
            kw["tol"] = float(tol)
        sel = point(pt_or_sel, **kw)
    else:
        sel = pt_or_sel
    return fix(sel, dofs=dofs, stabilizer=True, label=label)


def stabilize_321(p1, p2, p3, *, body: int | None = None, label_prefix: str = "") -> list[dict]:
    """Exact 6-DOF kinematic 3-2-1 rigid-body restraint on three non-collinear points [p1, p2, p3] (1 boundary node
    each, local frame e1 = unit(p2-p1), e3 = unit((p2-p1)x(p3-p1)), e2 = e3 x e1: p1 holds xyz, p2 holds yz, p3 holds z).
    Constrains all 6 rigid modes with zero over-constraint; all three fixes are marked stabilizer=True."""
    import numpy as np

    a, b, c = np.asarray(p1, float), np.asarray(p2, float), np.asarray(p3, float)
    if a.shape != (3,) or b.shape != (3,) or c.shape != (3,):
        raise FEError("stabilize_321 expects three 3D points p1, p2, p3 in frame B")
    v12, v13 = b - a, c - a
    L12, L13 = float(np.linalg.norm(v12)), float(np.linalg.norm(v13))
    n_vec = np.cross(v12, v13)
    Ln = float(np.linalg.norm(n_vec))
    if L12 < 1e-6 or L13 < 1e-6 or Ln < 1e-3 * L12 * L13:
        raise FEError("stabilize_321: points p1, p2, p3 must be distinct and non-collinear")
    e1 = (v12 / L12).tolist()
    e3 = n_vec / Ln
    e2 = np.cross(e3, v12 / L12).tolist()
    kw = {"body": int(body)} if body is not None else {}
    pfx = f"{label_prefix}_" if label_prefix else ""
    return [
        fix(point(a.tolist(), **kw), "xyz", rect=[e1, e2], stabilizer=True, label=f"{pfx}321_p1"),
        fix(point(b.tolist(), **kw), "yz", rect=[e1, e2], stabilizer=True, label=f"{pfx}321_p2"),
        fix(point(c.tolist(), **kw), "z", rect=[e1, e2], stabilizer=True, label=f"{pfx}321_p3"),
    ]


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


def tie(a, b, dofs: str = "xyz", by_area: bool = False) -> dict:
    """Tie two face sets (on different bodies) by their mean displacement: mean u over a = mean u over b, per dof.
    A screw through a spacer between two plates, a pin joint: it passes force, not moment, between the sets.
    by_area: the mean over the area. The default is the mean over the nodes, which puts more of the force where the mesh is finer: wrong next to a refined spot."""
    return {"a": a, "b": b, "dofs": dofs} | ({"by_area": True} if by_area else {})


DEFAULTS = dict(
    name="case", material="7075-T6", fix=[], loads=[], contacts=[], h=None, h_peak=None, refine=[], fields=[],
    curvature=12, peak_in=None, clamp_skip=None, allowable=None, converge=True, tol_pct=5.0, nlgeom=False,
    algo3d=1, first_inc=0.25,
)


def fix_field(on, global_key: str, label: str | None = None, body: int | None = None) -> dict:
    """Submodel boundary: the faces (cut faces of a submodel) take, node by node, the displacement of a finished global
    solve (its cache key) interpolated with the C3D10 shape functions of the global tet that holds each node. The
    global's fields.npz must be in the cache; the key names it, so the submodel's own cache key follows the global.
    body: read only this body of the global (needed where the cut crosses a contact: the two sides move differently)."""
    d = {"on": on, "dofs": "xyz", "value": 0.0, "field_key": str(global_key)}
    if body is not None:
        d["field_body"] = int(body)
    if label is not None:
        d["label"] = str(label)
    return d


def normalise(case: dict) -> dict:
    # Optional additive keys ("ties", "not_converged", "size_field": adaptive rounds) stay omitted when not passed so existing cache keys remain valid.
    unknown = set(case) - set(DEFAULTS) - {"geometry", "ties", "not_converged", "second_order_linear", "high_order_optimize", "straighten_bad", "mesh_threads", "solver",
                                                         "size_field"}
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
    if c.get("solver", "PARDISO") not in ("PARDISO", "SPOOLES", "ITERATIVE CHOLESKY", "ITERATIVE SCALING"):
        raise FEError(f"solver {c['solver']!r}: PARDISO (default), SPOOLES, ITERATIVE CHOLESKY or ITERATIVE SCALING")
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


def _arg_files(args) -> list[Path]:
    """The files a "py" geometry's args name (absolute, or relative to the repository). Their content is part of the key:
    on 12-23 a changed export under an old name brought back the old shape's result (CAM-DRYPROOF-CAD)."""
    if isinstance(args, dict):
        return [p for k in sorted(args) for p in _arg_files(args[k])]
    if isinstance(args, (list, tuple)):
        return [p for v in args for p in _arg_files(v)]
    if isinstance(args, (str, Path)) and 0 < len(str(args)) < 260 and Path(str(args)).suffix:
        p = Path(str(args))
        p = p if p.is_absolute() else Path(__file__).resolve().parents[2] / p
        try:
            return [p] if p.is_file() else []
        except OSError:
            return []
    return []


def geometry_fingerprint(g: dict) -> str:
    """What the geometry depends on besides the dict itself: the content of the files behind it."""
    if "step" in g:
        p = Path(g["step"])
        if not p.exists():
            raise FEError(f"bad geometry: STEP file not found: {p}")
        return _file_hash(p)
    if "py" in g:
        f = py_callable(g["py"])
        files = _arg_files(g.get("args"))
        if "cache_tag" in g:
            own = hashlib.sha256(json.dumps([str(g["cache_tag"]), g.get("args")], sort_keys=True).encode()).hexdigest()
        else:
            own = _file_hash(Path(importlib.import_module(f.__module__).__file__))
        return "|".join([own] + [_file_hash(p) for p in files])
    if "part" in g:
        from .twin import _sha, mesh_set_info
        minus = list(g.get("minus", [])) + [p for a in g.get("also", []) for p in a.get("minus", [])]
        stls = [a["stl"] for a in g.get("also", []) if "stl" in a]
        return "|".join([mesh_set_info(g.get("mesh_set"))["glb_sha256"]] + [_sha(Path(p)) for p in minus + stls])
    return ""


def cache_key(c: dict, where: str = "winder") -> str:
    """Hash of everything a result depends on, plus the machine when it is not Winder (the default), so a local
    run is a real local run and not Winder's cached result."""
    parts = [VERSION, c, geometry_fingerprint(c["geometry"])] + ([where] if where != "winder" else [])
    blob = json.dumps(parts, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def case_key(case: dict, where: str = "winder") -> str:
    """Public helper: normalise a raw case dict and return its 16-char fe_cache key without meshing or solving."""
    from .api import result_key
    return result_key(normalise(case), where=where)


def is_cached(case_or_key: dict | str, where: str = "winder") -> bool:
    """Return True if a finished result.json already exists in fe_cache for case_or_key (case dict or 16-char key)."""
    key = case_or_key if isinstance(case_or_key, str) else case_key(case_or_key, where=where)
    if not re.fullmatch(r"[0-9a-f]{16}", str(key)):
        return False
    return (settings()["cache"] / str(key) / "result.json").is_file()
