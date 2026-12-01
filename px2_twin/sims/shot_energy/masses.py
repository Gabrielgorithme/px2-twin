"""BAL-01 moving-mass model.

Two layers:

1. ``load_mass_model``: resolves every mass and inertia of the parts that move
   during the shot, each with value, unit, provenance and source. Inputs come
   from ``moving_masses_v1.json`` (handoff values and estimates, ``assumed``),
   the DesignSpec (limb section) and the CAD snapshot (free length, axle offset).
   When a CAD-01 export exists under ``data/cad_exports/<id>/mass_properties.json``
   the CAD values replace the handoff ones (data change only, no code change). They stay
   ``assumed``: CAD volume x database density, as the export itself labels them.
   ``overrides`` lets a measurement replace any input (provenance ``measured``).

2. ``virtual_mass``: the quasi-static kinematics of ``draw_force`` turn those
   masses into masses referred to the nock. For a draw rate v = d(draw)/dt,
   the kinetic energy of everything that moves is KE = 1/2 * m_eq(draw) * v^2,
   with m_eq = m_bolt + sum of the bow terms below (both sides):

   - limb_free: the 2 x 2 free limb lengths, distributed, from the elastica shapes;
   - limb_clamped: the limb length inside the tip clamp, rigid with the tip;
   - tip_rest: the A. Cam subassembly minus the cam, rigid with the tip;
   - cam: translation of its CoM plus rotation (absolute cam angle phi);
   - string_primary, string_secondary: free spans (material fixed at the nock /
     anchor end) plus the part wrapped on the cam.

   Quasi-static means the limb shape at each draw is the static elastica.
   Dynamic shape changes (limb vibration modes) are BAL-03's business.

Frame B, mm, g. Plan-view (XY) kinematics as in draw_force; rotations about +Z.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel

from px2_twin.core.paths import DATA_DIR
from px2_twin.core.schema import CadSnapshot, DesignSpec, Provenance

MASS_DATA_FILE = Path(__file__).resolve().parent / "moving_masses_v1.json"
CAD_EXPORTS_DIR = DATA_DIR / "cad_exports"
CAD_MASS_FILE = "mass_properties.json"
GRAIN_G = 0.06479891


class Quantity(BaseModel):
    value: Any
    unit: str
    provenance: Provenance
    source: str
    range: list[float] | None = None


class MassModel(BaseModel):
    """Resolved moving masses for ONE side of the bow unless stated, plus the bolt."""

    items: dict[str, Quantity]
    cad_export: str | None = None

    def v(self, key: str) -> Any:
        return self.items[key].value

    def table(self) -> list[dict[str, Any]]:
        return [
            {"item": k, "value": q.value, "unit": q.unit, "provenance": q.provenance, "source": q.source}
            for k, q in self.items.items()
        ]


# ---------------------------------------------------------------- loading

def _limb_area_mm2(design: DesignSpec, a25: float) -> float:
    ls = design.limbs_strings
    w, t = ls.limb_width_mm, ls.limb_thickness_mm
    stadium = w * t - (4.0 - math.pi) * (t / 2.0) ** 2
    if ls.section_mode == "rectangular":
        return w * t
    if ls.section_mode == "stadium":
        return stadium
    # scaled_25mm: same rule draw_force uses for I (width scaling of the 25 mm part)
    if abs(t - 5.0) < 1e-9:
        return a25 * w / 25.0
    return stadium


def latest_cad_export(root: Path = CAD_EXPORTS_DIR) -> Path | None:
    """Newest export folder (lexical order of its id) that holds a mass file."""
    if not root.exists():
        return None
    cands = sorted(p for p in root.iterdir() if p.is_dir() and (p / CAD_MASS_FILE).exists())
    return cands[-1] if cands else None


def _part_rows(comps: dict[str, dict], names: list[str]) -> dict[str, dict]:
    """Part rows with a mass (suppressed parts carry mass_g None; subassembly rows are skipped)."""
    return {
        n: comps[n]
        for n in names
        if n in comps and comps[n].get("mass_g") is not None and comps[n].get("kind", "part") != "assembly"
    }


def _cad_group(
    comps: dict[str, dict], prefix: str, exclude: tuple[str, ...] = (), members: list[str] | None = None
) -> dict | None:
    """Mass, CoM (B, xy) and Izz about the group CoM.

    members: explicit component list (``groups.json`` of the export). Without it, every
    component whose name equals ``prefix`` or starts with ``prefix + '/'`` is taken; if a
    subassembly row is listed with its children, the children are used.
    Izz per component is taken about its own CoM (key ``Izz_com_gmm2`` or the [2][2]
    term of ``inertia_com_B_gmm2``) and moved with the parallel-axis rule.
    """
    if members is not None:
        sel = _part_rows(comps, members)
    else:
        sel = {
            n: c
            for n, c in comps.items()
            if (n == prefix or n.startswith(prefix + "/"))
            and not any(n == e or n.startswith(e + "/") for e in exclude)
            and c.get("mass_g") is not None
        }
        children = {n: c for n, c in sel.items() if n != prefix}
        if children:
            sel = children
    if not sel:
        return None
    m = sum(float(c["mass_g"]) for c in sel.values())
    if m <= 0:
        return None
    com = sum(float(c["mass_g"]) * np.asarray(c["com_B_mm"][:2], float) for c in sel.values()) / m
    izz = 0.0
    for c in sel.values():
        if "Izz_com_gmm2" in c:
            i_own = float(c["Izz_com_gmm2"])
        else:
            i_own = float(np.asarray(c["inertia_com_B_gmm2"], float)[2, 2])
        d = np.asarray(c["com_B_mm"][:2], float) - com
        izz += i_own + float(c["mass_g"]) * float(d @ d)
    by_mat: dict[str, float] = {}
    for c in sel.values():
        if c.get("material"):
            by_mat[str(c["material"])] = by_mat.get(str(c["material"]), 0.0) + float(c["mass_g"])
    return {"mass_g": m, "com_xy": com, "Izz_com": izz, "names": sorted(sel), "materials": sorted(by_mat), "by_material": by_mat}


def _rot(deg: float) -> np.ndarray:
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def _pose_xy(transforms: dict, name: str, cfg: str = "Load") -> tuple[np.ndarray, float, np.ndarray] | None:
    """Origin (B, xy), angle of the part x axis about +Z (deg) and the part z axis in B."""
    c = transforms.get("components", {}).get(name)
    if not c or not c.get(cfg):
        return None
    r = np.asarray(c[cfg]["R_rowvec"], float).reshape(3, 3)  # p_B = p_part @ R + T
    t = np.asarray(c[cfg]["T_mm"], float)
    return t[:2], math.degrees(math.atan2(r[0, 1], r[0, 0])), r[2]


# CAD component names of the +Y side (groups.json of CAD-01). The -Y side is its mirror image.
CAD_CAM = "A. Cam-1/LeftCam-1"
CAD_TIP_SUBASSEMBLY = "A. Cam-1"
# x axis of this part runs along the clamped limb, pointing to the limb root (checked against
# the Load limb mesh in docs/ballistics/masses.md section 6)
CAD_TIP_REF_PART = "A. Cam-1/LimbClamp-1"


def _apply_cad(items: dict[str, Quantity], export_dir: Path, cad: CadSnapshot, tip_load_deg: float) -> None:
    """Replace the handoff masses by the CAD-01 export.

    Provenance stays ``assumed``: the export's masses are CAD volume x a material-database
    density with the material the CAD assigns (the export's own label, manifest
    ``source.provenance``). Positions and poses are read from the CAD.
    """
    data = json.loads((export_dir / CAD_MASS_FILE).read_text(encoding="utf-8"))
    comps: dict[str, dict] = data.get("components", data)
    groups_f, tr_f = export_dir / "groups.json", export_dir / "transforms.json"
    groups = json.loads(groups_f.read_text(encoding="utf-8"))["groups"] if groups_f.exists() else None
    transforms = json.loads(tr_f.read_text(encoding="utf-8")) if tr_f.exists() else {}
    tag = f"CAD-01 export {export_dir.name}/{CAD_MASS_FILE} (CAD volume x database density; assumed per the export)"

    # cam frame at the CAD Load pose: origin on the axle, x axis at the absolute cam angle phi
    cam_pose = _pose_xy(transforms, CAD_CAM)
    if cam_pose is not None:
        axle, phi = cam_pose[0], cam_pose[1]
        frame_src = f"cam part frame, transforms.json Load: origin ({axle[0]:.3f}, {axle[1]:.3f}), x axis {phi:.3f} deg"
    else:
        axle, phi = np.asarray(cad.load_pose.axle_B, float), cad.load_pose.phi_deg
        frame_src = "cam frame from the snapshot Load pose (no transforms.json in the export)"
    d_axle = float(np.hypot(*(axle - np.asarray(cad.load_pose.axle_B, float))))
    d_phi = abs((phi - cad.load_pose.phi_deg + 180.0) % 360.0 - 180.0)
    items["cad_pose_vs_snapshot"] = Quantity(
        value={"axle_mm": d_axle, "phi_deg": d_phi},
        unit="mm, deg",
        provenance="assumed",
        source=f"{frame_src}, against the CadSnapshot Load pose (axle_B, phi_deg). Non-zero = export and snapshot drifted.",
    )

    cam = _cad_group(comps, CAD_CAM, members=groups["cam_left"]["members"] if groups else None)
    tip_members = groups["cam_left"]["members"] + groups["limb_tip_left"]["members"] if groups else None
    tip = _cad_group(comps, CAD_TIP_SUBASSEMBLY, members=tip_members)
    rest = _cad_group(
        comps, CAD_TIP_SUBASSEMBLY, exclude=(CAD_CAM,), members=groups["limb_tip_left"]["members"] if groups else None
    )
    if cam is not None:
        c_local = _rot(-phi) @ (cam["com_xy"] - axle)
        k2 = (cam["Izz_com"] + cam["mass_g"] * float(c_local @ c_local)) / cam["mass_g"]
        src = f"{tag}: {', '.join(cam['names'])} ({', '.join(cam['materials']) or 'material n/a'}); {frame_src}"
        items["cam_mass"] = Quantity(value=cam["mass_g"], unit="g", provenance="assumed", source=src)
        items["cam_radius_of_gyration"] = Quantity(value=math.sqrt(k2), unit="mm", provenance="assumed", source=src)
        items["cam_com_local"] = Quantity(
            value=[float(c_local[0]), float(c_local[1])],
            unit="mm (cam frame, origin at axle)",
            provenance="assumed",
            source=src,
        )
    if tip is not None:
        items["tip_assembly_total"] = Quantity(
            value=tip["mass_g"],
            unit="g",
            provenance="assumed",
            source=f"{tag}: {len(tip['names'])} parts (groups cam_left + limb_tip_left = A. Cam-1 without the limbs)",
        )
    if rest is not None and cam is not None:
        ref = _pose_xy(transforms, CAD_TIP_REF_PART)
        if ref is not None:
            tip_deg = ref[1] - 180.0
            tip_src = f"tip angle {tip_deg:.3f} deg = x axis of {CAD_TIP_REF_PART} (Load, transforms.json) reversed"
        else:
            tip_deg = tip_load_deg
            tip_src = f"tip angle {tip_deg:.3f} deg given by the caller (no transforms.json in the export)"
        r = _rot(tip_deg)
        off = np.asarray(cad.limb.axle_offset_local, float)
        tip_pt = axle - r @ off
        c_local = r.T @ (rest["com_xy"] - tip_pt)
        src = (
            f"{tag}: {len(rest['names'])} parts ({', '.join(rest['materials'])}); {tip_src}; "
            f"axle offset {tuple(off)} in the tip frame (snapshot)"
        )
        al = sum(v for k, v in rest["by_material"].items() if k.startswith("6061") or k.startswith("7075"))
        items["tip_rest_aluminium_mass"] = Quantity(
            value=al, unit="g", provenance="assumed",
            source=f"{tag}: aluminium parts of group limb_tip_left; by material {rest['by_material']}",
        )
        items["tip_angle_cad_load"] = Quantity(value=tip_deg, unit="deg", provenance="assumed", source=tip_src)
        items["tip_rest_com_local"] = Quantity(
            value=[float(c_local[0]), float(c_local[1])], unit="mm (tip frame)", provenance="assumed", source=src
        )
        items["tip_rest_radius_of_gyration"] = Quantity(
            value=math.sqrt(rest["Izz_com"] / rest["mass_g"]), unit="mm", provenance="assumed", source=src
        )

    # CAD cross-checks of inputs that stay hand-set (limb section, string mass): reported, not swapped in
    limbs = _part_rows(comps, groups["limbs_Load"]["members"]) if groups and "limbs_Load" in groups else {}
    if limbs:
        c0 = next(iter(limbs.values()))
        items["cad_limb_25mm"] = Quantity(
            value={
                "mass_g": float(c0["mass_g"]),
                "volume_mm3": float(c0.get("volume_mm3", 0.0)),
                "density_g_cm3": c0.get("density_g_cm3"),
                "n": len(limbs),
            },
            unit="g, mm^3, g/cm^3",
            provenance="assumed",
            source=f"{tag}: {', '.join(sorted(limbs))}. 25 mm CAD limb; the preset limb may be narrower.",
        )
    strings = _part_rows(comps, groups["strings_Load"]["members"]) if groups and "strings_Load" in groups else {}
    if strings:
        items["cad_strings"] = Quantity(
            value={
                n: {
                    "mass_g": float(c["mass_g"]),
                    "volume_mm3": float(c.get("volume_mm3", 0.0)),
                    "density_g_cm3": c.get("density_g_cm3"),
                }
                for n, c in strings.items()
            },
            unit="g, mm^3, g/cm^3",
            provenance="assumed",
            source=f"{tag}: Load string parts, modelled in the CAD as solid round sections",
        )
    asm = comps.get("__assembly__") or data.get("__assembly__")
    if asm is not None and "mass_g" in asm:
        items["crossbow_total"] = Quantity(
            value=float(asm["mass_g"]),
            unit="g",
            provenance="assumed",
            source=f"{tag}: __assembly__ (hidden components excluded)",
        )


def load_mass_model(
    design: DesignSpec,
    cad: CadSnapshot,
    cad_export: Path | str | None = "auto",
    overrides: dict[str, dict] | None = None,
    tip_load_deg: float = -13.12,
    data_file: Path = MASS_DATA_FILE,
) -> MassModel:
    """Resolve all moving masses.

    cad_export: "auto" = newest ``data/cad_exports/<id>`` with ``mass_properties.json``;
    a path = that export; None = handoff values only.
    overrides: {item: {"value": .., "provenance": "measured", "source": ".."}} applied last.
    tip_load_deg: limb tip angle of the CAD Load pose. Fallback only, for an export without
    ``transforms.json``; otherwise the angle is read from the LimbClamp-1 pose (CAD-01: -25.0 deg).
    The default is the draw_force full-draw angle of the frozen preset, which is NOT the CAD
    Load pose (that pose is the pre-derating design); an export without transforms is approximate.
    """
    raw = json.loads(Path(data_file).read_text(encoding="utf-8"))
    items: dict[str, Quantity] = {}
    for k, d in raw["items"].items():
        items[k] = Quantity(
            value=d["value"], unit=d["unit"], provenance=d["provenance"], source=d["source"], range=d.get("range")
        )

    export_dir: Path | None
    if cad_export == "auto":
        export_dir = latest_cad_export()
    elif cad_export is None:
        export_dir = None
    else:
        export_dir = Path(cad_export)
    if export_dir is not None:
        _apply_cad(items, export_dir, cad, tip_load_deg)

    for k, d in (overrides or {}).items():
        base = items.get(k)
        items[k] = Quantity(
            value=d["value"],
            unit=d.get("unit", base.unit if base else ""),
            provenance=d.get("provenance", "measured"),
            source=d.get("source", "override"),
        )

    # ---- derived per-side quantities (provenance = weakest input)
    ls = design.limbs_strings
    n = ls.limbs_per_cam
    area = _limb_area_mm2(design, float(items["limb_area_25mm_stadium"].value))
    rho = float(items["limb_density"].value) * 1e-3  # g/mm^3
    lam = rho * area  # g/mm per limb
    lfree = cad.limb.free_length_mm
    lclamp = float(items["limb_in_clamp_length"].value)

    def worst(*keys: str) -> Provenance:
        order = {"assumed": 0, "simulated": 1, "measured": 2}
        return min((items[k].provenance for k in keys), key=lambda p: order[p])

    items["limb_area"] = Quantity(
        value=area, unit="mm^2", provenance=worst("limb_area_25mm_stadium"),
        source=f"{ls.limb_width_mm} x {ls.limb_thickness_mm} mm, section_mode {ls.section_mode} (DesignSpec)",
    )
    items["limb_free_mass_per_side"] = Quantity(
        value=n * lam * lfree, unit="g", provenance=worst("limb_density", "limb_area_25mm_stadium"),
        source=f"{n} limbs x {lfree} mm free length (CAD snapshot) x {area:.1f} mm^2 x density",
    )
    items["limb_clamped_mass_per_side"] = Quantity(
        value=n * lam * lclamp, unit="g", provenance=worst("limb_density", "limb_in_clamp_length"),
        source=f"{n} limbs x {lclamp} mm inside the tip clamp x {area:.1f} mm^2 x density",
    )
    m_tip = float(items["tip_assembly_total"].value)
    m_cam = float(items["cam_mass"].value)
    if m_cam >= m_tip:
        raise ValueError(f"cam mass {m_cam} g >= tip assembly {m_tip} g")
    items["tip_rest_mass"] = Quantity(
        value=m_tip - m_cam, unit="g", provenance=worst("tip_assembly_total", "cam_mass"),
        source="tip_assembly_total - cam_mass (clamps, spacers, axle pin, fasteners)",
    )
    k_cam = float(items["cam_radius_of_gyration"].value)
    items["cam_I_axle"] = Quantity(
        value=m_cam * k_cam**2, unit="g*mm^2", provenance=worst("cam_mass", "cam_radius_of_gyration"),
        source="cam_mass x cam_radius_of_gyration^2, about the axle (+Z)",
    )
    items["bolt_mass_candidates_g"] = Quantity(
        value=[round(g * GRAIN_G, 3) for g in items["bolt_mass_candidates_gr"].value], unit="g",
        provenance=items["bolt_mass_candidates_gr"].provenance, source="bolt_mass_candidates_gr x 0.06479891 g/gr",
    )
    return MassModel(items=items, cad_export=str(export_dir) if export_dir else None)


# ---------------------------------------------------------------- kinematics

def local_quadratic_derivative(x: np.ndarray, y: np.ndarray, half: int = 4) -> np.ndarray:
    """dy/dx by a least-squares quadratic over +-half samples (non-uniform x allowed).

    y may be (N,) or (N, ...). Smooths the 0.01 mm rounding of draw_force limb_xy.
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    flat = y.reshape(n, -1)
    out = np.empty_like(flat)
    for i in range(n):
        lo, hi = max(0, i - half), min(n, i + half + 1)
        if hi - lo < 3:
            lo, hi = max(0, hi - 3), min(n, lo + 3)
        dx = x[lo:hi] - x[i]
        a = np.c_[np.ones_like(dx), dx, dx * dx]
        coef, *_ = np.linalg.lstsq(a, flat[lo:hi], rcond=None)
        out[i] = coef[1]
    return out.reshape(y.shape)


