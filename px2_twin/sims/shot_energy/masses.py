"""BAL-01 moving-mass model.

Two layers:

1. ``load_mass_model``: resolves every mass and inertia of the parts that move
   during the shot, each with value, unit, provenance and source. Inputs come
   from ``moving_masses_v1.json`` (handoff values and estimates, ``assumed``),
   the DesignSpec (limb section) and the CAD snapshot (free length, axle offset).
   When a CAD-01 export exists under ``data/cad_exports/<id>/mass_properties.json``
   the CAD values replace the handoff ones (data change only, no code change). They stay
   ``assumed``: CAD volume x database density, as the export itself labels them.
   ``overrides`` replaces any item, input or derived. Each override must state its own
   provenance and source; one without them is refused, so nothing becomes ``measured``
   by default. A derived item is ``measured`` only if everything it is computed from is,
   the preset and snapshot inputs included (they are ``assumed``).

2. ``virtual_mass``: the quasi-static kinematics of ``draw_force`` turn those
   masses into masses referred to the nock. For a draw rate v = d(draw)/dt,
   the kinetic energy of everything that moves is KE = 1/2 * m_eq(draw) * v^2,
   with m_eq = m_bolt + sum of the bow terms below (both sides):

   - limb_free: the 2 x 2 free limb lengths, distributed, from the elastica shapes;
   - limb_tip_rigid: the straight limb past the free-length end of draw_force, carried
     rigid with the tip (draw_force's convention; the CAD clamp grips only its last part);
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
import numbers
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


def _mesh_xy_load(export_dir: Path, transforms: dict, name: str) -> np.ndarray | None:
    """Vertices (B, xy) of a component's binary STL mesh placed in the CAD Load pose."""
    import struct

    c = transforms.get("components", {}).get(name)
    if not c or not c.get("mesh") or not c.get("Load") or not (export_dir / c["mesh"]).exists():
        return None
    b = (export_dir / c["mesh"]).read_bytes()
    k = struct.unpack("<I", b[80:84])[0]
    tri = np.frombuffer(b[84 : 84 + k * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    v = tri["v"].reshape(-1, 3).astype(float)
    p = v @ np.asarray(c["Load"]["R_rowvec"], float).reshape(3, 3) + np.asarray(c["Load"]["T_mm"], float)
    return p[:, :2]


# CAD component names of the +Y side (groups.json of CAD-01). The -Y side is its mirror image.
CAD_CAM = "A. Cam-1/LeftCam-1"
CAD_TIP_SUBASSEMBLY = "A. Cam-1"
# x axis of this part runs along the straight limb tip, pointing to the limb root (checked against
# the Load limb mesh in docs/ballistics/masses.md section 6)
CAD_TIP_REF_PART = "A. Cam-1/LimbClamp-1"
# parts that grip the limb at the tip (the screws pass beside the limb, in z)
CAD_TIP_GRIP_PREFIXES = ("A. Cam-1/LimbClamp-", "A. Cam-1/ExtLimbClamp-", "A. Cam-1/LimbClampSpacer-")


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
        _apply_cad_tip_limb(items, export_dir, transforms, groups, cad, tip_pt, r[:, 0], r[:, 1], tag)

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


def _apply_cad_tip_limb(
    items: dict[str, Quantity], export_dir: Path, transforms: dict, groups: dict | None, cad: CadSnapshot,
    tip_pt: np.ndarray, t_hat: np.ndarray, n_hat: np.ndarray, tag: str,
) -> None:
    """Where the CAD limb ends and where the clamp grips it, measured along the limb from the
    free-length end of draw_force (tip_pt = axle - axle_offset_local in the tip frame).

    ``limb_tip_rigid_length`` becomes the CAD limb end (so it follows the snapshot's free length);
    ``cad_tip_clamp_grip`` records the span the clamp parts really cover.
    """
    half_t = 0.5 * cad.limb.base_thickness_mm
    ends = []
    for name in (groups or {}).get("limbs_Load", {}).get("members", []):
        xy = _mesh_xy_load(export_dir, transforms, name)
        if xy is None:
            continue
        s, q = (xy - tip_pt) @ t_hat, (xy - tip_pt) @ n_hat
        on_line = (np.abs(q) <= half_t + 0.5) & (s > -1.0)  # the limbs of this side, at the tip
        if on_line.any():
            ends.append(float(s[on_line].max()))
    if not ends:
        return
    limb_end = round(float(np.mean(ends)), 3)
    lo, hi = [], []
    for name in sorted(transforms.get("components", {})):
        if name.startswith(CAD_TIP_GRIP_PREFIXES):
            xy = _mesh_xy_load(export_dir, transforms, name)
            if xy is not None:
                s = (xy - tip_pt) @ t_hat
                lo.append(float(s.min()))
                hi.append(float(s.max()))
    lfree = cad.limb.free_length_mm
    src = (
        f"{tag}: end of the Load limb meshes ({len(ends)} limbs) along the tip tangent, measured from the "
        f"free-length end of draw_force ({lfree} mm free, axle offset {tuple(cad.limb.axle_offset_local)}, snapshot). "
        "draw_force carries this length rigid with the tip; this is its convention, not the clamp grip "
        "(see cad_tip_clamp_grip)."
    )
    items["limb_tip_rigid_length"] = Quantity(value=limb_end, unit="mm", provenance="assumed", source=src)
    if lo:
        g0, g1 = round(min(lo), 3), round(max(hi), 3)
        items["cad_tip_clamp_grip"] = Quantity(
            value={
                "start_mm": g0,
                "end_mm": g1,
                "grip_mm": round(g1 - g0, 3),
                "limb_end_mm": limb_end,
                "limb_not_gripped_mm": round(max(g0, 0.0), 3),
            },
            unit="mm along the limb from the free-length end of draw_force",
            provenance="assumed",
            source=f"{tag}: extent of the LimbClamp, ExtLimbClamp and LimbClampSpacer meshes ({len(lo)} parts) "
            "in the Load pose. Cross-check, not used by the mass model.",
        )


# items computed from the others; an override of one of them takes effect (see load_mass_model)
DERIVED_ITEMS = ("limb_area", "limb_free_mass_per_side", "limb_tip_rigid_mass_per_side", "tip_rest_mass", "cam_I_axle")
DERIVED_UNITS = {
    "limb_area": "mm^2", "limb_free_mass_per_side": "g", "limb_tip_rigid_mass_per_side": "g",
    "tip_rest_mass": "g", "cam_I_axle": "g*mm^2",
}
# Scalars read from the CAD export that the model does not take as inputs: the tip angle is used
# inside _apply_cad to place tip_rest_com_local and the clamp grip before any override is seen, and
# the aluminium mass feeds only the 7075 sensitivity case. An override of either would change the
# number shown and nothing computed from it (audit BAL-01 #3, observation 1), so it is refused like
# the cad_* records. To move the tip-rest CoM, override tip_rest_com_local.
CAD_RECORD_SCALARS = ("tip_angle_cad_load", "tip_rest_aluminium_mass")
PROVENANCES = ("assumed", "simulated", "measured")
OVERRIDE_KEYS = ("value", "provenance", "source", "unit")
# scalar items that may be zero or negative (angles); every other scalar is a mass, a density,
# a length, an area or an inertia and must be > 0
SIGNED_SCALAR_UNITS = ("deg",)

# Inputs of the derived limb items that are not items of the mass file. They count in the
# weakest-label rule: a derived item is `measured` only if everything it is computed from is.
# Both are `assumed` (docs/ballistics/masses.md section 2). To enter a measured 20 mm section
# or a weighed limb, override limb_area / limb_free_mass_per_side directly.
OUTSIDE_SECTION_RULE: Provenance = "assumed"  # DesignSpec width, thickness and section_mode scaling rule
OUTSIDE_FREE_LENGTH: Provenance = "assumed"  # CadSnapshot limb.free_length_mm, draw_force's convention


def _is_number(x: Any) -> bool:
    return isinstance(x, numbers.Real) and not isinstance(x, bool)


def _check_override(k: str, d: Any, ref: Any, unit: str) -> None:
    """Refuse an override that is unlabelled, in another unit, of the wrong shape or not a usable number.

    ref: value of the item being replaced (None for a derived item, which is a scalar); unit: its unit.
    """
    if not isinstance(d, dict) or "value" not in d:
        raise ValueError(f"override of {k!r} needs a 'value'")
    extra = sorted(set(d) - set(OVERRIDE_KEYS))
    if extra:
        raise ValueError(f"override of {k!r} has unknown keys {extra}; allowed: {OVERRIDE_KEYS}")
    if d.get("provenance") not in PROVENANCES:
        raise ValueError(
            f"override of {k!r} must state its provenance, one of {PROVENANCES}; got {d.get('provenance')!r}"
        )
    if not str(d.get("source") or "").strip():
        raise ValueError(f"override of {k!r} must state its source")
    if "unit" in d and d["unit"] != unit:
        raise ValueError(
            f"override of {k!r} is given in unit {d['unit']!r}; the model uses {unit!r} and does not convert. "
            "Convert the value and drop the 'unit' key."
        )
    v = d["value"]
    if isinstance(ref, dict):
        raise ValueError(f"{k!r} is a record read from the CAD export, not an input; it cannot be overridden")
    if isinstance(ref, (list, tuple)):
        if not isinstance(v, (list, tuple)) or not v or not all(_is_number(x) and math.isfinite(x) for x in v):
            raise ValueError(f"override of {k!r} must be a list of finite numbers; got {v!r}")
        if k == "bolt_mass_candidates_gr":
            if not all(x > 0 for x in v):
                raise ValueError(f"override of {k!r} must be > 0; got {v!r}")
        elif len(v) != len(ref):
            raise ValueError(f"override of {k!r} must have {len(ref)} components; got {v!r}")
        return
    if not _is_number(v) or not math.isfinite(v):
        raise ValueError(f"override of {k!r} must be a finite number; got {v!r}")
    if unit not in SIGNED_SCALAR_UNITS and not v > 0:
        raise ValueError(f"override of {k!r} must be > 0 ({unit}); got {v!r}")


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
    overrides: {item: {"value": .., "provenance": "assumed" | "simulated" | "measured", "source": ".."}}.
    Provenance and source are mandatory (ValueError without them): a what-if value must say it is
    one. An unknown item is refused. The value is in the item's own unit (g, g/cm^3, g/m, mm, mm^2,
    g*mm^2; the bolt in g, not grains): there is no conversion. A "unit" key is optional and, if
    given, must equal the item's unit, otherwise the override is refused. Any other key is refused.
    Values must be finite; masses, densities, lengths, areas and inertias must be > 0; a list
    (CoM) must keep its number of components. The ``cad_*`` records read from the export cannot
    be overridden, nor can ``tip_angle_cad_load`` and ``tip_rest_aluminium_mass``
    (CAD_RECORD_SCALARS): the model does not take them as inputs, so an override would change the
    label and nothing else.
    Labels: a derived item is ``measured`` only if every input it is computed from is. The limb
    width scaling (DesignSpec) and the free length (CadSnapshot) are ``assumed`` inputs, so
    ``limb_area`` and ``limb_free_mass_per_side`` stay ``assumed`` whatever the mass-file inputs
    say, until they are overridden directly (a measured 20 mm section, a weighed limb).
    ``cam_mass`` and ``tip_assembly_total`` are separate inputs: overriding ``cam_mass`` alone
    leaves the total where it is, so a heavier cam makes ``tip_rest_mass`` lighter by the same
    amount. Weigh and enter both, or enter ``tip_rest_mass``.
    An override of an input is applied before the derived items
    are computed. An override of a derived item (DERIVED_ITEMS) takes effect as given:
    ``cam_I_axle`` also resets ``cam_radius_of_gyration`` to sqrt(I / cam_mass), and
    ``tip_rest_mass`` resets ``tip_assembly_total`` to cam + rest; overriding both members of
    such a pair with values that disagree is refused. ``bolt_mass_candidates_g`` is a unit
    conversion and cannot be overridden (override ``bolt_mass_candidates_gr``).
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

    ov: dict[str, dict] = dict(overrides or {})
    for k, d in ov.items():
        if k == "bolt_mass_candidates_g":
            raise ValueError("override bolt_mass_candidates_gr; bolt_mass_candidates_g is its unit conversion")
        if k not in items and k not in DERIVED_ITEMS:
            raise ValueError(f"override of unknown item {k!r}")
        if k in CAD_RECORD_SCALARS:
            raise ValueError(
                f"{k!r} is a record read from the CAD export, not an input of the model; it cannot be overridden"
                + (" (override tip_rest_com_local to move the tip-rest CoM)" if k == "tip_angle_cad_load" else "")
            )
        if k in DERIVED_ITEMS:
            _check_override(k, d, None, DERIVED_UNITS[k])
        else:
            _check_override(k, d, items[k].value, items[k].unit)

    def overridden(k: str, unit: str) -> Quantity:
        d = ov[k]  # checked above: the unit, if stated, is the item's own
        return Quantity(value=d["value"], unit=unit, provenance=d["provenance"], source=d["source"])

    for k in ov:
        if k not in DERIVED_ITEMS:
            items[k] = overridden(k, items[k].unit)

    def worst(*keys: str, outside: tuple[Provenance, ...] = ()) -> Provenance:
        order = {"assumed": 0, "simulated": 1, "measured": 2}
        return min((*(items[k].provenance for k in keys), *outside), key=lambda p: order[p])

    def derive(
        k: str, value: float, unit: str, inputs: tuple[str, ...], source: str, outside: tuple[Provenance, ...] = ()
    ) -> float:
        """Set a derived item, or the override given for it. Returns the value in force.

        inputs: items it is computed from; outside: labels of its inputs that are not items
        (DesignSpec, CadSnapshot). The label is the weakest of all of them.
        """
        if k in ov:
            items[k] = overridden(k, unit)
        else:
            items[k] = Quantity(value=value, unit=unit, provenance=worst(*inputs, outside=outside), source=source)
        return float(items[k].value)

    def agree(x: float, y: float) -> bool:
        return math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-9)

    # ---- derived per-side quantities (provenance = weakest input)
    ls = design.limbs_strings
    n = ls.limbs_per_cam
    area = derive(
        "limb_area", _limb_area_mm2(design, float(items["limb_area_25mm_stadium"].value)), "mm^2",
        ("limb_area_25mm_stadium",),
        f"{ls.limb_width_mm} x {ls.limb_thickness_mm} mm, section_mode {ls.section_mode} (DesignSpec)",
        outside=(OUTSIDE_SECTION_RULE,),
    )
    rho = float(items["limb_density"].value) * 1e-3  # g/mm^3
    lam = rho * area  # g/mm per limb
    lfree = cad.limb.free_length_mm
    lrigid = float(items["limb_tip_rigid_length"].value)
    derive(
        "limb_free_mass_per_side", n * lam * lfree, "g", ("limb_density", "limb_area"),
        f"{n} limbs x {lfree} mm free length (CAD snapshot) x {area:.1f} mm^2 x density",
        outside=(OUTSIDE_FREE_LENGTH,),
    )
    derive(
        "limb_tip_rigid_mass_per_side", n * lam * lrigid, "g", ("limb_density", "limb_area", "limb_tip_rigid_length"),
        f"{n} limbs x {lrigid} mm straight past the free-length end x {area:.1f} mm^2 x density",
    )

    m_cam = float(items["cam_mass"].value)
    if "tip_rest_mass" in ov:
        m_rest = float(ov["tip_rest_mass"]["value"])
        if "tip_assembly_total" in ov and not agree(float(items["tip_assembly_total"].value), m_cam + m_rest):
            raise ValueError(
                f"overrides disagree: tip_assembly_total {items['tip_assembly_total'].value} g against "
                f"cam_mass + tip_rest_mass = {m_cam + m_rest} g"
            )
        items["tip_rest_mass"] = overridden("tip_rest_mass", "g")
        if "tip_assembly_total" not in ov:
            items["tip_assembly_total"] = Quantity(
                value=m_cam + m_rest, unit="g", provenance=worst("cam_mass", "tip_rest_mass"),
                source="cam_mass + tip_rest_mass (tip_rest_mass given by an override)",
            )
    m_tip = float(items["tip_assembly_total"].value)
    if m_cam >= m_tip:
        raise ValueError(f"cam mass {m_cam} g >= tip assembly {m_tip} g")
    derive(
        "tip_rest_mass", m_tip - m_cam, "g", ("tip_assembly_total", "cam_mass"),
        "tip_assembly_total - cam_mass (clamps, spacers, axle pin, fasteners)",
    )

    if "cam_I_axle" in ov:
        i_ax = float(ov["cam_I_axle"]["value"])
        k_new = math.sqrt(i_ax / m_cam)
        if "cam_radius_of_gyration" in ov and not agree(float(items["cam_radius_of_gyration"].value), k_new):
            raise ValueError(
                f"overrides disagree: cam_radius_of_gyration {items['cam_radius_of_gyration'].value} mm against "
                f"sqrt(cam_I_axle / cam_mass) = {k_new} mm"
            )
        items["cam_I_axle"] = overridden("cam_I_axle", "g*mm^2")
        if "cam_radius_of_gyration" not in ov:
            items["cam_radius_of_gyration"] = Quantity(
                value=k_new, unit="mm", provenance=worst("cam_I_axle", "cam_mass"),
                source="sqrt(cam_I_axle / cam_mass) (cam_I_axle given by an override)",
            )
    k_cam = float(items["cam_radius_of_gyration"].value)
    i_axle = derive(
        "cam_I_axle", m_cam * k_cam**2, "g*mm^2", ("cam_mass", "cam_radius_of_gyration"),
        "cam_mass x cam_radius_of_gyration^2, about the axle (+Z)",
    )
    c_cam = np.asarray(items["cam_com_local"].value, float)
    if i_axle < m_cam * float(c_cam @ c_cam):
        raise ValueError(
            f"cam inertia about the axle {i_axle} g*mm^2 is below cam_mass x |cam_com_local|^2 = "
            f"{m_cam * float(c_cam @ c_cam)}: the inertia about the CoM would be negative"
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


DERIV_WINDOW_MM = 2.0  # half-width of the derivative window, mm of draw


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
    half: int | None = None,
    sides: int = 2,
    window_mm: float = DERIV_WINDOW_MM,
) -> VirtualMass:
    """Bow masses referred to the nock along the draw, from draw_force kinematics.

    draw_out: DrawForceOutput (or its model_dump()). Uses the solved points only
    (first point a few mm behind brace); the brace limit of the limb and cam terms is 0
    because string length changes to second order there.

    The derivative window is ``window_mm`` of draw on each side, whatever the draw step of
    draw_force (half = window_mm / step samples, at least 2). ``half`` forces a sample count.
    limb_xy is rounded to 0.01 mm by draw_force; a window much shorter than 2 mm lets that
    rounding into the limb term (see docs/ballistics/masses.md section 3).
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
    if half is None:
        half = max(2, int(round(window_mm / float(np.median(np.diff(d))))))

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

    # limb_tip_rigid: straight limb past the free-length end, rigid, CoM at (Lc/2, 0) in the tip frame
    lc = float(mm.v("limb_tip_rigid_length"))
    m_lc = float(mm.v("limb_tip_rigid_mass_per_side"))
    terms["limb_tip_rigid"] = sides * rigid_ke_coeff(m_lc, m_lc * lc**2 / 12.0, g(body_point((lc / 2.0, 0.0))), w_tip)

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
        "limb_tip_rigid": sides * float(mm.v("limb_tip_rigid_mass_per_side")),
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
    ("tip rest CoM 3 mm toward the limb root", lambda m: {"tip_rest_com_local": [m.v("tip_rest_com_local")[0] - 3.0, m.v("tip_rest_com_local")[1]]}),
    ("tip rest CoM 3 mm outboard", lambda m: {"tip_rest_com_local": [m.v("tip_rest_com_local")[0], m.v("tip_rest_com_local")[1] + 3.0]}),
    ("tip rest radius of gyration -30 %", lambda m: {"tip_rest_radius_of_gyration": 0.7 * m.v("tip_rest_radius_of_gyration")}),
    ("tip rest radius of gyration +30 %", lambda m: {"tip_rest_radius_of_gyration": 1.3 * m.v("tip_rest_radius_of_gyration")}),
    ("strings 4.0 g/m", lambda m: {"string_primary_linear_density": 4.0, "string_secondary_linear_density": 4.0}),
    ("strings 6.9 g/m (solid, as in the CAD)", lambda m: {"string_primary_linear_density": 6.9, "string_secondary_linear_density": 6.9}),
    ("limb section 94.6 mm2 (stadium, both edges rounded)", lambda m: {"limb_area": 94.63}),
    ("limb section 100 mm2 (rectangle, ripped on both edges)", lambda m: {"limb_area": 100.0}),
    (
        "tip clamps 5 mm narrower, for the 20 mm limbs of the preset (CoM kept)",
        lambda m: {"tip_assembly_total": m.v("tip_assembly_total") - CLAMP_NARROWING_G},
    ),
]

# The CAD tip clamps are drawn for 25 mm limbs (limb z 30.00..55.00, LimbClamp z 27.88..62.50 in
# CAD-01); the preset limbs are 20 mm. If each LimbClamp (8.506 g, 34.62 mm in z) is shortened by
# the same 5 mm at constant section, the tip loses this much per side. Upper bound, assumed: the
# CAD has no 20 mm clamp, and pin, screws and spacers are left as drawn.
CLAMP_NARROWING_G = 2 * 8.506 * 5.0 / 34.62

# Limb length the CAD tip clamp leaves free beyond draw_force's free-length end (30 mm in CAD-01).
# Fallback for a model without a CAD export; with one, the value comes from cad_tip_clamp_grip.
CAD_GRIP_START_MM = 30.0
GRIP_CASE_LABEL = "limb free up to the CAD clamp grip (draw_force rerun)"


def cad_grip_variant(cad: CadSnapshot, mm: MassModel) -> tuple[CadSnapshot, float]:
    """Snapshot with the limb free up to where the CAD clamp really grips it, and the rigid length left.

    draw_force carries the straight limb past its free-length end rigid with the tip. In the CAD
    the clamp covers only the last part of that length, so the limb is free for longer: the free
    length grows by the ungripped length and the axle offset shrinks by the same amount.
    """
    shift = float(mm.v("cad_tip_clamp_grip")["limb_not_gripped_mm"]) if "cad_tip_clamp_grip" in mm.items else CAD_GRIP_START_MM
    off = cad.limb.axle_offset_local
    limb = cad.limb.model_copy(
        update={"free_length_mm": cad.limb.free_length_mm + shift, "axle_offset_local": (off[0] - shift, off[1])}
    )
    return cad.model_copy(update={"limb": limb}), float(mm.v("limb_tip_rigid_length")) - shift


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


def grip_case(
    design: DesignSpec, cad: CadSnapshot, draws: tuple[float, ...], cad_export: Path | str | None = "auto"
) -> dict[str, Any]:
    """Bow virtual mass with the limb free up to the CAD clamp grip: draw_force is rerun on the
    modified snapshot, because moving the grip changes the kinematics and not only a mass.

    ``draws`` are draw lengths of the nominal model; the last one is replaced by the variant's own
    full draw (its stroke differs by a fraction of a mm).
    """
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    base_mm = load_mass_model(design, cad, cad_export=cad_export)
    cad2, rigid = cad_grip_variant(cad, base_mm)
    out2, _ = DRAW.run(design, cad2, {})
    ov = {"limb_tip_rigid_length": {"value": rigid, "provenance": "assumed", "source": f"sensitivity: {GRIP_CASE_LABEL}"}}
    mm2 = load_mass_model(design, cad2, cad_export=cad_export, overrides=ov)
    vm = virtual_mass(out2, mm2, design.limbs_strings.secondary_post_B, cad2.limb.free_length_mm, cad2.hook_pin_y_B)
    return {
        "case": GRIP_CASE_LABEL,
        "provenance": "simulated (draw_force rerun on a snapshot modified for this case) on assumed masses",
        "values": [_at(vm, x) for x in draws[:-1]] + [vm.bow_total_g[-1]],
        "free_length_mm": cad2.limb.free_length_mm,
        "rigid_length_mm": rigid,
        "rigid_length_from_cad_mm": float(load_mass_model(design, cad2, cad_export=cad_export).v("limb_tip_rigid_length")),
        "terms_full_draw_g": {k: v[-1] for k, v in vm.terms_g.items()},
        "peak_hook_N": float(out2.peak_hook_N),
        "peak_strain_pct": float(out2.peak_strain_pct),
        "stroke_mm": float(out2.stroke_mm),
    }


def draw_force_convergence(design: DesignSpec, cad: CadSnapshot) -> list[dict[str, Any]]:
    """Bow virtual mass with the draw_force draw step halved twice and its elastica steps doubled twice."""
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    rows = []
    mm = load_mass_model(design, cad)
    for step, rk in ((0.5, 60), (0.25, 120), (0.125, 240)):
        d2 = design.model_copy(
            update={"solver": design.solver.model_copy(update={"draw_step_mm": step, "elastica_rk4_steps": rk})}
        )
        out, _ = DRAW.run(d2, cad, {})
        vm = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
        rows.append(
            {"draw_step_mm": step, "elastica_rk4_steps": rk, "half": vm.deriv_half_window,
             "full": vm.bow_total_g[-1], "at_50": _at(vm, 50.0),
             "at_100": _at(vm, 100.0), "limb_free_full": vm.terms_g["limb_free"][-1]}
        )
    return rows


def main(
    preset: str = "frozen_2026_11_29", csv_out: str | None = None, json_out: str | None = None,
    draw_convergence: bool = False,
) -> None:
    """Print the tables used in docs/ballistics/masses.md; optionally write the virtual-mass CSV.

    draw_convergence (argument ``--draw-convergence``): also rerun draw_force at half and quarter
    step (about 1 min more).
    """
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

    print("\nConvergence (derivative half-window 2 / 4 / 8 samples = 1 / 2 / 4 mm), bow total at full draw and at 50 mm:")
    for h in (2, 4, 8):
        vmh = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B, half=h)
        print(f"  half={h}: {_at(vmh, out.stroke_mm):.3f} g, {_at(vmh, 50.0):.3f} g")

    sd = (50.0, 100.0, out.stroke_mm)
    print("\n| case | " + " | ".join(f"m_eq at {x:.1f} mm (g)" for x in sd) + " | change at full draw |")
    print("|---" * (len(sd) + 2) + "|")
    rows = sensitivity(design, cad, out, sd)
    nom = rows[0]["values"][-1]
    gc = grip_case(design, cad, sd)
    for r in rows + [gc]:
        print(f"| {r['case']} | " + " | ".join(f"{v:.2f}" for v in r["values"]) + f" | {100 * (r['values'][-1] / nom - 1):+.1f} % |")
    if "cad_tip_clamp_grip" in mm.items:
        print("\nCAD tip clamp grip along the limb from the free-length end (mm):", mm.v("cad_tip_clamp_grip"))
    print(
        f"Grip case: free length {gc['free_length_mm']:.1f} mm, rigid {gc['rigid_length_mm']:.2f} mm "
        f"(read back from the CAD meshes: {gc['rigid_length_from_cad_mm']:.2f}); draw_force gives "
        f"{gc['peak_hook_N']:.1f} N, {gc['peak_strain_pct']:.3f} % strain, stroke {gc['stroke_mm']:.2f} mm "
        f"(nominal {out.peak_hook_N:.1f} N, {out.peak_strain_pct:.3f} %, {out.stroke_mm:.2f} mm)"
    )
    print("  terms at full draw (g):", {k: round(v, 2) for k, v in gc["terms_full_draw_g"].items()})

    if draw_convergence:
        print("\nConvergence of draw_force (draw step mm / elastica steps): bow total at full draw, 100 mm, 50 mm; limb_free at full draw")
        for r in draw_force_convergence(design, cad):
            print(
                f"  {r['draw_step_mm']} / {r['elastica_rk4_steps']} (window +-{r['half']} samples): {r['full']:.3f} g, {r['at_100']:.3f} g, "
                f"{r['at_50']:.3f} g; limb_free {r['limb_free_full']:.3f} g"
            )

    if json_out:
        payload = {
            "schema": "px2.moving_masses_resolved/1",
            "preset": preset,
            "cad_export": Path(mm.cad_export).name if mm.cad_export else None,
            "frame": "B (mm, g, g*mm^2); per side unless stated; plan-view rotations about +Z",
            "generator": "python -m px2_twin.sims.shot_energy.masses <preset> <csv> <json>",
            "cad_grip_case": gc,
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

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(
        *(args[0:1] or ["frozen_2026_11_29"]),
        csv_out=(args[1] if len(args) > 1 else None),
        json_out=(args[2] if len(args) > 2 else None),
        draw_convergence="--draw-convergence" in sys.argv,
    )
