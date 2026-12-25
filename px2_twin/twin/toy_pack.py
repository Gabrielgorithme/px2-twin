"""TOY-TAB: the toy pack, the tables Play mode runs on, baked from a build's own sims with a measured T-grid error.

Play mode (docs/twin/TOY_PLAN.md section 0) moves ONE coordinate per hand-held part and looks everything else up in
uniform tables (index = (x - x0) * inv, linear). This module bakes those tables on the server, measures their
interpolation error against an independent solve of the sims, refuses to serve a column over its bound, and caches
the pack beside the build cache. Parts: ``cocking`` (TOY-TAB), ``lever`` (TOY-LEVER-REF, baked by
px2_twin.sims.toy_dynamics.lever_model). TOY-LATCH-TAB, TOY-TRIG-REF and TOY-SHOT-REF add
``latch``, ``trigger``, ``shot`` with the same format: register a baker in ``BAKERS``.

Pack format (JSON)::

    {manifest: {build, build_hash, part, toy_pack_version, sim_versions, created, bake_s, lever: {...}, t_grid, ...},
     tables: {name: {x: {name, unit, values}, columns: {col: {unit, kind, provenance, source, values[, shape]}},
                     interp: "linear", valid: [lo, hi], error: {col: {bound, measured, unit, against, at_x}}}}}

``x.values`` are uniform and ascending. A scalar column has one value per node; a shape column (``shape`` [n, 2])
has n*2 numbers per node, (x0, y0, x1, y1, ...). Every column carries unit, provenance ("simulated" plus its basis),
the source sim with its version.

T-grid (TOY_PLAN; may be tightened, never loosened): the table against its sim between table points, at most 0.1 %
of the quantity's peak over the stroke, floors 0.02 mm, 0.02 deg, 0.1 N. "Peak" is max |value| for a load, an energy,
a stress or a strain, and the excursion (max - min over the table) for a position or an angle (a coordinate's size
depends on where the origin is; its travel does not). Shapes: the largest point distance against the shape's largest
point excursion. Measured at the midpoints between nodes (the farthest points from the table's own nodes), against
solves of the sims AT those midpoints.

The cocking part (string on the carriage hooks, TOY-TAB spec):
- table ``hooks``: rear-pin x from the rear stop to the catch (draw 0 = brace). Bow state from draw_force solved with
  the string on the hook holder (``points_seat`` = ``hook_seat`` = the build's hook-held seat), exactly at every node
  and every check point (``solve_at_string_x`` probes; the brace gap and the over-travel are solved at the node
  spacing like the rest). Carriage statics in three friction senses from
  ``carriage_statics.return_stroke.solve_point_sense`` with the string force of the same solve.
- table ``stow``: rear-pin x from the catch to stowed. No string load: the bow state is draw_force's brace, the
  carriage pose is stow_kinematics' equations solved at each node (``stow_pose``, checked against every
  stow_kinematics sample to 1e-9), carriage statics with F = 0.
The two tables share the catch node: stowed to rear stop without a gap.
- ``handover_bow`` (beside ``tables``; BOW-JUMP): the bow's pose while teeth and nut share the string, solved on the hooks
  table's seat (px2_twin.twin.handover_bow); its ``table`` is null on a build whose two force tables do not meet.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np

TOY_PACK_VERSION = "1.0.0"
PARTS = ("cocking", "lever")
T_GRID_REL = 1e-3
T_GRID_FLOORS = {"mm": 0.02, "deg": 0.02, "N": 0.1}
H_HOOKS_MM = 0.5     # node spacing on rear-pin x, hooks table (bound check below decides whether it is fine enough)
H_STOW_MM = 0.25     # node spacing on rear-pin x, stow table (the tilt kink at the top of the curve)
N_STRING_ARC = 6     # the timeline's seat arc (cycle_adapters._draw_state): 6 steps, 7 points


class ToyPackRefused(RuntimeError):
    """A column misses its T-grid bound (or could not be measured): the pack is not served."""


# ---------------------------------------------------------------------------------------------------------------
# lever closure and stow pose (the equations of carriage_statics and stow_kinematics, one rear-pin x at a time)

def lever_joint(lever: dict[str, Any], q: tuple[float, float]) -> tuple[float, float]:
    """The manifest's closure: crank tip J on the circle (pivot, crank) at midarm length from the carriage point q,
    branch below the slot line (smallest z). The same arithmetic as carriage_statics.sim._lever_joint."""
    px, pz = lever["pivot_B"]
    r, L = lever["crank_mm"], lever["midarm_mm"]
    dx, dz = q[0] - px, q[1] - pz
    d = math.hypot(dx, dz)
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    ex, ez = dx / d, dz / d
    nx, nz = -ez, ex
    c1 = (px + a * ex + h * nx, pz + a * ez + h * nz)
    c2 = (px + a * ex - h * nx, pz + a * ez - h * nz)
    return c1 if c1[1] < c2[1] else c2


def lever_angle_deg(lever: dict[str, Any], j: tuple[float, float]) -> float:
    px, pz = lever["pivot_B"]
    return abs(math.degrees(math.atan2(j[1] - pz, j[0] - px)))


def lever_closure(lever: dict[str, Any], xR: float) -> dict[str, float]:
    """Rear-pin x on the straight slots (carriage upright) -> lever joint and angle."""
    q = (xR + lever["qx_mm"], lever["zR_mm"] + lever["qz_mm"])
    j = lever_joint(lever, q)
    return {"J": j, "lever_deg": lever_angle_deg(lever, j)}


def lever_manifest(design, angles: dict[str, float]) -> dict[str, Any]:
    lv, cg = design.lever, design.carriage
    m = {"pivot_B": [float(lv.pivot_B[0]), float(lv.pivot_B[1])], "crank_mm": float(lv.crank_radius_mm),
         "midarm_mm": float(lv.midarm_length_mm), "grip_radius_mm": float(lv.grip_radius_mm),
         "qx_mm": float(cg.qx), "qz_mm": float(cg.qz), "zR_mm": float(cg.zR), "hx_mm": float(cg.hx),
         "branch": "crank tip below the slot line (smaller z of the two circle intersections)",
         "closure": ("q = (xR + qx, zR + qz) on the straight slots; d = |q - pivot|; a = (crank^2 - midarm^2 + d^2) / "
                     "(2 d); h = sqrt(crank^2 - a^2); J = pivot + a e +- h n (e = (q - pivot)/d, n = (-e_z, e_x)), "
                     "the one with the smaller z; lever angle = |atan2(J_z - pivot_z, J_x - pivot_x)|; string x = "
                     "xR + hx; draw = x_catch - xR. Stow range: q from the tilted carriage (table stow, columns "
                     "lever_joint_xz)"),
         "source": "design.lever, design.carriage (carriage_statics.sim._lever_joint)", "provenance": "assumed"}
    m.update(angles)
    return m


def _stow_geom(design, brace_x: float) -> dict[str, float]:
    cg, sw = design.carriage, design.stow
    x_catch = brace_x - cg.hx
    dz = cg.zF - cg.zR
    pitch = math.hypot(cg.dx, dz)
    xt = x_catch + cg.dx if sw.arc_centre_x_B is None else float(sw.arc_centre_x_B)
    arc_c = (xt, cg.zF - sw.Rc_mm)
    run_mm = (xt - cg.dx) - x_catch if sw.arc_centre_x_B is not None else 0.0
    return dict(x_catch=x_catch, dz=dz, pitch=pitch, xt=xt, acx=arc_c[0], acz=arc_c[1], run_mm=run_mm,
                Rc=float(sw.Rc_mm), arc_rad=math.radians(sw.arc_deg))


def _stow_arc(design, g: dict[str, float], ph: float) -> tuple[float, float, float, float]:
    cg = design.carriage
    d1x = g["acx"] + g["Rc"] * math.sin(ph)
    d1z = g["acz"] + g["Rc"] * math.cos(ph)
    h = d1z - cg.zR
    d2x = d1x - math.sqrt(g["pitch"] * g["pitch"] - h * h)
    th = math.atan2(h, d1x - d2x) - math.atan2(g["dz"], cg.dx)
    return d1x, d1z, d2x, th


def stow_pose(design, g: dict[str, float], xR: float) -> dict[str, Any]:
    """stow_kinematics' carriage pose at rear-pin x xR (catch .. stowed): straight run upright, then the front pin on
    the stow arc, solved for the arc angle whose rear pin is at xR (bisection to machine precision)."""
    from px2_twin.core.frames import c_to_b
    from px2_twin.sims.stow_kinematics.sim import _lever_joint as stow_joint

    cg, lv = design.carriage, design.lever
    if xR <= g["x_catch"] + g["run_mm"]:
        d2x, d1x, d1z, th = xR, xR + cg.dx, cg.zF, 0.0
    else:
        lo, hi = 0.0, g["arc_rad"]
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if _stow_arc(design, g, mid)[2] < xR:
                lo = mid
            else:
                hi = mid
            if hi - lo < 1e-16:
                break
        d1x, d1z, _, th = _stow_arc(design, g, 0.5 * (lo + hi))
        d2x = xR
    closer = c_to_b(cg.closer_rod_C, d2x, cg.zR, th)
    seat = c_to_b((cg.hx, cg.zs - cg.zR), d2x, cg.zR, th)
    q = c_to_b((cg.qx, cg.qz), d2x, cg.zR, th)
    j, _ = stow_joint(lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, (float(q[0]), float(q[1])))
    return dict(tilt_deg=math.degrees(th), front_pin=(float(d1x), float(d1z)),
                closer_rod=(float(closer[0]), float(closer[1])), string_seat=(float(seat[0]), float(seat[1])),
                lever_joint=(float(j[0]), float(j[1])),
                lever_deg=abs(math.degrees(math.atan2(j[1] - lv.pivot_B[1], j[0] - lv.pivot_B[0]))))


def upright_pose(design, xR: float) -> dict[str, Any]:
    """The same pose columns on the straight slots (carriage upright, the hooks table)."""
    from px2_twin.sims.carriage_statics.sim import _lever_joint as cs_joint

    cg, lv = design.carriage, design.lever
    q = np.array([xR + cg.qx, cg.zR + cg.qz], dtype=float)
    j, _, _ = cs_joint(np.array(lv.pivot_B, dtype=float), lv.crank_radius_mm, lv.midarm_length_mm, q)
    return dict(tilt_deg=0.0, front_pin=(xR + cg.dx, float(cg.zF)), closer_rod=(xR + cg.closer_rod_C[0],
                cg.zR + cg.closer_rod_C[1]), string_seat=(xR + cg.hx, float(cg.zs)),
                lever_joint=(float(j[0]), float(j[1])),
                lever_deg=abs(math.degrees(math.atan2(j[1] - lv.pivot_B[1], j[0] - lv.pivot_B[0]))))


# ---------------------------------------------------------------------------------------------------------------
# columns

def _col(unit: str, kind: str, source: str, basis: str, shape: list[int] | None = None) -> dict[str, Any]:
    c = {"unit": unit, "kind": kind, "provenance": "simulated", "basis": basis, "source": source}
    if shape is not None:
        c["shape"] = shape
    return c


def _bow_columns(df_src: str) -> dict[str, dict[str, Any]]:
    b = "draw_force solved with the string on the carriage hooks (hook-held seat) at each node"
    return {
        "string_force_N": _col("N", "load", df_src, b),
        "Tp_N": _col("N", "load", df_src, b),
        "Ts_N": _col("N", "load", df_src, b),
        "axle_load_x_N": _col("N", "load", df_src, b + "; strings on the axle = load on the limb tips (quasi-static)"),
        "axle_load_y_N": _col("N", "load", df_src, b + "; strings on the axle = load on the limb tips (quasi-static)"),
        "clamp_axial_N": _col("N", "load", df_src, b + "; compression carried by the limbs of one cam at the clamp"),
        "limb_sigma_MPa": _col("MPa", "load", df_src, b),
        "limb_strain_pct": _col("%", "load", df_src, b + "; bending only"),
        "limb_strain_total_pct": _col("%", "load", df_src, b + "; bending + membrane"),
        "limb_energy_J": _col("J", "load", df_src, b + "; stored in the limbs"),
        "cam_phi_deg": _col("deg", "pose", df_src, b),
        "limb_tip_deg": _col("deg", "pose", df_src, b),
        "axle_x_mm": _col("mm", "pose", df_src, b),
        "axle_y_mm": _col("mm", "pose", df_src, b),
        "limb_left_xy": _col("mm", "shape", df_src, b + "; left limb centreline in plan, 31 points (36 on a crown root: its 5 root-segment points first). The 4 limbs: "
                             "this shape at each of cad.limb.z_centres_B, right side mirrored y -> -y (symmetry "
                             "assumed, as the timeline)", [31, 2]),
        "primary_tangent_xy": _col("mm", "shape", df_src, b, [1, 2]),
        "secondary_tangent_xy": _col("mm", "shape", df_src, b, [1, 2]),
        "string_primary_left_xy": _col("mm", "shape", df_src, b + "; built as the timeline draws it on the seat "
                                       "(cycle_adapters._draw_state): centre run at the string x, a 6-step arc of the "
                                       "seat radius, the leg to the cam tangent point; 9 points at every draw (fixed "
                                       "count, no resampling); cam wrap not drawn", [9, 2]),
        "cable_secondary_left_xy": _col("mm", "shape", df_src, b + "; cable post to the cam tangent point", [2, 2]),
    }


def _pose_columns(src: str, basis: str) -> dict[str, dict[str, Any]]:
    return {
        "carriage_tilt_deg": _col("deg", "pose", src, basis),
        "front_pin_xz": _col("mm", "shape", src, basis, [1, 2]),
        "closer_rod_xz": _col("mm", "shape", src, basis, [1, 2]),
        "string_seat_xz": _col("mm", "shape", src, basis, [1, 2]),
        "lever_joint_xz": _col("mm", "shape", src, basis, [1, 2]),
        "lever_deg": _col("deg", "pose", src, basis),
    }


def _statics_columns(src: str) -> dict[str, dict[str, Any]]:
    out = {}
    for sense, what in (("pull", "friction against rearward motion (the cocking pull; = carriage_statics)"),
                        ("return", "friction against forward motion (the lever coming back)"),
                        ("frictionless", "mu = 0 (stored-energy part)")):
        b = f"carriage_statics 3x3 statics, {what}, string force of the same draw_force solve"
        out.update({
            f"{sense}_C_N": _col("N", "load", src, b + "; midarm compression"),
            f"{sense}_N1_N": _col("N", "load", src, b + "; front pin normal force"),
            f"{sense}_N2_N": _col("N", "load", src, b + "; rear pin normal force"),
            f"{sense}_hand_N": _col("N", "load", src, b + "; signed hand force at the grip (+ = the pulling hand's "
                                                         "sense)"),
            f"{sense}_tau_Nmm": _col("N*mm", "load", src, b + "; signed lever torque about the pivot"),
        })
    return out


def _string_polyline(sx: float, ky: float, kr: float, up: tuple[float, float], pt: tuple[float, float]) -> list:
    un = math.hypot(up[0], up[1]) or 1.0
    a_end = math.atan2(-up[0] / un, up[1] / un)
    if a_end < 0.0:  # a near-straight string sits at the +-pi cut: the wrap is the short way round from pi
        a_end += 2.0 * math.pi
    pts = [(sx, 0.0)]
    for i in range(N_STRING_ARC + 1):
        a = math.pi + (a_end - math.pi) * i / N_STRING_ARC
        pts.append((sx + kr + kr * math.cos(a), ky + kr * math.sin(a)))
    pts.append((float(pt[0]), float(pt[1])))
    return pts


def _bow_row(d: dict[str, Any], sx: float, seat: tuple[float, float], post: tuple[float, float]) -> dict[str, Any]:
    pt = d["primary_tangent_xy"]
    up = d.get("u_primary")
    if up is None:  # the brace: string straight, tangent point -> nock line (u_primary's sense)
        up = (sx - pt[0], 0.0 - pt[1])
    st = d["secondary_tangent_xy"]
    return {
        "string_force_N": d.get("hook_N", 0.0), "Tp_N": d["Tp_N"], "Ts_N": d["Ts_N"],
        "axle_load_x_N": d["Fx_N"], "axle_load_y_N": d["Fy_N"], "clamp_axial_N": d.get("axial_clamp_N"),
        "limb_sigma_MPa": d["sigma_MPa"], "limb_strain_pct": d["strain_pct"],
        "limb_strain_total_pct": d.get("strain_total_pct"), "limb_energy_J": d["U_J"], "cam_phi_deg": d["phi_deg"],
        "limb_tip_deg": d["tip_deg"], "axle_x_mm": d["axle_xy"][0], "axle_y_mm": d["axle_xy"][1],
        "limb_left_xy": [v for p in d["limb_xy"] for v in p],
        "primary_tangent_xy": [pt[0], pt[1]], "secondary_tangent_xy": [st[0], st[1]],
        "string_primary_left_xy": [v for p in _string_polyline(sx, seat[0], seat[1], up, pt) for v in p],
        "cable_secondary_left_xy": [post[0], post[1], st[0], st[1]],
    }


def _pose_row(p: dict[str, Any]) -> dict[str, Any]:
    return {"carriage_tilt_deg": p["tilt_deg"], "front_pin_xz": list(p["front_pin"]),
            "closer_rod_xz": list(p["closer_rod"]), "string_seat_xz": list(p["string_seat"]),
            "lever_joint_xz": list(p["lever_joint"]), "lever_deg": p["lever_deg"]}


def _statics_row(design, xR: float, F: float) -> dict[str, Any]:
    from px2_twin.sims.carriage_statics.return_stroke import SENSES, solve_point_sense

    row: dict[str, Any] = {}
    for name, s in SENSES.items():
        r = solve_point_sense(design, xR, F, s)
        if not r["converged"]:
            raise ToyPackRefused(f"carriage statics ({name}) did not converge at rear pin x {xR:.4f} (F {F:.3f} N)")
        row.update({f"{name}_C_N": r["C"], f"{name}_N1_N": r["N1"], f"{name}_N2_N": r["N2"],
                    f"{name}_hand_N": r["hand_signed_N"], f"{name}_tau_Nmm": r["tau_Nmm"]})
    return row


# ---------------------------------------------------------------------------------------------------------------
# tables, interpolation, error

def interp_column(xs: np.ndarray, vals: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Linear look-up on a uniform ascending axis, as the browser does it: i = floor((x - x0) * inv), clamped."""
    x0, inv = float(xs[0]), (len(xs) - 1) / float(xs[-1] - xs[0])
    t = (np.asarray(x, dtype=float) - x0) * inv
    i = np.clip(np.floor(t).astype(int), 0, len(xs) - 2)
    f = (t - i)[:, None] if vals.ndim == 2 else (t - i)
    return vals[i] * (1.0 - f) + vals[i + 1] * f