def rigid_ke_coeff(m: float, i_com: float, v_com: np.ndarray, omega: np.ndarray) -> np.ndarray:
    """2*KE / v^2 of a rigid body: m |v_com|^2 + I_com omega^2 (per unit draw rate)."""
    return m * (v_com**2).sum(-1) + i_com * omega**2


def span_ke_coeff(mu: float, length: np.ndarray, v_start: np.ndarray, e_dot: np.ndarray) -> np.ndarray:
    """2*KE / v^2 of a straight inextensible span, material fixed at its start point.

    Material at distance s from the start moves at v_start + s * de/dt, so
    integral_0^L mu |v_start + s e_dot|^2 ds = mu (L|v0|^2 + L^2 v0.e_dot + L^3/3 |e_dot|^2).
    """
    v0v0 = (v_start**2).sum(-1)
    v0e = (v_start * e_dot).sum(-1)
    ee = (e_dot**2).sum(-1)
    return mu * (length * v0v0 + length**2 * v0e + length**3 / 3.0 * ee)


class VirtualMass(BaseModel):
    """Masses referred to the nock along the draw (both sides), g. Provenance: simulated
    kinematics on assumed masses."""

    draw_mm: list[float]
    string_x_B: list[float]
    terms_g: dict[str, list[float]]
    bow_total_g: list[float]
    bolt_g: float
    deriv_half_window: int


def virtual_mass(
    draw_out: Any,
    mm: MassModel,
    secondary_post_B: tuple[float, float],
    free_length_mm: float = 182.0,
    pin_y: float = 5.352,
    half: int = 4,
    sides: int = 2,
) -> VirtualMass:
    """Bow masses referred to the nock along the draw, from draw_force kinematics.

    draw_out: DrawForceOutput (or its model_dump()). Uses the solved points only
    (first point a few mm behind brace); the brace limit of the limb and cam terms is 0
    because string length changes to second order there.
    """
    if hasattr(draw_out, "model_dump"):
        draw_out = draw_out.model_dump()
    pts = draw_out["points"]
    d = np.array([p["draw_mm"] for p in pts])
    sx = np.array([p["string_x_B"] for p in pts])
    axle = np.array([p["axle_xy"] for p in pts], float)
    phi = np.radians([p["phi_deg"] for p in pts])
    tip = np.radians([p["tip_deg"] for p in pts])
    limb = np.array([p["limb_xy"] for p in pts], float)  # (N, K, 2)
    pin = np.array([[p["pin_x_B"], 0.0] for p in pts])
    tp = np.array([p["primary_tangent_xy"] for p in pts], float)
    ts = np.array([p["secondary_tangent_xy"] for p in pts], float)
    nlimb = len(pts[0]["limb_xy"])

    g = lambda arr: local_quadratic_derivative(d, arr, half)  # noqa: E731

    # tip frame from the unrounded axle and tip angle; the axle offset is recovered from limb_xy[-1]
    t_hat = np.c_[np.cos(tip), np.sin(tip)]
    n_hat = np.c_[-np.sin(tip), np.cos(tip)]
    off = np.array([((axle[i] - limb[i, -1]) @ t_hat[i], (axle[i] - limb[i, -1]) @ n_hat[i]) for i in range(len(d))])
    a_off, b_off = float(np.median(off[:, 0])), float(np.median(off[:, 1]))
    tip_pt = axle - a_off * t_hat - b_off * n_hat

    def body_point(local: tuple[float, float]) -> np.ndarray:
        return tip_pt + local[0] * t_hat + local[1] * n_hat

    w_tip = g(tip)
    w_cam = g(phi)
    terms: dict[str, np.ndarray] = {}

    # limb_free: distributed over the free length, trapezoid weights per station
    lam = float(mm.v("limb_area")) * float(mm.v("limb_density")) * 1e-3  # g/mm per limb
    n_limbs = float(mm.v("limb_free_mass_per_side")) / (lam * free_length_mm)
    w_st = np.full(nlimb, free_length_mm / (nlimb - 1))
    w_st[0] *= 0.5
    w_st[-1] *= 0.5
    v_limb = g(limb)  # (N, K, 2)
    terms["limb_free"] = sides * n_limbs * lam * ((v_limb**2).sum(-1) * w_st[None, :]).sum(-1)

    # limb_clamped: rigid, CoM at (Lc/2, 0) in the tip frame
    lc = float(mm.v("limb_in_clamp_length"))
    m_lc = float(mm.v("limb_clamped_mass_per_side"))
    terms["limb_clamped"] = sides * rigid_ke_coeff(m_lc, m_lc * lc**2 / 12.0, g(body_point((lc / 2.0, 0.0))), w_tip)

    # tip_rest
    m_r = float(mm.v("tip_rest_mass"))
    k_r = float(mm.v("tip_rest_radius_of_gyration"))
    c_r = tuple(mm.v("tip_rest_com_local"))
    terms["tip_rest"] = sides * rigid_ke_coeff(m_r, m_r * k_r**2, g(body_point(c_r)), w_tip)

    # cam: CoM in the cam frame (origin axle, absolute angle phi)
    m_c = float(mm.v("cam_mass"))
    c_c = np.asarray(mm.v("cam_com_local"), float)
    i_axle = float(mm.v("cam_I_axle"))
    i_com = i_axle - m_c * float(c_c @ c_c)
    cam_com = axle + np.c_[np.cos(phi) * c_c[0] - np.sin(phi) * c_c[1], np.sin(phi) * c_c[0] + np.cos(phi) * c_c[1]]
    terms["cam"] = sides * rigid_ke_coeff(m_c, i_com, g(cam_com), w_cam)

    # strings
    mu_p = float(mm.v("string_primary_linear_density")) * 1e-3  # g/mm
    mu_s = float(mm.v("string_secondary_linear_density")) * 1e-3
    start = pin + np.array([0.0, pin_y])
    vec = tp - start
    span = np.hypot(vec[:, 0], vec[:, 1])
    e = vec / span[:, None]
    centre = mu_p * pin_y * ((g(sx)[:, None] * np.array([1.0, 0.0])) ** 2).sum(-1)  # centre piece moves with the nock
    span_term = span_ke_coeff(mu_p, span, g(start), g(e))
    lp = float(draw_out["Lp_mm"])
    wrap_p = np.clip(lp - pin_y - 1.5 * math.pi / 2.0 - span, 0.0, None)
    r_wrap_p = np.hypot(*(tp - axle).T)
    v_ax = g(axle)
    wrap_term_p = mu_p * wrap_p * ((v_ax**2).sum(-1) + (r_wrap_p * w_cam) ** 2)
    terms["string_primary"] = sides * (centre + span_term + wrap_term_p)

    post = np.asarray(secondary_post_B, float)
    vec_s = ts - post
    span_s = np.hypot(vec_s[:, 0], vec_s[:, 1])
    e_s = vec_s / span_s[:, None]
    span_term_s = span_ke_coeff(mu_s, span_s, np.zeros_like(e_s), g(e_s))
    ls_len = float(draw_out["Ls_mm"])
    wrap_s = np.clip(ls_len - span_s, 0.0, None)
    r_wrap_s = np.hypot(*(ts - axle).T)
    wrap_term_s = mu_s * wrap_s * ((v_ax**2).sum(-1) + (r_wrap_s * w_cam) ** 2)
    terms["string_secondary"] = sides * (span_term_s + wrap_term_s)

    total = sum(terms.values())
    return VirtualMass(
        draw_mm=d.tolist(),
        string_x_B=sx.tolist(),
        terms_g={k: v.tolist() for k, v in terms.items()},
        bow_total_g=total.tolist(),
        bolt_g=float(mm.v("bolt_mass")),
        deriv_half_window=half,
    )