def _peak(meta: dict[str, Any], v: np.ndarray) -> float:
    if meta["kind"] == "load":
        return float(np.max(np.abs(v)))
    if meta["kind"] == "pose":
        return float(np.max(v) - np.min(v))
    pts = v.reshape(v.shape[0], -1, 2)
    exc = np.max(pts, axis=0) - np.min(pts, axis=0)          # per point, per coordinate
    return float(np.max(np.hypot(exc[:, 0], exc[:, 1])))


def bound_of(meta: dict[str, Any], v: np.ndarray) -> float:
    return max(T_GRID_REL * _peak(meta, v), T_GRID_FLOORS.get(meta["unit"], 0.0))


def _err(meta: dict[str, Any], a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if meta["kind"] == "shape":
        d = (a - b).reshape(a.shape[0], -1, 2)
        return np.max(np.hypot(d[..., 0], d[..., 1]), axis=1)
    return np.abs(a - b)


def make_table(x_name: str, xs: np.ndarray, cols: dict[str, dict[str, Any]], rows: list[dict[str, Any]],
               check_x: np.ndarray, check_rows: list[dict[str, Any]], against: str) -> dict[str, Any]:
    """A table from node rows, with its error measured at check_x against check_rows (independent solves)."""
    tab = {"x": {"name": x_name, "unit": "mm", "values": [float(v) for v in xs]}, "columns": {}, "interp": "linear",
           "valid": [float(xs[0]), float(xs[-1])], "error": {}}
    for name, meta in cols.items():
        v = np.array([r[name] for r in rows], dtype=float)
        ref = np.array([r[name] for r in check_rows], dtype=float)
        got = interp_column(xs, v, check_x)
        e = _err(meta, got, ref)
        k = int(np.argmax(e)) if len(e) else 0
        if "shape" in meta and v.ndim == 2:  # LIMB-TWIN: a crown root adds its 5 root points before the 31 free ones
            meta = {**meta, "shape": [v.shape[1] // meta["shape"][1], meta["shape"][1]]}
        tab["columns"][name] = {**meta, "values": v.tolist()}
        tab["error"][name] = {"bound": bound_of(meta, v), "measured": float(e[k]) if len(e) else None,
                              "unit": meta["unit"], "at_x": float(check_x[k]) if len(e) else None,
                              "against": against, "n_check": int(len(e))}
    return tab


def refusals(pack: dict[str, Any]) -> list[str]:
    """Plain reasons a pack is not served: every column whose measured T-grid error is over its bound."""
    out = []
    hb = (pack.get("handover_bow") or {}).get("table")
    for tname, tab in {**pack["tables"], **({"handover_bow": hb} if hb else {})}.items():
        for cname, e in tab["error"].items():
            if e["measured"] is None or not math.isfinite(e["measured"]):
                out.append(f"column {tname}.{cname}: T-grid error not measured (bound {e['bound']:.6g} {e['unit']})")
            elif e["measured"] > e["bound"]:
                out.append(f"column {tname}.{cname}: measured T-grid error {e['measured']:.6g} {e['unit']} is over "
                           f"its bound {e['bound']:.6g} {e['unit']} (at x {e['at_x']:.4f}, against {e['against']})")
    return out


def assert_servable(pack: dict[str, Any]) -> dict[str, Any]:
    bad = refusals(pack)
    if bad:
        raise ToyPackRefused("toy pack not served: " + "; ".join(bad))
    return pack


# ---------------------------------------------------------------------------------------------------------------
# the cocking bake

def _uniform(lo: float, hi: float, h: float) -> np.ndarray:
    n = int(math.ceil((hi - lo) / h - 1e-9)) + 1
    return np.linspace(lo, hi, max(n, 2))


_RAW_MEMO: dict[tuple, dict[str, Any]] = {}


def solve_cocking(name: str, h_hooks: float = H_HOOKS_MM, h_stow: float = H_STOW_MM) -> dict[str, Any]:
    """``_solve_cocking`` memoised per process and build key (the bake and the tests share one solve)."""
    k = (name, build_key(name), float(h_hooks), float(h_stow))
    if k not in _RAW_MEMO:
        _RAW_MEMO[k] = _solve_cocking(name, h_hooks, h_stow)
    return _RAW_MEMO[k]


def _solve_cocking(name: str, h_hooks: float = H_HOOKS_MM, h_stow: float = H_STOW_MM) -> dict[str, Any]:
    """Every solve the cocking pack needs: nodes and midpoints of both tables (the expensive part, ~1 draw_force run
    with probes). Returns raw rows; ``build_cocking`` turns them into the pack (and can coarsen them for a test)."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import DrawForceSim
    from px2_twin.twin.build import _v, cam_polylines, load_definition, run_build

    defn = load_definition(name)
    res = run_build(name)
    design = res.design
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    df = res.sims["draw_force"]
    sk = res.sims["stow_kinematics"]
    sv = res.summary["build"]["sim_versions"]
    cg = design.carriage
    seat = (float(df["hook_kink_y_B"] if df.get("hook_kink_y_B") is not None else df["overtravel_kink_y_B"]),
            float(df["overtravel_kink_r_mm"] if df.get("overtravel_kink_r_mm") is not None else cad.hook_pin_r_mm))
    brace = df["brace"]
    brace_x = float(brace["x_B"])
    x_catch = brace_x - float(cg.hx)
    x_rear = float(cg.rear_stop_x_B)
    post = tuple(float(v) for v in design.limbs_strings.secondary_post_B)

    xs_h = _uniform(x_rear, x_catch, h_hooks)
    mid_h = 0.5 * (xs_h[:-1] + xs_h[1:])
    want = np.concatenate([xs_h[:-1], mid_h])            # the catch node (draw 0) is the brace itself
    sxs = [float(x + cg.hx) for x in want]
    t0 = time.perf_counter()
    sim = DrawForceSim()
    out, probes = sim.solve_at_string_x(design, cad, sxs, length_kink_y=float(_v(defn, "length_kink_y")),
                                        cam_polylines=cam_polylines(defn, design), points_seat=seat, hook_seat=seat)
    t_df = time.perf_counter() - t0
    miss = [sx for sx, p in zip(sxs, probes) if p is None]
    if miss:
        raise ToyPackRefused(f"draw_force did not converge on the hooks at {len(miss)} string x (first {miss[0]:.4f}); "
                             "the cocking table would have a gap")
    # the same system as the build: our call's hook_points are the build's hook_points
    bh = {round(p["string_x_B"], 9): p["hook_N"] for p in df["hook_points"]}
    dev = max((abs(p.hook_N - bh[round(p.string_x_B, 9)]) for p in out.hook_points if round(p.string_x_B, 9) in bh),
              default=float("nan"))
    pd = {i: p.model_dump() for i, p in enumerate(probes)}
    n = len(xs_h) - 1
    brace_d = dict(brace)
    brace_d["hook_N"] = 0.0
    node_d = [pd[i] for i in range(n)] + [brace_d]
    mid_d = [pd[n + i] for i in range(len(mid_h))]

    def hook_rows(xs, ds):
        rows = []
        for x, d in zip(xs, ds):
            r = _bow_row(d, float(x + cg.hx), seat, post)
            r.update(_pose_row(upright_pose(design, float(x))))
            r.update(_statics_row(design, float(x), float(d.get("hook_N", 0.0))))
            r["draw_mm"] = x_catch - float(x)
            rows.append(r)
        return rows

    hook_nodes, hook_mid = hook_rows(xs_h, node_d), hook_rows(mid_h, mid_d)

    # stow: catch .. stowed (no string load)
    g = _stow_geom(design, brace_x)
    samples = sorted(sk["samples"], key=lambda s: s["rear_pin_x_B"])
    x_stowed = float(samples[-1]["rear_pin_x_B"])
    stow_dev = 0.0
    for s in samples:                                   # our pose function against every stow_kinematics sample
        p = stow_pose(design, g, float(s["rear_pin_x_B"]))
        stow_dev = max(stow_dev, abs(p["tilt_deg"] - s["tilt_deg"]), abs(p["front_pin"][0] - s["front_pin_x_B"]),
                       abs(p["front_pin"][1] - s["front_pin_z_B"]), abs(p["closer_rod"][0] - s["closer_rod_x_B"]),
                       abs(p["closer_rod"][1] - s["closer_rod_z_B"]), abs(p["string_seat"][0] - s["string_seat_x_B"]),
                       abs(p["string_seat"][1] - s["string_seat_z_B"]),
                       abs(p["lever_joint"][0] - s["lever_joint_B"][0]),
                       abs(p["lever_joint"][1] - s["lever_joint_B"][1]))
    xs_s = _uniform(x_catch, x_stowed, h_stow)
    mid_s = 0.5 * (xs_s[:-1] + xs_s[1:])
    brace_row = _bow_row(brace_d, brace_x, seat, post)
    zero = _statics_row(design, x_catch, 0.0)

    def stow_rows(xs):
        rows = []
        for x in xs:
            r = dict(brace_row)
            r.update(_pose_row(stow_pose(design, g, float(x))))
            r.update(zero)
            r["draw_mm"] = 0.0
            rows.append(r)
        return rows

    return dict(name=name, design=design, df=df, sk=sk, sim_versions=sv, seat=seat, brace_x=brace_x, x_catch=x_catch,
                x_rear=x_rear, x_stowed=x_stowed, xs_h=xs_h, mid_h=mid_h, hook_nodes=hook_nodes, hook_mid=hook_mid,
                xs_s=xs_s, mid_s=mid_s, stow_nodes=stow_rows(xs_s), stow_mid=stow_rows(mid_s), t_draw_force_s=t_df,
                hook_points_dev_N=dev, stow_pose_dev=stow_dev, full_draw_string_x=float(out.points[-1].string_x_B)
                if out.points else None, out_points=[p.model_dump() for p in out.points],
                build_hash=None, cs=res.sims["carriage_statics"])


def _decimate(xs: np.ndarray, rows: list, every: int) -> tuple[np.ndarray, list]:
    if (len(xs) - 1) % every:
        raise ValueError(f"every={every} does not divide {len(xs) - 1}: the coarse axis would not be uniform")
    idx = list(range(0, len(xs), every))
    sel = np.array([xs[i] for i in idx])
    if not np.allclose(np.diff(sel), sel[1] - sel[0], rtol=1e-9, atol=1e-9):
        raise ValueError("decimation must keep the axis uniform")
    return sel, [rows[i] for i in idx]


def build_cocking(raw: dict[str, Any], every: int = 1) -> dict[str, Any]:
    """The cocking pack from ``solve_cocking``'s rows. ``every`` > 1 keeps every n-th node of the hooks table only (a
    deliberately coarse table, ``every`` must divide the node count - 1; its error is still measured against the same
    independent midpoint solves; the refusal test uses it)."""
    design, sv = raw["design"], raw["sim_versions"]
    df_src = f"draw_force {sv['draw_force']}"
    cs_src = f"carriage_statics {sv['carriage_statics']} (return_stroke.solve_point_sense)"
    st_src = f"stow_kinematics {sv['stow_kinematics']} (its equations at each node: toy_pack.stow_pose)"
    hook_cols = {**_bow_columns(df_src), **_pose_columns(f"carriage_statics {sv['carriage_statics']} geometry",
                                                         "slider-crank closure, carriage upright on the straight "
                                                         "slots"), **_statics_columns(cs_src),
                 "draw_mm": _col("mm", "pose", "definition: x_catch - xR", "geometry (draw 0 = catch = brace)")}
    stow_bow = {k: {**v, "basis": "draw_force brace state (string off the hooks: constant over the stow range)"}
                for k, v in _bow_columns(df_src).items()}
    stow_cols = {**stow_bow, **_pose_columns(st_src, "stow_kinematics: straight run upright, then the front pin on "
                                                     "the stow arc"),
                 **{k: {**v, "basis": "carriage_statics with F = 0: no string on the hooks, so no slot forces and "
                                      "no friction (gravity and unloaded slot drag not modelled: assumed 0)"}
                    for k, v in _statics_columns(cs_src).items()},
                 "draw_mm": _col("mm", "pose", "definition", "0 over the stow range")}
    xs_h, hn = (raw["xs_h"], raw["hook_nodes"]) if every == 1 else _decimate(raw["xs_h"], raw["hook_nodes"], every)
    xs_s, sn = raw["xs_s"], raw["stow_nodes"]
    against_h = (f"{df_src} solved exactly at the {len(raw['mid_h'])} midpoints between the {len(raw['xs_h'])} nodes "
                 f"of the {raw['xs_h'][1] - raw['xs_h'][0]:.4f} mm grid (solve_at_string_x probes, hook-held seat), "
                 f"carriage statics solved there with that force")
    against_s = (f"{st_src} at the {len(raw['mid_s'])} midpoints of the {raw['xs_s'][1] - raw['xs_s'][0]:.4f} mm grid")
    hooks = make_table("rear_pin_x_B", xs_h, hook_cols, hn, raw["mid_h"], raw["hook_mid"], against_h)
    stow = make_table("rear_pin_x_B", xs_s, stow_cols, sn, raw["mid_s"], raw["stow_mid"], against_s)
    lv = lever_manifest(design, {})
    xf = None if raw["full_draw_string_x"] is None else raw["full_draw_string_x"] - design.carriage.hx
    angles = {"stowed_deg": stow_pose(design, _stow_geom(design, raw["brace_x"]), raw["x_stowed"])["lever_deg"],
              "catch_deg": lever_closure(lv, raw["x_catch"])["lever_deg"],
              "full_draw_deg": None if xf is None else lever_closure(lv, xf)["lever_deg"],
              "rear_stop_deg": lever_closure(lv, raw["x_rear"])["lever_deg"],
              "stowed_xR_B": raw["x_stowed"], "catch_xR_B": raw["x_catch"], "full_draw_xR_B": xf,
              "rear_stop_xR_B": raw["x_rear"]}
    lv.update(angles)
    return {
        "manifest": {
            "build": raw["name"], "part": "cocking", "toy_pack_version": TOY_PACK_VERSION,
            "sim_versions": sv, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "lever": lv,
            "seat": {"kink_y_B": raw["seat"][0], "kink_r_mm": raw["seat"][1],
                     "note": "the hook-held seat: the build's draw_force hook_kink_y_B / overtravel_kink_r_mm"},
            "curve": ("hooks: draw_force solved with the string on the carriage hooks (the build's hook_points / "
                      "overtravel_points holder), NOT draw_force `points` (the nut-seat curve the timeline plays)"),
            "t_grid": {"rel": T_GRID_REL, "floors": T_GRID_FLOORS,
                       "peak": "max |v| for kind load; max - min for kind pose; largest point excursion for shapes"},
            "checks": {"hook_points_vs_build_N": raw["hook_points_dev_N"],
                       "stow_pose_vs_stow_kinematics_samples": raw["stow_pose_dev"]},
            "assumed": ["friction mu = design.plates_sliders.mu in all senses (assumed, as carriage_statics)",
                        "no slot forces or friction without string load (stow range, gravity not modelled)",
                        "right side mirrored from the left (symmetry, as the timeline)"],
            "tables": {"hooks": "rear pin x, rear stop -> catch (draw 0 = brace)",
                       "stow": "rear pin x, catch -> stowed"},
        },
        "tables": {"hooks": hooks, "stow": stow},
    }


# ---------------------------------------------------------------------------------------------------------------
# cache and serving

BAKERS: dict[str, Callable[[str], dict[str, Any]]] = {}
PART_VERSIONS: dict[str, str] = {}   # part -> its model version; a cached pack whose manifest <part>_part_version differs is re-baked


def _bake_cocking(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    raw = solve_cocking(name)
    pack = build_cocking(raw)
    from px2_twin.twin.handover_bow import handover_bow

    pack["handover_bow"] = handover_bow(name, pack)
    pack["manifest"]["bake_s"] = round(time.perf_counter() - t0, 2)
    pack["manifest"]["bake_draw_force_s"] = round(raw["t_draw_force_s"], 2)
    return pack


BAKERS["cocking"] = _bake_cocking


def _bake_lever(name: str) -> dict[str, Any]:
    """TOY-LEVER-REF: the lever's dynamics tables, constants and measured errors (px2_twin.sims.toy_dynamics)."""
    from px2_twin.sims.toy_dynamics.lever_model import bake_lever

    return bake_lever(name)


BAKERS["lever"] = _bake_lever


def build_key(name: str) -> str:
    """run_build's cache key of the build (definition, inputs, sim versions, code)."""
    from px2_twin.core.engine import TwinEngine
    from px2_twin.twin.build import cache_key, load_definition

    return cache_key(name, load_definition(name), TwinEngine())


_TOY_CODE_FP: str | None = None


def toy_code_fingerprint() -> str:
    """SHA-256 over px2_twin/toy/*.py (COORD-CACHE 12-21). The latch, trigger, trigger_loads and bolt_rail packs are
    baked by that code, which build.cache_key leaves out on purpose (editing a toy model must not re-key every build);
    without it in their file name, a cache shared by main and the worktrees (run2_state/twin_build_cache) would serve
    one checkout's packs to another whose toy code differs but whose build key is the same."""
    global _TOY_CODE_FP
    if _TOY_CODE_FP is None:
        h = hashlib.sha256()
        base = Path(__file__).resolve().parents[1] / "toy"
        for p in sorted(base.rglob("*.py")):
            if "__pycache__" in p.parts or p.name.startswith("test_"):
                continue
            h.update(p.relative_to(base).as_posix().encode("utf-8"))
            h.update(b"\0")
            h.update(p.read_bytes())
        _TOY_CODE_FP = h.hexdigest()
    return _TOY_CODE_FP


def pack_path(name: str, part: str) -> tuple[Path, str]:
    """The pack's file beside the build cache: <build cache file stem>_toy_<part>_<version>.json; a part not baked
    here (not in PARTS: latch, trigger, trigger_loads, bolt_rail, all baked by px2_twin/toy) also carries that code's
    fingerprint: ..._<version>_t<12 hex>.json. By name, not by BAKERS, so the path never depends on import order."""
    from px2_twin.twin.build import CACHE_DIR

    key = build_key(name)
    toy = "" if part in PARTS else f"_t{toy_code_fingerprint()[:12]}"
    return CACHE_DIR / f"{name}_{key[:24]}_toy_{part}_{TOY_PACK_VERSION}{toy}.json", key


def get_pack(name: str, part: str = "cocking", use_cache: bool = True) -> dict[str, Any]:
    """The servable pack (baked once per build and cached); ToyPackRefused when a column misses its bound."""
    if part not in BAKERS:
        raise ValueError(f"unknown toy pack part {part!r}; known: {sorted(BAKERS)}")
    path, key = pack_path(name, part)
    pack = None
    if use_cache and path.exists():
        pack = json.loads(path.read_text(encoding="utf-8"))
        pv = PART_VERSIONS.get(part)
        if pv is not None and pack["manifest"].get(f"{part}_part_version") != pv:
            pack = None   # baked by an older part model: re-bake
    if pack is None:
        pack = BAKERS[part](name)
        pack["manifest"]["build_hash"] = key
        if use_cache:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps(pack, separators=(",", ":")), encoding="utf-8", newline="\n")
            tmp.replace(path)
    return assert_servable(pack)