def physical_mass_summary(mm: MassModel, sides: int = 2) -> dict[str, float]:
    """Physical mass of every moving group, both sides, g."""
    return {
        "limb_free": sides * float(mm.v("limb_free_mass_per_side")),
        "limb_clamped": sides * float(mm.v("limb_clamped_mass_per_side")),
        "tip_rest": sides * float(mm.v("tip_rest_mass")),
        "cam": sides * float(mm.v("cam_mass")),
        "bolt": float(mm.v("bolt_mass")),
    }


# ---------------------------------------------------------------- report

RHO_6061, RHO_7075 = 2.70, 2.81  # g/cm^3, SolidWorks material database (assumed)


def _case_7075(mm: MassModel) -> dict[str, float]:
    """All 6061 parts of the tip (cam, clamps, spacers) in 7075 instead: CoMs kept, masses scaled."""
    r = RHO_7075 / RHO_6061 - 1.0
    al_rest = float(mm.v("tip_rest_aluminium_mass")) if "tip_rest_aluminium_mass" in mm.items else 0.0
    cam = float(mm.v("cam_mass"))
    return {"cam_mass": cam * (1 + r), "tip_assembly_total": float(mm.v("tip_assembly_total")) + r * (cam + al_rest)}


# (label, function of the nominal model -> overrides). Bands: section 4 of docs/ballistics/masses.md.
SENSITIVITY_CASES: list[tuple[str, Any]] = [
    ("limb density 1.80 g/cm3", lambda m: {"limb_density": 1.80}),
    ("limb density 2.05 g/cm3", lambda m: {"limb_density": 2.05}),
    ("tip assembly -10 % (cam fixed)", lambda m: {"tip_assembly_total": 0.9 * m.v("tip_assembly_total") + 0.1 * m.v("cam_mass")}),
    ("tip assembly +10 % (cam fixed)", lambda m: {"tip_assembly_total": 1.1 * m.v("tip_assembly_total") - 0.1 * m.v("cam_mass")}),
    ("cam and clamps in 7075, not 6061", _case_7075),
    ("cam radius of gyration -10 %", lambda m: {"cam_radius_of_gyration": 0.9 * m.v("cam_radius_of_gyration")}),
    ("cam radius of gyration +10 %", lambda m: {"cam_radius_of_gyration": 1.1 * m.v("cam_radius_of_gyration")}),
    ("cam CoM on the axle", lambda m: {"cam_com_local": [0.0, 0.0]}),
    ("tip rest CoM 3 mm toward the clamp middle", lambda m: {"tip_rest_com_local": [m.v("tip_rest_com_local")[0] - 3.0, m.v("tip_rest_com_local")[1]]}),
    ("tip rest CoM 3 mm outboard", lambda m: {"tip_rest_com_local": [m.v("tip_rest_com_local")[0], m.v("tip_rest_com_local")[1] + 3.0]}),
    ("tip rest radius of gyration -30 %", lambda m: {"tip_rest_radius_of_gyration": 0.7 * m.v("tip_rest_radius_of_gyration")}),
    ("tip rest radius of gyration +30 %", lambda m: {"tip_rest_radius_of_gyration": 1.3 * m.v("tip_rest_radius_of_gyration")}),
    ("strings 4.0 g/m", lambda m: {"string_primary_linear_density": 4.0, "string_secondary_linear_density": 4.0}),
    ("strings 6.9 g/m (solid, as in the CAD)", lambda m: {"string_primary_linear_density": 6.9, "string_secondary_linear_density": 6.9}),
    ("limb in clamp 40 mm", lambda m: {"limb_in_clamp_length": 40.0}),
    ("limb in clamp 60 mm", lambda m: {"limb_in_clamp_length": 60.0}),
]


def _at(vm: VirtualMass, draw: float) -> float:
    return float(np.interp(draw, vm.draw_mm, vm.bow_total_g))


def sensitivity(
    design: DesignSpec, cad: CadSnapshot, draw_out: Any, draws: tuple[float, ...], cad_export: Path | str | None = "auto"
) -> list[dict[str, Any]]:
    """Bow virtual mass at the given draws, nominal and with each assumed input moved to its band end."""
    post = design.limbs_strings.secondary_post_B
    base_mm = load_mass_model(design, cad, cad_export=cad_export)
    base = virtual_mass(draw_out, base_mm, post, cad.limb.free_length_mm, cad.hook_pin_y_B)
    rows = [{"case": "nominal", "values": [_at(base, x) for x in draws]}]
    for label, fn in SENSITIVITY_CASES:
        ov = {k: {"value": v, "provenance": "assumed", "source": f"sensitivity: {label}"} for k, v in fn(base_mm).items()}
        m = load_mass_model(design, cad, cad_export=cad_export, overrides=ov)
        vm = virtual_mass(draw_out, m, post, cad.limb.free_length_mm, cad.hook_pin_y_B)
        rows.append({"case": label, "values": [_at(vm, x) for x in draws]})
    return rows


def main(preset: str = "frozen_2026_11_29", csv_out: str | None = None, json_out: str | None = None) -> None:
    """Print the tables used in docs/ballistics/masses.md; optionally write the virtual-mass CSV."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    design = load_preset(preset)
    cad = load_snapshot()
    out, _ = DRAW.run(design, cad, {})
    mm = load_mass_model(design, cad)
    print(f"preset {preset}; CAD export: {mm.cad_export}")
    print("\n| item | value | unit | provenance |\n|---|---|---|---|")
    for r in mm.table():
        v = r["value"]
        v = f"{v:.4g}" if isinstance(v, float) else v
        print(f"| {r['item']} | {v} | {r['unit']} | {r['provenance']} |")
    print("\nPhysical moving mass, both sides (g):", {k: round(v, 1) for k, v in physical_mass_summary(mm).items()})

    vm = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    draws = (2.1, 25.0, 50.0, 75.0, 100.0, 125.0, out.stroke_mm)
    print("\n| term (g, both sides) | " + " | ".join(f"{x:.1f}" for x in draws) + " |")
    print("|---" * (len(draws) + 1) + "|")
    for k, v in vm.terms_g.items():
        print(f"| {k} | " + " | ".join(f"{np.interp(x, vm.draw_mm, v):.2f}" for x in draws) + " |")
    print("| **bow total** | " + " | ".join(f"{_at(vm, x):.2f}" for x in draws) + " |")

    hand = load_mass_model(design, cad, cad_export=None)
    vmh0 = virtual_mass(out, hand, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    print("\nHandoff-only model (no CAD export), for comparison:")
    print("| term (g, both sides) | " + " | ".join(f"{x:.1f}" for x in draws) + " |")
    print("|---" * (len(draws) + 1) + "|")
    for k, v in vmh0.terms_g.items():
        print(f"| {k} | " + " | ".join(f"{np.interp(x, vmh0.draw_mm, v):.2f}" for x in draws) + " |")
    print("| **bow total** | " + " | ".join(f"{_at(vmh0, x):.2f}" for x in draws) + " |")
    print(f"Strings in the model: Lp {out.Lp_mm:.1f} mm, Ls {out.Ls_mm:.1f} mm (draw_force, per half)")

    print("\nConvergence (derivative half-window 2 / 4 / 8 samples), bow total at full draw and at 50 mm:")
    for h in (2, 4, 8):
        vmh = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B, half=h)
        print(f"  half={h}: {_at(vmh, out.stroke_mm):.3f} g, {_at(vmh, 50.0):.3f} g")

    sd = (50.0, 100.0, out.stroke_mm)
    print("\n| case | " + " | ".join(f"m_eq at {x:.1f} mm (g)" for x in sd) + " | change at full draw |")
    print("|---" * (len(sd) + 2) + "|")
    rows = sensitivity(design, cad, out, sd)
    nom = rows[0]["values"][-1]
    for r in rows:
        print(f"| {r['case']} | " + " | ".join(f"{v:.2f}" for v in r["values"]) + f" | {100 * (r['values'][-1] / nom - 1):+.1f} % |")

    if json_out:
        payload = {
            "schema": "px2.moving_masses_resolved/1",
            "preset": preset,
            "cad_export": Path(mm.cad_export).name if mm.cad_export else None,
            "frame": "B (mm, g, g*mm^2); per side unless stated; plan-view rotations about +Z",
            "generator": "python -m px2_twin.sims.shot_energy.masses <preset> <csv> <json>",
            "items": {k: q.model_dump() for k, q in mm.items.items()},
            "physical_both_sides_g": physical_mass_summary(mm),
            "virtual_mass_full_draw_g": {k: v[-1] for k, v in vm.terms_g.items()} | {"bow_total": vm.bow_total_g[-1]},
            "virtual_mass_provenance": "simulated (draw_force kinematics) on assumed masses",
        }
        Path(json_out).write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {json_out}")

    if csv_out:
        keys = list(vm.terms_g)
        with open(csv_out, "w", encoding="utf-8") as f:
            f.write("# BAL-01 virtual mass referred to the nock, both sides, g. provenance: simulated kinematics "
                    f"(draw_force preset {preset}) on assumed masses, CAD export "
                    f"{Path(mm.cad_export).name if mm.cad_export else 'none'}. bolt_g={vm.bolt_g:.3f} (assumed, 154 gr)\n")
            f.write("draw_mm,string_x_B," + ",".join(keys) + ",bow_total\n")
            for i, x in enumerate(vm.draw_mm):
                f.write(f"{x:.2f},{vm.string_x_B[i]:.3f}," + ",".join(f"{vm.terms_g[k][i]:.4f}" for k in keys)
                        + f",{vm.bow_total_g[i]:.4f}\n")
        print(f"\nwrote {csv_out}")


if __name__ == "__main__":
    import sys

    main(
        *(sys.argv[1:2] or ["frozen_2026_11_29"]),
        csv_out=(sys.argv[2] if len(sys.argv) > 2 else None),
        json_out=(sys.argv[3] if len(sys.argv) > 3 else None),
    )
