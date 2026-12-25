"""Draw-force plugin: large-deflection limb elastica + LeftCam pitch curves + strings (Frame B)."""

from __future__ import annotations

import hashlib
import math
import warnings
from collections import OrderedDict

import numpy as np
from scipy.optimize import fsolve

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CamGeometry, CheckResult, DesignSpec
from px2_twin.core.sections import limb_second_moment
from px2_twin.sims.draw_force.root import RootModel, RootOption, TipGrip
from px2_twin.sims.draw_force.schema import BraceState, DrawForceOutput, DrawPoint
from px2_twin.sims.draw_force.stretch import StretchedDrawForceOutput, StretchState, StringStretch, design_stretch

# STR-12 rework 3: process-wide memo of DrawForceSim._solve without root / tip (deterministic solve; deep copies out)
_SOLVE_MEMO: OrderedDict = OrderedDict()
_SOLVE_MEMO_MAX = 32


def _arc(c: tuple[float, float], r: float, a0_deg: float, a1_deg: float, step: float = 0.05) -> np.ndarray:
    arc_len = abs(math.radians(a1_deg - a0_deg)) * r
    n = max(2, int(arc_len / step))
    a = np.radians(np.linspace(a0_deg, a1_deg, n))
    return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]


def _build_cam_polylines(cam: CamGeometry, step: float = 0.05):
    # Primary: R33 arc + flat + R6 corner
    a1 = cam.primary_arcs[0]
    a2 = cam.primary_arcs[1]
    fl = cam.primary_flat
    seg1 = _arc(a1.center, a1.radius, a1.a0_deg, a1.a1_deg, step)
    flat_len = math.hypot(fl.p1[0] - fl.p0[0], fl.p1[1] - fl.p0[1])
    nf = max(2, int(flat_len / step))
    seg2 = np.c_[np.linspace(fl.p0[0], fl.p1[0], nf), np.linspace(fl.p0[1], fl.p1[1], nf)]
    seg3 = _arc(a2.center, a2.radius, a2.a0_deg, a2.a1_deg, step)
    p1 = np.vstack([seg1, seg2[1:], seg3[1:]])

    # Secondary: R8 corner + R28 eccentric arc
    s1 = cam.secondary_arcs[0]
    s2 = cam.secondary_arcs[1]
    b1 = _arc(s1.center, s1.radius, s1.a0_deg, s1.a1_deg, step)
    b2 = _arc(s2.center, s2.radius, s2.a0_deg, s2.a1_deg, step)
    p2 = np.vstack([b1, b2[1:]])

    def _prep(pts: np.ndarray):
        d = np.diff(pts, axis=0)
        lens = np.hypot(d[:, 0], d[:, 1])
        s_cum = np.r_[0.0, np.cumsum(lens)]
        tau = -d / lens[:, None]
        return pts, s_cum, tau

    return _prep(p1), _prep(p2)


def _tangent_from_point_cam(p_cam: np.ndarray, s_cum: np.ndarray, tau_cam: np.ndarray, q_cam: np.ndarray):
    stride = 16
    if len(tau_cam) > stride * 4:
        pc = p_cam[:-1:stride]
        tc = tau_cam[::stride]
        vc = pc - q_cam
        vnc = vc / np.hypot(vc[:, 0], vc[:, 1])[:, None]
        crc = vnc[:, 0] * tc[:, 1] - vnc[:, 1] * tc[:, 0]
        okc = np.where((np.sign(crc[:-1]) != np.sign(crc[1:])) & ((vnc * tc).sum(1)[:-1] > 0.85))[0]
        if len(okc) > 0:
            ic = int(okc[-1])
            lo = max(0, ic * stride - 4)
            hi = min(len(tau_cam), (ic + 1) * stride + 5)
            v = p_cam[lo:hi] - q_cam
            vn = v / np.hypot(v[:, 0], v[:, 1])[:, None]
            t_sub = tau_cam[lo:hi]
            cr = vn[:, 0] * t_sub[:, 1] - vn[:, 1] * t_sub[:, 0]
            ok = np.where((np.sign(cr[:-1]) != np.sign(cr[1:])) & ((vn * t_sub).sum(1)[:-1] > 0.9))[0]
            if len(ok) > 0:
                j = int(ok[-1])
                i = lo + j
                f = cr[j] / (cr[j] - cr[j + 1])
                t = p_cam[i] + f * (p_cam[i + 1] - p_cam[i])
                s_wrap = s_cum[i] + f * (s_cum[i + 1] - s_cum[i])
                diff = q_cam - t
                dist = float(math.hypot(float(diff[0]), float(diff[1])))
                return i, dist, float(s_wrap), diff / dist, t

    v = p_cam[:-1] - q_cam
    vn = v / np.hypot(v[:, 0], v[:, 1])[:, None]
    cr = vn[:, 0] * tau_cam[:, 1] - vn[:, 1] * tau_cam[:, 0]
    ok = np.where((np.sign(cr[:-1]) != np.sign(cr[1:])) & ((vn * tau_cam).sum(1)[:-1] > 0.9))[0]
    if len(ok) == 0:
        return None
    i = int(ok[-1])
    f = cr[i] / (cr[i] - cr[i + 1])
    t = p_cam[i] + f * (p_cam[i + 1] - p_cam[i])
    s_wrap = s_cum[i] + f * (s_cum[i + 1] - s_cum[i])
    diff = q_cam - t
    dist = float(math.hypot(float(diff[0]), float(diff[1])))
    return i, dist, float(s_wrap), diff / dist, t


def _tangent_from_dir_cam(p_cam: np.ndarray, s_cum: np.ndarray, tau_cam: np.ndarray, udir_cam: np.ndarray):
    cr = udir_cam[0] * tau_cam[:, 1] - udir_cam[1] * tau_cam[:, 0]
    ok = np.where((np.sign(cr[:-1]) != np.sign(cr[1:])) & ((tau_cam @ udir_cam)[:-1] > 0.9))[0]
    if len(ok) == 0:
        return None
    i = int(ok[-1])
    f = cr[i] / (cr[i] - cr[i + 1])
    t = p_cam[i] + f * (p_cam[i + 1] - p_cam[i])
    s_wrap = s_cum[i] + f * (s_cum[i + 1] - s_cum[i])
    return i, float(s_wrap), t


def _nock_wrap_angle(u: np.ndarray) -> float:
    """Signed wrap (rad) of the string on the nock or nut arc; u: unit direction from the cam to the nock, the string
    leaves the centre line along +-y. Positive with the nock drawn behind the straight line (u_x < 0), 0 on it, negative
    in front of it: there the tangent point sits past the centre line, that much of the free span is the other half's,
    so the arc comes off the length. Until DRYFIRE-SIGN (12-24) it was added on both sides (acos alone)."""
    a = math.acos(float(np.clip(-u[1], -1.0, 1.0)))
    return -a if u[0] > 0.0 else a


def _primary_wrap(
    p1: np.ndarray,
    s1: np.ndarray,
    tau1: np.ndarray,
    pin_y: float,
    pin_r: float,
    axle: np.ndarray,
    phi_deg: float,
    pin_x: float | None,
):
    rad = math.radians(phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    if pin_x is None:
        udir_cam = np.array([s, c], dtype=float)  # world (0, 1) rotated by -phi
        hit = _tangent_from_dir_cam(p1, s1, tau1, udir_cam)
        if hit is None:
            raise ValueError("Brace primary tangent not found")
        _, s_wrap, t_cam = hit
        t = np.array([axle[0] + t_cam[0] * c - t_cam[1] * s, axle[1] + t_cam[0] * s + t_cam[1] * c])
        return dict(L=float(t[1] + s_wrap), u=np.array([0.0, -1.0]), t=t, brace_x=float(t[0]))

    pc = np.array([pin_x, pin_y], dtype=float)
    u = np.array([-1.0, 0.0], dtype=float)
    span = 0.0
    s_wrap = 0.0
    t = np.zeros(2)
    for _ in range(6):
        w = -u
        q = pc + pin_r * np.array([-w[1], w[0]])
        dx = float(q[0] - axle[0])
        dy = float(q[1] - axle[1])
        q_cam = np.array([dx * c + dy * s, -dx * s + dy * c], dtype=float)
        hit = _tangent_from_point_cam(p1, s1, tau1, q_cam)
        if hit is None:
            raise ValueError("Primary tangent not found")
        _, span, s_wrap, u_cam, t_cam = hit
        u = np.array([u_cam[0] * c - u_cam[1] * s, u_cam[0] * s + u_cam[1] * c], dtype=float)
        t = np.array([axle[0] + t_cam[0] * c - t_cam[1] * s, axle[1] + t_cam[0] * s + t_cam[1] * c], dtype=float)
    return dict(L=float(pin_y + pin_r * _nock_wrap_angle(u) + span + s_wrap), u=u, t=t, span=span)


def _secondary_wrap(
    p2: np.ndarray,
    s2: np.ndarray,
    tau2: np.ndarray,
    post: np.ndarray,
    axle: np.ndarray,
    phi_deg: float,
):
    rad = math.radians(phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    dx = float(post[0] - axle[0])
    dy = float(post[1] - axle[1])
    post_cam = np.array([dx * c + dy * s, -dx * s + dy * c], dtype=float)
    hit = _tangent_from_point_cam(p2, s2, tau2, post_cam)
    if hit is None:
        raise ValueError("Secondary tangent not found")
    _, span, s_wrap, u_cam, t_cam = hit
    u = np.array([u_cam[0] * c - u_cam[1] * s, u_cam[0] * s + u_cam[1] * c], dtype=float)
    t = np.array([axle[0] + t_cam[0] * c - t_cam[1] * s, axle[1] + t_cam[0] * s + t_cam[1] * c], dtype=float)
    return dict(L=float(span + s_wrap), u=u, t=t, span=span)


def _lever_arm(axle: np.ndarray, t: np.ndarray, u: np.ndarray) -> float:
    r = t - axle
    return float(r[0] * u[1] - r[1] * u[0])


def _compute_I(width: float, thickness: float, mode: str) -> float:
    """Second moment of one limb, mm^4: px2_twin.core.sections.limb_second_moment (STR-06, CORE-08).

    The core function is the single definition for every mode. Its first three branches are written
    expression-for-expression like the copy this function held before STR-06, so those modes are
    bit-identical (tests/test_sections.py and px2_twin.sims.string_opt.bit_identity). ``ripped_one_edge``
    is a 25 mm stadium stock strip ripped on one edge to ``width``; it raises outside t/2 <= w <= 25 - t/2.
    """
    return limb_second_moment(width, thickness, mode)


def _compute_A(width: float, thickness: float, mode: str) -> float:
    """Cross-section area of one limb, same section model as _compute_I (STR-09, membrane strain)."""
    a_25 = 20.0 * 5.0 + math.pi * 5.0**2 / 4.0
    if mode == "scaled_25mm":
        return a_25 * (width / 25.0) * (thickness / 5.0)
    if mode == "stadium":
        flat = max(0.0, width - thickness)
        return flat * thickness + math.pi * thickness**2 / 4.0
    if mode == "rectangular":
        return width * thickness
    if mode == "ripped_one_edge":
        # flat (w - t/2) x t plus one half-disc of radius t/2 (STR-06; same section as core.sections)
        return (width - thickness / 2.0) * thickness + math.pi * thickness**2 / 8.0
    raise ValueError(f"Unknown limb section_mode: {mode}")


class DrawForceSim(SimModule):
    name = "draw_force"
    label = "Limbs, Cams & Strings (XY)"
    plane = "XY"
    version = "1.7.0"  # STRETCH-ON: a design with limbs_strings.string_ea_draw_N stretches its strings in every solve; None (default) bit-identical. 1.6.1 DRYFIRE-SIGN: nock arc signed in front of the straight line (no drawn state changes). 1.6.0 DRAW-STRETCH: stretch argument (strings that stretch, stretch.py), default None bit-identical. 1.5.0 STR-SEAT: seat arc radius per holder (kink_r, points_seat, hook_seat arguments, px2_twin.core.string_seat); defaults bit-identical; kink_r_mm fields added. 1.4.0 STR-14 (merge): cam_polylines argument (cam proposals), default unchanged; bypasses the memo. 1.3.0 STR-12 rework: hook_points (whole draw on the hooks, additive; all other outputs unchanged). 1.2.0 STR-11: length_kink_y (string path) argument, default unchanged. 1.1.1 STR-06: ripped_one_edge section (I from core.sections); brace-tension checks labelled simulated. 1.1.0 STR-09: over-travel, membrane strain, kink y
    requires = []
    design_sections = ("limbs_strings", "limits", "solver", "carriage", "plates_sliders")
    OutputModel = DrawForceOutput

    def design_cache_slice(self, design_dict: dict) -> dict:
        sv = design_dict.get("solver", {})
        return {
            "limbs_strings": design_dict["limbs_strings"],
            "limits": design_dict["limits"],
            "solver": {
                "draw_step_mm": sv.get("draw_step_mm", 0.5),
                "elastica_rk4_steps": sv.get("elastica_rk4_steps", 60),
                "cam_polyline_step_mm": sv.get("cam_polyline_step_mm", 0.025),
            },
            # STR-09: the over-travel sweep ends at the rear-stop string position (overtravel_end_string_x)
            "carriage": {
                "hx": design_dict.get("carriage", {}).get("hx"),
                "rear_stop_x_B": design_dict.get("carriage", {}).get("rear_stop_x_B"),
            },
            # STR-09 rework: the over-travel is solved with the string bent on the hook plates
            "plates_sliders": {"plate_y_band": design_dict.get("plates_sliders", {}).get("plate_y_band")},
        }

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict,
    ) -> tuple[DrawForceOutput, list[CheckResult]]:
        out, checks, _, _ = self._solve(design, cad)
        return out, checks

    def run_with(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        root: RootOption | None = None,
        tip: TipGrip | None = None,
        probe_string_xs: list[float] | None = None,
        kink_y: float | None = None,
        length_kink_y: float | None = None,
        kink_r: float | None = None,
        points_seat: tuple[float, float] | None = None,
        hook_seat: tuple[float, float] | None = None,
        stretch: StringStretch | None = None,
    ):
        """STR-10: run with the two-support root and/or the CAD tip grip (options; None = the default model,
        identical to run()). Returns (out, checks, probes, extras). extras is None without the root option;
        with it, it holds for the brace, every point, every over-travel point and every probe the root
        diagnostics (reactions, contact positions, root rotation, strain in the holder, lift-off under the
        M3x6 head). See px2_twin/sims/draw_force/root.py. kink_y, length_kink_y (STR-11) and stretch
        (DRAW-STRETCH) as in solve_at_string_x."""
        return self._solve(design, cad, probe_string_xs=probe_string_xs, kink_y=kink_y,
                           length_kink_y=length_kink_y, root=root, tip=tip, kink_r=kink_r, points_seat=points_seat,
                           hook_seat=hook_seat, stretch=stretch)

    def solve_at_string_x(
        self, design: DesignSpec, cad: CadSnapshot, string_xs: list[float], kink_y: float | None = None,
        length_kink_y: float | None = None, cam_polylines=None, kink_r: float | None = None,
        points_seat: tuple[float, float] | None = None, hook_seat: tuple[float, float] | None = None,
        stretch: StringStretch | None = None,
    ) -> tuple[DrawForceOutput, list[DrawPoint | None]]:
        """Run the sim, then solve the whole system exactly at each requested string x (STR-09).

        kink_y is where the primary string bends along y, i.e. what holds it: the centre of the R
        `hook_pin_r_mm` arc of the string centreline. None = the snapshot's `hook_pin_y_B`, the CAD Load
        kink that defines the string length (the engine's `points`). With a value, the WHOLE run (sweep,
        over-travel, probes) is solved with the string bent there; the string lengths stay those of the
        CAD Load pose at `hook_pin_y_B`, so it is the same string on another holder.

        length_kink_y (STR-11) is the kink y of the string PATH that defines the string length: the half
        length is measured at the CAD Load pose (axle, cam angle, kink arc x) with the string bent at
        length_kink_y, then delta_Lp is added. None = `hook_pin_y_B` (5.352, the 2026-11-29 read; default,
        bit-identical). 3.5236 = the CAD's Load string of 2026-12-01 (164.81 per half). With length_kink_y
        and no kink_y the whole run is solved with the string bent at length_kink_y.

        cam_polylines (STR-14) replaces the snapshot's cam tracks by other pitch curves, in the cam frame of
        the snapshot (origin on the axle): ((p1, s1, tau1), (p2, s2, tau2)) as built by _build_cam_polylines,
        or by px2_twin.sims.string_opt.cam_variants. String lengths are then measured on those tracks at the
        CAD Load pose. None = the snapshot's cam (default, bit-identical). Used for cam PROPOSALS only.

        STR-SEAT (px2_twin.core.string_seat): a seat is (kink_y, kink_r), the centre y and the radius of the arc of
        the string centreline where it leaves its holder. kink_r goes with kink_y (None = the snapshot's
        hook_pin_r_mm). points_seat puts `points` (and the probes) on that seat while the hook-held lists are still
        solved; hook_seat is the seat of hook_points and overtravel_points (None = outer face of
        plates_sliders.plate_y_band with hook_pin_r_mm, as before). Both None = bit-identical to before. The string
        lengths always stay those of the length path (length_kink_y with hook_pin_r_mm).

        stretch (DRAW-STRETCH, px2_twin.sims.draw_force.stretch) lets the strings stretch with their tension; the
        output is then a StretchedDrawForceOutput. None = strings of fixed length (default, bit-identical).

        Each probe is marched from the nearest solved point of the sweep. A probe that does not
        converge, or lies outside [over-travel end, brace], returns None.
        """
        out, _, probes, _ = self._solve(design, cad, probe_string_xs=list(string_xs), kink_y=kink_y,
                                        length_kink_y=length_kink_y, cam_polylines=cam_polylines, kink_r=kink_r,
                                        points_seat=points_seat, hook_seat=hook_seat, stretch=stretch)
        return out, probes

    def _solve(self, design: DesignSpec, cad: CadSnapshot, probe_string_xs: list[float] | None = None,
               kink_y: float | None = None, length_kink_y: float | None = None,
               root: RootOption | None = None, tip: TipGrip | None = None, cam_polylines=None,
               kink_r: float | None = None, points_seat: tuple[float, float] | None = None,
               hook_seat: tuple[float, float] | None = None, stretch: StringStretch | None = None):
        """Memoised front of _solve_raw (STR-12 rework 3: the merge's full suite timed out after hook_points
        doubled the cost of a run). The solve is deterministic in (design, cad, arguments), so a repeat within
        the process returns deep copies of the first result: bit-identical, and nothing a caller mutates leaks
        back. Only without the root / tip options, whose extras are keyed by object id, and without cam_polylines
        (STR-14: caller-built tracks, not in the key), and only while every
        module-level name of this module and every attribute of DrawForceSim is the object it was at import:
        string_opt.mesh_track swaps _build_cam_polylines, which no content key sees, so then no memo at all.

        STRETCH-ON: stretch None takes the design's own (limbs_strings.string_ea_draw_N; None there too = fixed
        lengths), so that every caller of one design solves the same strings."""
        if stretch is None:
            stretch = design_stretch(design)
        if root is not None or tip is not None or cam_polylines is not None or not _module_pristine():
            return self._solve_raw(design, cad, probe_string_xs, kink_y, length_kink_y, root, tip, cam_polylines,
                                   kink_r, points_seat, hook_seat, stretch)
        seats = (kink_r, points_seat, hook_seat)
        key = hashlib.sha256("".join((
            design.model_dump_json(), cad.model_dump_json(),
            repr(None if probe_string_xs is None else [float(v) for v in probe_string_xs]),
            repr(None if kink_y is None else float(kink_y)),
            repr(None if length_kink_y is None else float(length_kink_y)),
            "" if seats == (None, None, None) else repr((
                None if kink_r is None else float(kink_r),
                None if points_seat is None else tuple(float(v) for v in points_seat),
                None if hook_seat is None else tuple(float(v) for v in hook_seat))),
            "" if stretch is None else repr(stretch),
        )).encode("utf-8")).hexdigest()
        hit = _SOLVE_MEMO.get(key)
        if hit is None:
            hit = self._solve_raw(design, cad, probe_string_xs, kink_y, length_kink_y, None, None, None,
                                  kink_r, points_seat, hook_seat, stretch)
            _SOLVE_MEMO[key] = hit
            while len(_SOLVE_MEMO) > _SOLVE_MEMO_MAX:
                _SOLVE_MEMO.popitem(last=False)
        else:
            _SOLVE_MEMO.move_to_end(key)
        out, checks, probes, extras = hit
        return (out.model_copy(deep=True), [c.model_copy(deep=True) for c in checks],
                [None if p is None else p.model_copy(deep=True) for p in probes], extras)

    def _solve_raw(self, design: DesignSpec, cad: CadSnapshot, probe_string_xs: list[float] | None = None,
                   kink_y: float | None = None, length_kink_y: float | None = None,
                   root: RootOption | None = None, tip: TipGrip | None = None, cam_polylines=None,
                   kink_r: float | None = None, points_seat: tuple[float, float] | None = None,
                   hook_seat: tuple[float, float] | None = None, stretch: StringStretch | None = None):
        warnings.filterwarnings("ignore")
        ls = design.limbs_strings
        sv = design.solver
        limb_cad = cad.limb
        root_tab = None
        if root is None and tip is None and getattr(ls, "root_model", "rigid") == "crown_tpu":
            # LIMB-TWIN: the build's limb model (crown + TPU root, CAD tip grip); the shooting runs on the tabulated
            # root kinematics, and each solved state's root energy, strain and points come from the same table
            # (exact root only where the table has no value; root_table.py)
            root, tip, root_tab = twin_root_option(), TipGrip(), True
        if cam_polylines is None:
            (p1, s1, tau1), (p2, s2, tau2) = _build_cam_polylines(cad.cam, step=sv.cam_polyline_step_mm)
        else:  # STR-14: a proposed cam (pitch curves in the cam frame); never the baseline
            (p1, s1, tau1), (p2, s2, tau2) = cam_polylines

        e_mpa = ls.E_GPa * 1000.0
        i_single = _compute_I(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
        a_single = _compute_A(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
        nl = ls.limbs_per_cam
        ei = nl * e_mpa * i_single
        ea = nl * e_mpa * a_single

        # Reference EI (25x5 E=40 GPa) for scaling initial guesses
        i_ref = _compute_I(25.0, 5.0, "scaled_25mm")
        ei_ref = 2.0 * 40000.0 * i_ref
        ei_scale = ei / ei_ref

        clamp = np.array(limb_cad.clamp_B, dtype=float)
        th0 = math.radians(limb_cad.clamp_angle_deg)
        lfree = limb_cad.free_length_mm
        ax_off = np.array(limb_cad.axle_offset_local, dtype=float)
        if tip is not None:  # STR-10: CAD tip grip
            lfree = float(tip.free_length_mm)
            ax_off = np.array(tip.axle_offset_local, dtype=float)
        pin_y = cad.hook_pin_y_B
        pin_r = cad.hook_pin_r_mm
        rk_n = max(20, int(sv.elastica_rk4_steps))
        rk_h = lfree / rk_n
        inv_ei = 1.0 / ei

        def shoot_limb(m0: float, f_vec: np.ndarray, record: bool = False):
            fx_v = float(f_vec[0])
            fy_v = float(f_vec[1])
            x, y, th, m = float(clamp[0]), float(clamp[1]), th0, float(m0)
            h = rk_h
            if record:
                xs = np.empty(rk_n + 1, dtype=float)
                ys = np.empty(rk_n + 1, dtype=float)
                ths = np.empty(rk_n + 1, dtype=float)
                ms = np.empty(rk_n + 1, dtype=float)
                xs[0], ys[0], ths[0], ms[0] = x, y, th, m
            for idx in range(rk_n):
                c1, s1_ = math.cos(th), math.sin(th)
                k1x, k1y, k1t, k1m = c1, s1_, m * inv_ei, -(c1 * fy_v - s1_ * fx_v)
                th2, m2 = th + 0.5 * h * k1t, m + 0.5 * h * k1m
                c2, s2_ = math.cos(th2), math.sin(th2)
                k2x, k2y, k2t, k2m = c2, s2_, m2 * inv_ei, -(c2 * fy_v - s2_ * fx_v)
                th3, m3 = th + 0.5 * h * k2t, m + 0.5 * h * k2m
                c3, s3_ = math.cos(th3), math.sin(th3)
                k3x, k3y, k3t, k3m = c3, s3_, m3 * inv_ei, -(c3 * fy_v - s3_ * fx_v)
                th4, m4 = th + h * k3t, m + h * k3m
                c4, s4_ = math.cos(th4), math.sin(th4)
                k4x, k4y, k4t, k4m = c4, s4_, m4 * inv_ei, -(c4 * fy_v - s4_ * fx_v)
                x += (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
                y += (h / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
                th += (h / 6.0) * (k1t + 2.0 * k2t + 2.0 * k3t + k4t)
                m += (h / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
                if record:
                    xs[idx + 1] = x
                    ys[idx + 1] = y
                    ths[idx + 1] = th
                    ms[idx + 1] = m

            c_end, s_end = math.cos(th), math.sin(th)
            t_vec = np.array([c_end, s_end])
            n_vec = np.array([-s_end, c_end])
            tip_xy = np.array([x, y])
            axle = tip_xy + ax_off[0] * t_vec + ax_off[1] * n_vec
            r = axle - tip_xy
            m_res = m - (r[0] * fy_v - r[1] * fx_v)
            if record:
                s_arr = np.linspace(0.0, lfree, rk_n + 1)
                return axle, float(m_res), (s_arr, xs, ys, ths, ms)
            return axle, float(m_res), None

        root_m = None
        if root is not None:  # STR-10: two-support root; the free elastica starts at s_junction
            root_m = RootModel(root, ei, ls.limb_thickness_mm)
            if root_tab is not None:
                from px2_twin.sims.draw_force.root_table import get_table

                root_tab = get_table(root, ei, ls.limb_thickness_mm)
            t0 = np.array([math.cos(th0), math.sin(th0)])
            n0 = np.array([-math.sin(th0), math.cos(th0)])
            s_j = float(root.s_junction)
            lfree_r = lfree - s_j
            if lfree_r <= 0.0:
                raise ValueError("root option: s_junction beyond the free length")
            rk_hr = lfree_r / rk_n

            def shoot_limb(m0: float, f_vec: np.ndarray, record: bool = False):  # noqa: F811
                fx_v = float(f_vec[0])
                fy_v = float(f_vec[1])
                v_j, p_j = float(f_vec @ n0), float(-(f_vec @ t0))
                r_t = root_tab.eval(float(m0), v_j, p_j) if root_tab is not None else None
                rs = None
                d_t = root_tab.eval_diag(float(m0), v_j, p_j) if (record and r_t is not None) else None
                if r_t is None or (record and d_t is None):
                    try:
                        rs = root_m.solve(float(m0), v_j, p_j)
                    except ValueError:
                        if record:
                            raise
                        return np.array([1e6, 1e6]), 1e9, None  # no root solution for this trial: large residual
                sh_j, w_j, th_j = r_t if r_t is not None else (rs["shorten"], float(rs["w"][-1]), float(rs["th"][-1]))
                p0 = clamp + t0 * (s_j - sh_j) + n0 * float(w_j)
                x, y, th, m = float(p0[0]), float(p0[1]), th0 + float(th_j), float(m0)
                h = rk_hr
                if record:
                    xs = np.empty(rk_n + 1, dtype=float)
                    ys = np.empty(rk_n + 1, dtype=float)
                    ths = np.empty(rk_n + 1, dtype=float)
                    ms = np.empty(rk_n + 1, dtype=float)
                    xs[0], ys[0], ths[0], ms[0] = x, y, th, m
                for idx in range(rk_n):
                    c1, s1_ = math.cos(th), math.sin(th)
                    k1x, k1y, k1t, k1m = c1, s1_, m * inv_ei, -(c1 * fy_v - s1_ * fx_v)
                    th2, m2 = th + 0.5 * h * k1t, m + 0.5 * h * k1m
                    c2, s2_ = math.cos(th2), math.sin(th2)
                    k2x, k2y, k2t, k2m = c2, s2_, m2 * inv_ei, -(c2 * fy_v - s2_ * fx_v)
                    th3, m3 = th + 0.5 * h * k2t, m + 0.5 * h * k2m
                    c3, s3_ = math.cos(th3), math.sin(th3)
                    k3x, k3y, k3t, k3m = c3, s3_, m3 * inv_ei, -(c3 * fy_v - s3_ * fx_v)
                    th4, m4 = th + h * k3t, m + h * k3m
                    c4, s4_ = math.cos(th4), math.sin(th4)
                    k4x, k4y, k4t, k4m = c4, s4_, m4 * inv_ei, -(c4 * fy_v - s4_ * fx_v)
                    x += (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
                    y += (h / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
                    th += (h / 6.0) * (k1t + 2.0 * k2t + 2.0 * k3t + k4t)
                    m += (h / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
                    if record:
                        xs[idx + 1] = x
                        ys[idx + 1] = y
                        ths[idx + 1] = th
                        ms[idx + 1] = m
                c_end, s_end = math.cos(th), math.sin(th)
                t_vec = np.array([c_end, s_end])
                n_vec = np.array([-s_end, c_end])
                tip_xy = np.array([x, y])
                axle = tip_xy + ax_off[0] * t_vec + ax_off[1] * n_vec
                r = axle - tip_xy
                m_res = m - (r[0] * fy_v - r[1] * fx_v)
                if record:
                    s_arr = s_j + np.linspace(0.0, lfree_r, rk_n + 1)
                    return axle, float(m_res), (s_arr, xs, ys, ths, ms, rs if rs is not None else (d_t, p_j))
                return axle, float(m_res), None

        load_axle = np.array(cad.load_pose.axle_B, dtype=float)
        load_phi = cad.load_pose.phi_deg
        load_pin_x = cad.load_pose.pin_x_B if cad.load_pose.pin_x_B is not None else -182.143
        post0 = np.array(cad.secondary_post_B, dtype=float)
        post_tgt = np.array(ls.secondary_post_B, dtype=float)

        # STR-11: the kink y of the path on which the string length is measured (None = the snapshot's)
        ky_len = float(pin_y) if length_kink_y is None else float(length_kink_y)
        lp0 = _primary_wrap(p1, s1, tau1, ky_len, pin_r, load_axle, load_phi, load_pin_x)["L"]
        ls0 = _secondary_wrap(p2, s2, tau2, post0, load_axle, load_phi)["L"]
        lp_tgt = lp0 + ls.delta_Lp_mm
        ls_tgt = ls0 + ls.delta_Ls_mm

        # STR-09 rework (audit STR-09.1): where the string bends along y depends on what holds it.
        # pin_y (snapshot hook_pin_y_B) is the CAD Load kink; lp0 is measured there (STR-11: at ky_len).
        ky_sweep = ky_len if kink_y is None else float(kink_y)
        # STR-SEAT: the arc radius of each holder. r_sweep goes with ky_sweep (points, probes); pin_r stays the
        # length path's. points_seat moves `points` to a seat without turning off the hook-held lists.
        r_sweep = pin_r if kink_r is None or kink_y is None else float(kink_r)
        if kink_y is None and points_seat is not None:
            ky_sweep, r_sweep = float(points_seat[0]), float(points_seat[1])

        str_st: StretchState | None = None  # DRAW-STRETCH: set once the fixed-length brace is solved (section 2b)
        str_on = 0.0  # share of the compliance applied (continuation 0 -> 1)

        def eqs(x_vec, pin_x: float | None, lp: float, ls_len: float, post: np.ndarray, ky: float = pin_y,
                r: float = pin_r):
            m0, fx, fy, phi, tp = x_vec
            f_vec = np.array([fx, fy], dtype=float)
            axle, mres, _ = shoot_limb(m0, f_vec)
            try:
                pr = _primary_wrap(p1, s1, tau1, ky, r, axle, phi, pin_x)
                sc = _secondary_wrap(p2, s2, tau2, post, axle, phi)
            except Exception:
                return [1e3] * 5
            dp = _lever_arm(axle, pr["t"], pr["u"])
            ds = _lever_arm(axle, sc["t"], sc["u"])
            if abs(ds) < 1e-9:
                return [1e3] * 5
            ts = -tp * dp / ds
            fs = tp * pr["u"] + ts * sc["u"]
            if str_st is not None:
                e_p, e_s = str_st.stretch_mm(tp, ts)
                lp, ls_len = lp + str_on * e_p, ls_len + str_on * e_s
            return [mres / 1e3, fx - fs[0], fy - fs[1], pr["L"] - lp, sc["L"] - ls_len]

        def eval_state(x_vec, pin_x: float | None, post: np.ndarray, ky: float = pin_y, r: float = pin_r) -> dict:
            m0, fx, fy, phi, tp = x_vec
            f_vec = np.array([fx, fy], dtype=float)
            axle, _, traj = shoot_limb(m0, f_vec, record=True)
            s_arr, xs_arr, ys_arr, ths_arr, m_arr = traj[:5]
            pr = _primary_wrap(p1, s1, tau1, ky, r, axle, phi, pin_x)
            sc = _secondary_wrap(p2, s2, tau2, post, axle, phi)
            dp = _lever_arm(axle, pr["t"], pr["u"])
            ds = _lever_arm(axle, sc["t"], sc["u"])
            ts = -tp * dp / ds
            hook = 2.0 * tp * (-float(pr["u"][0])) if pin_x is not None else 0.0
            sig = float(np.abs(m_arr).max() / nl * (ls.limb_thickness_mm / 2.0) / i_single)
            strain_pct = sig / e_mpa * 100.0
            u_j = float(np.trapezoid(m_arr**2 / (2.0 * ei), s_arr) * 2.0 / 1000.0)
            # STR-09 / audit STR-01.1 O1: the limbs carry the axle force as a column too. Internal force
            # is f_vec along the whole free length (no distributed load); compression N(s) = -f.t(s).
            n_ax = -(fx * np.cos(ths_arr) + fy * np.sin(ths_arr))
            eps_tot = np.abs(m_arr) * (ls.limb_thickness_mm / 2.0) / ei + np.abs(n_ax) / ea
            strain_total_pct = float(eps_tot.max() * 100.0)
            idx_samp = np.unique(np.round(np.linspace(0, len(s_arr) - 1, 31)).astype(int))
            limb_xy = [[round(float(xs_arr[k]), 2), round(float(ys_arr[k]), 2)] for k in idx_samp]
            root_diag = None
            if root_m is not None:
                if isinstance(traj[5], tuple):  # LIMB-TWIN session 6: the build's states, from the root table
                    root_diag = _root_diag_tab(traj[5][0], traj[5][1], s_arr, m_arr, ei, ea, ls.limb_thickness_mm,
                                               nl, clamp, th0)
                else:
                    root_diag = _root_diag(root_m, traj[5], s_arr, m_arr, ei, ea, e_mpa, ls.limb_thickness_mm, nl,
                                           clamp, th0)
                u_j += root_diag["U_root_J"]
                if root_diag["strain_root_pct"] > strain_pct:
                    strain_pct = root_diag["strain_root_pct"]
                    sig = strain_pct / 100.0 * e_mpa
                strain_total_pct = max(strain_total_pct, root_diag["strain_total_root_pct"])
                limb_xy = root_diag.pop("limb_xy_root") + limb_xy
            return dict(
                root=root_diag,
                axle=axle,
                phi=float(phi),
                tp=float(tp),
                ts=float(ts),
                fx=float(fx),
                fy=float(fy),
                hook=float(hook),
                dp=float(dp),
                ds=float(ds),
                sigma=sig,
                strain_pct=strain_pct,
                U=u_j,
                tip=math.degrees(float(ths_arr[-1])),
                primary=pr,
                secondary=sc,
                limb_xy=limb_xy,
                axial_clamp=float(n_ax[0]),
                strain_total_pct=strain_total_pct,
                kink_y=float(ky),
                kink_r=float(r),
            )

        def converged(info, ier) -> bool:
            return ier == 1 and float(np.abs(info["fvec"]).max()) < 1e-5

        def to_kink(x_state, pin_x_: float, ky_from: float, ky_to: float, r_from: float = pin_r,
                    r_to: float | None = None):
            """Same string, same string x: move the bend point along y in steps of at most 0.5 mm (STR-SEAT: and
            its arc radius; pin_x_ is the arc centre x for r_from, the string x pin_x_ - r_from is kept)."""
            r_to = r_from if r_to is None else r_to
            sx_ = pin_x_ - r_from
            px_ = lambda r_k: pin_x_ if r_k == r_from else sx_ + r_k  # noqa: E731  exact when r is unchanged
            n = max(1, int(math.ceil(max(abs(ky_to - ky_from), abs(r_to - r_from)) / 0.5)))
            for k in range(1, n + 1):
                ky_k = ky_from + (ky_to - ky_from) * k / n if k < n else ky_to
                r_k = r_from + (r_to - r_from) * k / n if k < n else r_to
                xn, info, ier, _ = fsolve(eqs, x_state, args=(px_(r_k), lp_tgt, ls_tgt, post_tgt, ky_k, r_k),
                                          full_output=True)
                if not converged(info, ier):
                    return None
                x_state = xn
            return x_state

        def march(x_state, s_from: float, s_to: float, ky: float, r: float = pin_r):
            """Continuation in string x from a solved state, in draw steps (halved on failure)."""
            h = float(sv.draw_step_mm)
            h_min = h / 8.0
            s_cur = float(s_from)
            while abs(s_to - s_cur) > 1e-12:
                d = s_to - s_cur
                s_tgt = s_to if abs(d) <= h else s_cur + math.copysign(h, d)
                xn, info, ier, _ = fsolve(eqs, x_state, args=(s_tgt + r, lp_tgt, ls_tgt, post_tgt, ky, r),
                                          full_output=True)
                if not converged(info, ier):
                    if h > h_min * 1.05:
                        h /= 2.0
                        continue
                    return None
                x_state = xn
                s_cur = s_tgt
            return x_state

        extras_by_id: dict[int, dict] = {}

        def make_point(st: dict, pin_x: float, brace_x: float, r: float = pin_r) -> DrawPoint:
            string_x = pin_x - r
            pt = _make_point(st, pin_x, string_x, brace_x)
            if st.get("root") is not None:
                extras_by_id[id(pt)] = st["root"]
            return pt

        def _make_point(st: dict, pin_x: float, string_x: float, brace_x: float) -> DrawPoint:
            return DrawPoint(
                pin_x_B=float(pin_x),
                string_x_B=float(string_x),
                draw_mm=float(brace_x - string_x),
                hook_N=st["hook"],
                Tp_N=st["tp"],
                Ts_N=st["ts"],
                Fx_N=st["fx"],
                Fy_N=st["fy"],
                axle_xy=(float(st["axle"][0]), float(st["axle"][1])),
                phi_deg=st["phi"],
                dp_mm=st["dp"],
                ds_mm=st["ds"],
                sigma_MPa=st["sigma"],
                strain_pct=st["strain_pct"],
                U_J=st["U"],
                tip_deg=st["tip"],
                u_primary=(float(st["primary"]["u"][0]), float(st["primary"]["u"][1])),
                u_secondary=(float(st["secondary"]["u"][0]), float(st["secondary"]["u"][1])),
                primary_tangent_xy=(float(st["primary"]["t"][0]), float(st["primary"]["t"][1])),
                secondary_tangent_xy=(float(st["secondary"]["t"][0]), float(st["secondary"]["t"][1])),
                limb_xy=st["limb_xy"],
                axial_clamp_N=st["axial_clamp"],
                strain_total_pct=st["strain_total_pct"],
                kink_y_B=st.get("kink_y"),
                kink_r_mm=st.get("kink_r"),
            )

        # 1. Solve Load point + continuation to target (delta_Lp, delta_Ls, secondary_post_B)
        tp0 = 300.0 * ei_scale
        f0 = tp0 * (np.array([-0.9975, -0.0701]) + 1.325 * np.array([-0.933, -0.3598]))
        r0 = load_axle - clamp
        x_cur = np.array([r0[0] * f0[1] - r0[1] * f0[0], f0[0], f0[1], load_phi, tp0], dtype=float)
        x_cur = fsolve(eqs, x_cur, args=(load_pin_x, lp0, ls0, post0, ky_len))
        n_cont = 1 if (abs(ls.delta_Lp_mm) < 1e-6 and abs(ls.delta_Ls_mm) < 1e-6 and np.allclose(post0, post_tgt)) else 6
        for k in range(1, n_cont + 1):
            frac = k / n_cont
            lp_k = lp0 + ls.delta_Lp_mm * frac
            ls_k = ls0 + ls.delta_Ls_mm * frac
            post_k = post0 + (post_tgt - post0) * frac
            x_cur = fsolve(eqs, x_cur, args=(load_pin_x, lp_k, ls_k, post_k, ky_len))
        if kink_y is not None or points_seat is not None:
            x_cur = to_kink(x_cur, float(load_pin_x), ky_len, ky_sweep, pin_r, r_sweep)
            if x_cur is None:
                raise RuntimeError(f"draw_force: no solution with the string bent at y {ky_sweep:.3f} at full draw")

        # 2. Solve brace state (pin_x=None) with continuation from Preload pose
        pre_axle = np.array(cad.preload_pose.axle_B, dtype=float)
        pre_phi = cad.preload_pose.phi_deg
        xb = None
        for tp_guess in (20.0, 50.0, 100.0, 200.0, 400.0):
            tp_g = tp_guess * ei_scale
            fb = tp_g * (np.array([0.0, -1.0]) + 1.6 * np.array([-0.7277, -0.6859]))
            rb = pre_axle - clamp
            x0_b = np.array([rb[0] * fb[1] - rb[1] * fb[0], fb[0], fb[1], pre_phi, tp_g], dtype=float)
            cand, info, ier, _ = fsolve(eqs, x0_b, args=(None, lp0, ls0, post0), full_output=True)
            if ier == 1 and float(np.abs(info["fvec"]).max()) < 1e-5:
                xb = cand
                break
        if xb is None:
            raise RuntimeError("draw_force: failed to solve baseline brace state")

        for k in range(1, n_cont + 1):
            frac = k / n_cont
            lp_k = lp0 + ls.delta_Lp_mm * frac
            ls_k = ls0 + ls.delta_Ls_mm * frac
            post_k = post0 + (post_tgt - post0) * frac
            xb, info, ier, _ = fsolve(eqs, xb, args=(None, lp_k, ls_k, post_k), full_output=True)
            if ier != 1 or float(np.abs(info["fvec"]).max()) > 1e-4:
                # retry with lower Tp guess near target
                for tp_guess in (10.0, 20.0, 40.0, 80.0):
                    tp_g = tp_guess * ei_scale
                    fb = tp_g * (np.array([0.0, -1.0]) + 1.5 * np.array([-0.7277, -0.6859]))
                    rb = np.array([-68.5, 120.0]) - clamp
                    cand, info2, ier2, _ = fsolve(
                        eqs,
                        [rb[0] * fb[1] - rb[1] * fb[0], fb[0], fb[1], -170.0, tp_g],
                        args=(None, lp_k, ls_k, post_k),
                        full_output=True,
                    )
                    if ier2 == 1 and float(np.abs(info2["fvec"]).max()) < 1e-4:
                        xb = cand
                        break

        # 2b. DRAW-STRETCH: from here on the strings stretch. The brace and the full-draw start of the sweep are carried
        # from fixed lengths to the full compliance in steps; everything after solves with it.
        if stretch is not None:
            st_b = eval_state(xb, None, post_tgt)
            tp_0, ts_0 = stretch.reference_tensions(st_b["tp"], st_b["ts"])
            str_st = StretchState(ea_primary_N=float(stretch.ea_primary_N), ea_cable_N=stretch.ea_cable,
                                  lengths_at=str(stretch.lengths_at), Tp0_N=tp_0, Ts0_N=ts_0, Lp0_mm=float(lp_tgt),
                                  Ls0_mm=float(ls_tgt))
            px_f = float(load_pin_x) if r_sweep == pin_r else float(load_pin_x) - pin_r + r_sweep
            for str_on in (0.25, 0.5, 0.75, 1.0):
                xb, info, ier, _ = fsolve(eqs, xb, args=(None, lp_tgt, ls_tgt, post_tgt), full_output=True)
                x_cur, info_f, ier_f, _ = fsolve(eqs, x_cur, args=(px_f, lp_tgt, ls_tgt, post_tgt, ky_sweep, r_sweep),
                                                 full_output=True)
                if not (converged(info, ier) and converged(info_f, ier_f)):
                    raise RuntimeError(f"draw_force: no solution with stretching strings ({stretch})")

        b_st = eval_state(xb, None, post_tgt)
        brace_x = float(b_st["primary"]["brace_x"])
        brace = BraceState(
            x_B=brace_x,
            Tp_N=b_st["tp"],
            Ts_N=b_st["ts"],
            Fx_N=b_st["fx"],
            Fy_N=b_st["fy"],
            axle_xy=(float(b_st["axle"][0]), float(b_st["axle"][1])),
            phi_deg=b_st["phi"],
            dp_mm=b_st["dp"],
            ds_mm=b_st["ds"],
            sigma_MPa=b_st["sigma"],
            strain_pct=b_st["strain_pct"],
            U_J=b_st["U"],
            tip_deg=b_st["tip"],
            primary_tangent_xy=(float(b_st["primary"]["t"][0]), float(b_st["primary"]["t"][1])),
            secondary_tangent_xy=(float(b_st["secondary"]["t"][0]), float(b_st["secondary"]["t"][1])),
            limb_xy=b_st["limb_xy"],
            axial_clamp_N=b_st["axial_clamp"],
            strain_total_pct=b_st["strain_total_pct"],
        )

        # 3. Sweep from full draw (load_pin_x) forward toward brace
        pts_raw: list[DrawPoint] = []
        pin_x = float(load_pin_x) if r_sweep == pin_r else float(load_pin_x) - pin_r + r_sweep  # full-draw string x on the sweep's holder (STR-SEAT)
        step = float(sv.draw_step_mm)
        min_step = step / 8.0
        max_iters = max(400, int(250.0 / min_step) + 50)
        x_solve = x_cur
        solved_x: list[tuple[float, np.ndarray]] = []  # (string x, solver state) of every solved point
        for _ in range(max_iters):
            xn, info, ier, _ = fsolve(eqs, x_solve, args=(pin_x, lp_tgt, ls_tgt, post_tgt, ky_sweep, r_sweep),
                                      full_output=True)
            if not (ier == 1 and float(np.abs(info["fvec"]).max()) < 1e-5):
                if step > min_step * 1.05:
                    step /= 2.0
                    pin_x -= step
                    continue
                break
            x_solve = xn
            st = eval_state(x_solve, pin_x, post_tgt, ky_sweep, r_sweep)
            string_x = pin_x - r_sweep
            pts_raw.append(make_point(st, pin_x, brace_x, r_sweep))
            solved_x.append((float(string_x), np.array(x_solve, dtype=float)))
            if float(st["primary"]["u"][0]) > -0.02 or string_x >= brace_x:
                break
            pin_x += step

        if not pts_raw:
            raise RuntimeError("draw_force: sweep produced 0 converged points")

        # Sort from brace (draw=0) to full draw (draw=max) and unwrap cam angle phi_deg
        pts_sorted = sorted(pts_raw, key=lambda r: r.draw_mm)
        for i in range(1, len(pts_sorted)):
            dphi = pts_sorted[i - 1].phi_deg - pts_sorted[i].phi_deg
            if abs(dphi) > 180.0:
                pts_sorted[i].phi_deg += 360.0 * round(dphi / 360.0)
        dphi_b = pts_sorted[0].phi_deg - brace.phi_deg
        if abs(dphi_b) > 180.0:
            brace.phi_deg += 360.0 * round(dphi_b / 360.0)
        draws = np.array([r.draw_mm for r in pts_sorted], dtype=float)
        hooks = np.array([r.hook_N for r in pts_sorted], dtype=float)
        work_hook_j = float(np.trapezoid(hooks, draws) / 1000.0)
        stored_energy_j = float(pts_sorted[-1].U_J - brace.U_J)
        if str_st is not None:  # the strings' strain energy is part of what the draw stores
            stored_energy_j += (str_st.energy_J(pts_sorted[-1].Tp_N, pts_sorted[-1].Ts_N)
                                - str_st.energy_J(brace.Tp_N, brace.Ts_N))
        work_diff = abs(work_hook_j - stored_energy_j)
        peak_hook = float(hooks.max())
        peak_strain = float(max(r.strain_pct for r in pts_sorted))
        peak_sigma = float(max(r.sigma_MPa for r in pts_sorted))
        stroke = float(pts_sorted[-1].draw_mm)
        cam_rot = float(abs(pts_sorted[-1].phi_deg - brace.phi_deg))

        def unwrap_to(pt: DrawPoint, ref_phi: float) -> DrawPoint:
            d = ref_phi - pt.phi_deg
            if abs(d) > 180.0:
                pt.phi_deg += 360.0 * round(d / 360.0)
            return pt

        # 4. STR-09: over-travel sweep, from full draw rearward to the rear-stop string position.
        # The carriage stops at rear_stop_x_B (rear pin). Two seat offsets exist for where the string sits
        # relative to the rear pin (TRIG-13, open): carriage.hx (carriage_statics, handoff C(-2.8, 19.5)) and
        # latch_contact's seat (snapshot step_string_B - step_pin_lower_B). The sweep goes to the more
        # rearward of the two so that the rear stop is covered under either. Results at full draw and
        # forward (points, peak, stored energy, stroke, checks) do not depend on this block.
        #
        # Rework (audit STR-09.1): past full draw the string is on the carriage hooks, which are in the
        # hook plates (plates_sliders.plate_y_band), not on the CAD Load kink. The engine run (kink_y None)
        # therefore solves the over-travel with the string bent at the OUTER face of the band: the string
        # leaves a flat-backed plate at its outer edge, and it is the worse end of the bracket (SUP
        # 2026-12-01 03:45: worse end until CAD-11 reads the bearing edge). Same string lengths. The first
        # over-travel entry is then the hook-held state AT full-draw string x, which is not points[-1].
        # With an explicit kink_y the over-travel continues the sweep on that same holder.
        cg = design.carriage
        lat = cad.latch
        seat_dx = float(lat.step_string_B[0] - lat.step_pin_lower_B[0])
        ov_end = float(min(cg.rear_stop_x_B + cg.hx, cg.rear_stop_x_B + seat_dx))
        band = design.plates_sliders.plate_y_band
        ky_ov = float(max(abs(band[0]), abs(band[1]))) if kink_y is None else ky_sweep
        r_ov = pin_r if kink_y is None else r_sweep
        if kink_y is None and hook_seat is not None:  # STR-SEAT: the sliders seat
            ky_ov, r_ov = float(hook_seat[0]), float(hook_seat[1])
        same_ov = (ky_ov, r_ov) == (ky_sweep, r_sweep)
        full_string_x = float(load_pin_x) - pin_r
        px_sw = float(load_pin_x) if r_sweep == pin_r else full_string_x + r_sweep  # full-draw arc x, sweep holder
        px_ov = float(load_pin_x) if r_ov == pin_r else full_string_x + r_ov  # full-draw arc x, hook holder
        ov_pts: list[DrawPoint] = []
        ov_note = ""
        x_o = solved_x[0][1] if solved_x and abs(solved_x[0][0] - full_string_x) < 1e-9 else None
        ref_phi = pts_sorted[-1].phi_deg
        if x_o is None:
            ov_note = "full draw did not converge; no over-travel solved"
        elif ov_end >= full_string_x - 1e-9:
            ov_note = (f"no over-travel: rear stop {cg.rear_stop_x_B:.3f} + seat puts the string at {ov_end:.3f}, "
                       f"not behind full draw {full_string_x:.3f}")
            x_o = None
        elif not same_ov:
            x_o = to_kink(x_o, px_sw, ky_sweep, ky_ov, r_sweep, r_ov)
            if x_o is None:
                ov_note = f"no solution with the string bent at y {ky_ov:.3f} at full draw; no over-travel solved"
            else:
                st = eval_state(x_o, px_ov, post_tgt, ky_ov, r_ov)
                pt = unwrap_to(make_point(st, px_ov, brace_x, r_ov), ref_phi)
                ref_phi = pt.phi_deg
                ov_pts.append(pt)
        if x_o is not None:
            s_cur = full_string_x
            h = float(sv.draw_step_mm)
            h_min = h / 8.0
            while s_cur > ov_end + 1e-9:
                s_tgt = max(ov_end, s_cur - h)
                xn, info, ier, _ = fsolve(eqs, x_o, args=(s_tgt + r_ov, lp_tgt, ls_tgt, post_tgt, ky_ov, r_ov),
                                          full_output=True)
                if not converged(info, ier):
                    if h > h_min * 1.05:
                        h /= 2.0
                        continue
                    ov_note = f"over-travel stopped: no converged solution past string x {s_cur:.3f}"
                    break
                x_o = xn
                st = eval_state(x_o, s_tgt + r_ov, post_tgt, ky_ov, r_ov)
                pt = unwrap_to(make_point(st, s_tgt + r_ov, brace_x, r_ov), ref_phi)
                ref_phi = pt.phi_deg
                ov_pts.append(pt)
                if same_ov:
                    solved_x.append((float(s_tgt), np.array(x_o, dtype=float)))
                s_cur = s_tgt
            if not ov_note:
                ov_note = (f"solved to string x {ov_end:.3f} = rear stop {cg.rear_stop_x_B:.3f} + "
                           f"min(carriage.hx {cg.hx:.3f}, latch_contact seat dx {seat_dx:.3f}), "
                           f"string bent at y {ky_ov:.3f}")

        # 4b. STR-12 rework (audit STR-12.1 finding 1): the whole draw with the string on the hook plates.
        # During cocking the carriage hooks hold the string from the brace to the rear stop, so the hand force
        # over the draw follows this curve, not `points` (string bent at the CAD Load kink). Same string
        # lengths, same holder as the over-travel (outer face of plate_y_band), solved exactly at the string x
        # of every entry of `points`, marched forward from the hook-held full-draw state; its full-draw entry is
        # the same state as overtravel_points[0]. Added after everything above, which does not depend on it.
        # With an explicit kink_y, `points` are already on that holder and the list stays empty.
        hook_pts: list[DrawPoint] = []
        if kink_y is not None:
            hook_note = f"not solved: kink_y {ky_sweep:.3f} given, `points` are on that holder"
        elif not solved_x or abs(solved_x[0][0] - full_string_x) > 1e-9:
            hook_note = "not solved: full draw did not converge"
        else:
            x_h = to_kink(np.array(solved_x[0][1], dtype=float), px_sw, ky_sweep, ky_ov, r_sweep, r_ov)
            hook_note = ""
            if x_h is None:
                hook_note = f"not solved: no solution with the string bent at y {ky_ov:.3f} at full draw"
            s_prev = full_string_x
            for p in (reversed(pts_sorted) if x_h is not None else []):  # full draw -> brace
                sx = float(p.string_x_B)
                px_h = float(p.pin_x_B) if r_ov == r_sweep else sx + r_ov  # exact when the radius is unchanged
                if abs(sx - s_prev) > 1e-12:
                    xn, info, ier, _ = fsolve(eqs, x_h, args=(px_h, lp_tgt, ls_tgt, post_tgt, ky_ov, r_ov),
                                              full_output=True)
                    if not converged(info, ier):
                        xn = march(x_h, s_prev, sx, ky_ov, r_ov)
                    if xn is None:
                        hook_note = f"stopped: no converged solution forward of string x {s_prev:.3f}"
                        break
                    x_h = xn
                st = eval_state(x_h, px_h, post_tgt, ky_ov, r_ov)
                hook_pts.append(make_point(st, px_h, brace_x, r_ov))
                s_prev = sx
            hook_pts = sorted(hook_pts, key=lambda r: r.draw_mm)
            ref = {round(p.string_x_B, 9): p.phi_deg for p in pts_sorted}
            hook_pts = [unwrap_to(p, ref.get(round(p.string_x_B, 9), p.phi_deg)) for p in hook_pts]
            if hook_pts and not hook_note:
                hook_note = (f"brace -> full draw at the {len(hook_pts)} string x of `points`, string bent at y "
                             f"{ky_ov:.3f} (outer face of plates_sliders.plate_y_band, as the over-travel)")

        # 5. STR-09: exact probes at requested string positions, on the holder of the sweep (ky_sweep)
        probes: list[DrawPoint | None] = []
        same_holder = pts_sorted + (ov_pts if same_ov else [])
        for sx in probe_string_xs or []:
            sx = float(sx)
            if not solved_x or sx < ov_end - 1e-9 or sx > brace_x:
                probes.append(None)
                continue
            j = int(np.argmin([abs(sx - s0) for s0, _ in solved_x]))
            xn = march(solved_x[j][1], solved_x[j][0], sx, ky_sweep, r_sweep)
            if xn is None:
                probes.append(None)
                continue
            st = eval_state(xn, sx + r_sweep, post_tgt, ky_sweep, r_sweep)
            k = int(np.argmin([abs(sx - p.string_x_B) for p in same_holder]))
            probes.append(unwrap_to(make_point(st, sx + r_sweep, brace_x, r_sweep), same_holder[k].phi_deg))

        # Downsample cam polylines for UI rendering (~150 points max)
        stride1 = max(1, len(p1) // 120)
        p1_ui = [[round(float(x), 3), round(float(y), 3)] for x, y in p1[::stride1]]
        if p1_ui[-1] != [round(float(p1[-1, 0]), 3), round(float(p1[-1, 1]), 3)]:
            p1_ui.append([round(float(p1[-1, 0]), 3), round(float(p1[-1, 1]), 3)])
        stride2 = max(1, len(p2) // 100)
        p2_ui = [[round(float(x), 3), round(float(y), 3)] for x, y in p2[::stride2]]
        if p2_ui[-1] != [round(float(p2[-1, 0]), 3), round(float(p2[-1, 1]), 3)]:
            p2_ui.append([round(float(p2[-1, 0]), 3), round(float(p2[-1, 1]), 3)])

        out = DrawForceOutput(
            Lp0_mm=float(lp0),
            Ls0_mm=float(ls0),
            Lp_mm=float(lp_tgt),
            Ls_mm=float(ls_tgt),
            EI_2limbs_Nmm2=float(ei),
            brace=brace,
            points=pts_sorted,
            peak_hook_N=peak_hook,
            stored_energy_J=stored_energy_j,
            work_hook_J=work_hook_j,
            work_energy_diff_J=work_diff,
            peak_strain_pct=peak_strain,
            peak_sigma_MPa=peak_sigma,
            stroke_mm=stroke,
            cam_rotation_deg=cam_rot,
            cam_primary_local_xy=p1_ui,
            cam_secondary_local_xy=p2_ui,
            overtravel_points=ov_pts,
            overtravel_end_string_x_B=ov_end,
            overtravel_note=ov_note,
            kink_y_B=ky_sweep,
            overtravel_kink_y_B=ky_ov,
            string_length_kink_y_B=ky_len,
            hook_points=hook_pts,
            hook_note=hook_note,
            hook_kink_y_B=ky_ov if hook_pts else None,
            kink_r_mm=r_sweep,
            overtravel_kink_r_mm=r_ov,
        )
        if str_st is not None:
            out = StretchedDrawForceOutput(**dict(out), string_stretch=str_st)

        lim = design.limits
        strain_status = (
            "FAIL"
            if peak_strain > lim.limb_strain_fail_pct
            else ("WARN" if peak_strain > lim.limb_strain_warn_pct else "PASS")
        )
        checks = [
            CheckResult(
                id="draw_strain",
                sim=self.name,
                name="Peak limb surface strain",
                value=round(peak_strain, 3),
                limit=lim.limb_strain_fail_pct,
                unit="%",
                margin=round(lim.limb_strain_fail_pct - peak_strain, 3),
                status=strain_status,
                validation_level="simulated",
                fix_id="#32",
                note=("Geometry-only strain; independent of E." if stretch is None else
                      f"Strings stretch, EA {stretch.ea_primary_N / 1000.0:g} kN assumed: the strain depends a little on E and on it."),
            ),
            CheckResult(
                id="draw_brace_tension",
                sim=self.name,
                name="Brace primary tension (no slack)",
                value=round(brace.Tp_N, 1),
                limit=0.0,
                unit="N",
                margin=round(brace.Tp_N, 1),
                status="PASS" if brace.Tp_N > 0.0 else "FAIL",
                # STR-06: a computed force is a simulation whatever the provenance of E; E's provenance is
                # reported through core.calibration check_inputs and in the note (SUP 2026-12-01 06:55)
                validation_level="simulated",
                fix_id="#29",
                # TWIN-MEAS: a measured E names its bench test; an assumed one keeps the old note word for word
                note=(f"Forces use E={ls.E_GPa} GPa (measured; 12-09 bench test, docs/tests/limb_bending_2026-12-09.md)."
                      if ls.E_provenance == "measured" and ls.E_GPa == 35.0 else
                      f"Forces use E={ls.E_GPa} GPa (measured; source in the run's calibration items)."
                      if ls.E_provenance == "measured" else
                      f"Forces use E={ls.E_GPa} GPa ({ls.E_provenance}; hang test #33 pending)."),
            ),
            CheckResult(
                id="draw_brace_cable_tension",
                sim=self.name,
                name="Brace secondary (cable) tension (no slack)",
                value=round(brace.Ts_N, 1),
                limit=0.0,
                unit="N",
                margin=round(brace.Ts_N, 1),
                status="PASS" if brace.Ts_N > 0.0 else "FAIL",
                validation_level="simulated",  # STR-06, as draw_brace_tension
                fix_id="#29",
                note="Slack rule applies to both strings; Ts = -Tp*dp/ds at brace (STR-01).",
            ),
            CheckResult(
                id="draw_work_energy",
                sim=self.name,
                name="Work-energy conservation |W_hook - dU|",
                value=round(work_diff, 3),
                limit=0.5,
                unit="J",
                margin=round(0.5 - work_diff, 3),
                status="PASS" if work_diff < 0.5 else "FAIL",
                validation_level="simulated",
            ),
        ]
        extras = None
        if root_m is not None:
            extras = dict(
                brace=b_st["root"],
                points=[extras_by_id.get(id(p)) for p in pts_sorted],
                overtravel=[extras_by_id.get(id(p)) for p in ov_pts],
                probes=[None if p is None else extras_by_id.get(id(p)) for p in probes],
                n_root_elements=root_m.ne,
                s_junction=float(root.s_junction),
            )
        return out, checks, probes, extras


def twin_root_option() -> RootOption:
    """LIMB-TWIN: the root of design.limbs_strings.root_model 'crown_tpu': STR-REPOSE's crown_tpu case (f_R300e crown,
    pre-squeezed TPU pad E 30 MPa assumed, flat n +2.000, 7.5 thick, 5.0 wide; root segment to s 22)."""
    from px2_twin.sims.draw_force.crown import CrownR300e

    return RootOption(geometry=CrownR300e(), tpu_E_MPa=30.0)


def limb_frame_cad(design: DesignSpec, cad: CadSnapshot) -> CadSnapshot:
    """LIMB-TWIN: the snapshot in the limb frame draw_force solves for this design, for the mass models placed on
    draw_force's poses (shot_energy, bolt, shot_dynamics). With limbs_strings.root_model 'crown_tpu' draw_force runs on
    the CAD tip grip (TipGrip: free 212, axle (10, 7.86)), so its free-length end, from which the tip-rest CoM and the
    rigid limb tip are measured, is 30 mm further along the limb than the snapshot's (free 182, axle (40, 7.76)): the
    same parts, the same axle, measured from the end draw_force really has. 'rigid': the snapshot unchanged."""
    if getattr(design.limbs_strings, "root_model", "rigid") != "crown_tpu":
        return cad
    tip = TipGrip()
    limb = cad.limb.model_copy(update={"free_length_mm": float(tip.free_length_mm),
                                       "axle_offset_local": tuple(float(v) for v in tip.axle_offset_local)})
    return cad.model_copy(update={"limb": limb})


def _root_diag_tab(d_t: tuple, p_comp: float, s_arr, m_arr, ei: float, ea: float, t: float, nl: int,
                   clamp: np.ndarray, th0: float) -> dict:
    """LIMB-TWIN session 6: the part of _root_diag the builds read (root energy, root strain, root points), from the
    root table's values at this state (root_table.RootTable.eval_diag); same formulas as _root_diag. The contact
    forces and positions are not tabulated: the root studies (run_with(root=...)) keep the exact _root_diag."""
    from px2_twin.sims.draw_force.root_table import DIAG_S

    energy, m_root_max, w_q = d_t
    strain_root = m_root_max * (t / 2.0) / ei * 100.0
    am_f = np.abs(np.asarray(m_arr))
    kf = int(np.argmax(am_f))
    t0 = np.array([math.cos(th0), math.sin(th0)])
    n0 = np.array([-math.sin(th0), math.cos(th0)])
    limb_xy_root = []
    for sq, wq in zip(DIAG_S, w_q):
        p = clamp + t0 * sq + n0 * float(wq)
        limb_xy_root.append([round(float(p[0]), 2), round(float(p[1]), 2)])
    return dict(
        diagnostics="tabulated (root_table)",
        U_root_J=float(energy) * 2.0 / 1000.0,
        strain_root_pct=strain_root,
        strain_total_root_pct=(m_root_max * (t / 2.0) / ei + abs(p_comp) / ea) * 100.0,
        moment_root_max_Nmm_per_limb=m_root_max / nl,
        strain_free_max_pct=float(am_f[kf]) * (t / 2.0) / ei * 100.0,
        s_free_max=float(s_arr[kf]),
        axial_comp_N_per_limb=float(p_comp) / nl,
        limb_xy_root=limb_xy_root,
    )


def _root_diag(root_m: RootModel, rs: dict, s_arr, m_arr, ei: float, ea: float, e_mpa: float, t: float, nl: int,
               clamp: np.ndarray, th0: float) -> dict:
    """STR-10: diagnostics of the root segment for one solved state. 'per limb' values are for one of the
    nl limbs of a cam; strains are E-free (geometry only) when the cushion is off."""
    g = root_m.opt.geometry
    s_nodes = root_m.s
    am = np.abs(rs["m_stat"])  # |M| by statics at the nodes and at every contact force, both limbs
    s_e = rs["s_eval"]
    k = int(np.argmax(am))
    m_root_max = float(am[k])
    s_root_max = float(s_e[k])
    p_comp = float(rs["p_comp"])
    strain_root = m_root_max * (t / 2.0) / ei * 100.0
    strain_total_root = (m_root_max * (t / 2.0) / ei + abs(p_comp) / ea) * 100.0
    cr = rs["crown"]
    s_c = cr["s"] if cr["R"] > 0 else float("nan")
    s_c_sec = cr["s_section"] if cr["R"] > 0 else float("nan")
    inside = s_e <= (s_c_sec if np.isfinite(s_c_sec) else g.crown_apex_s)
    m_hold = float(am[inside].max()) if inside.any() else 0.0
    th = rs["th"]
    w = rs["w"]
    rot_c = math.degrees(math.atan(float(np.interp(s_c_sec, s_nodes, th)))) if np.isfinite(s_c) else float("nan")
    lo, hi = g.crown_face_s()
    on_blend = bool(np.isfinite(s_c) and (cr["s_max"] > hi or cr["s_min"] < lo))
    zs = np.linspace(g.screw_head_s[0], g.screw_head_s[1], 23)
    th_z = np.interp(zs, s_nodes, th)
    plus_face = np.interp(zs, s_nodes, w) + (t / 2.0) * np.sqrt(1.0 + th_z**2)  # +n face at abscissa zs
    am_f = np.abs(np.asarray(m_arr))
    kf = int(np.argmax(am_f))
    peak_free = float(am_f[kf]) * (t / 2.0) / ei * 100.0
    if peak_free >= strain_root:
        s_peak, where = float(s_arr[kf]), "free span"
    else:
        s_peak, where = s_root_max, "root segment"
    t0 = np.array([math.cos(th0), math.sin(th0)])
    n0 = np.array([-math.sin(th0), math.cos(th0)])
    limb_xy_root = []
    for sq in (0.0, 5.0, 10.0, 15.0, 20.0):
        if sq >= s_nodes[-1]:
            continue
        p = clamp + t0 * sq + n0 * float(np.interp(sq, s_nodes, w))
        limb_xy_root.append([round(float(p[0]), 2), round(float(p[1]), 2)])
    per = 1.0 / nl
    prof = None
    if root_m.opt.record_profile:  # STR-08: raw root state for the contact study (both limbs of a cam)
        prof = dict(s=[float(x) for x in s_nodes], w=[float(x) for x in w], th=[float(x) for x in th],
                    s_eval=[float(x) for x in s_e], m_stat=[float(x) for x in rs['m_stat']], p_comp=p_comp,
                    contacts=[list(c_) for c_ in rs['contacts']], ei=float(ei), ea=float(ea), nl=int(nl))
    out_d = dict(
        U_root_J=float(rs["energy"]) * 2.0 / 1000.0,
        strain_root_pct=strain_root,
        strain_total_root_pct=strain_total_root,
        strain_holder_pct=m_hold * (t / 2.0) / ei * 100.0,
        s_root_moment_max=s_root_max,
        moment_root_max_Nmm_per_limb=m_root_max * per,
        strain_free_max_pct=peak_free,
        s_free_max=float(s_arr[kf]),
        peak_strain_s=s_peak,
        peak_strain_where=where,
        rear_R_N_per_limb=rs["rear"]["R"] * per,
        rear_s=rs["rear"]["s"],
        rear_s_range=(rs["rear"]["s_min"], rs["rear"]["s_max"]),
        crown_R_N_per_limb=cr["R"] * per,
        crown_s=s_c,
        crown_s_range=(cr["s_min"], cr["s_max"]),
        crown_s_section=s_c_sec,
        crown_on_blend=on_blend,
        cushion_R_N_per_limb=rs["cushion"]["R"] * per,
        screw_R_N_per_limb=rs["screw"]["R"] * per,
        root_rotation_deg=rot_c,
        junction_rotation_deg=math.degrees(math.atan(float(th[-1]))),
        junction_w_mm=float(w[-1]),
        w_at_s0_mm=float(np.interp(0.0, s_nodes, w)),
        shorten_mm=float(rs["shorten"]),
        axial_comp_N_per_limb=p_comp * per,
        lift_off_screw_zone_mm=float(plus_face.max() - t / 2.0),
        gap_to_screw_head_mm=float(g.screw_head_n - plus_face.max()),
        limb_xy_root=limb_xy_root,
    )
    if prof is not None:
        out_d['profile'] = prof
    return out_d


SIM = DrawForceSim()

# STR-12 rework 3: what the memo of DrawForceSim._solve assumes unchanged (see _module_pristine)
_PRISTINE_GLOBALS = {k: v for k, v in globals().items()
                     if not k.startswith("__") and k not in ("_SOLVE_MEMO", "_SOLVE_MEMO_MAX")}
_PRISTINE_CLASS = dict(vars(DrawForceSim))


def _module_pristine() -> bool:
    """True when no module-level name of draw_force.sim and no DrawForceSim attribute was replaced since import
    (a swap, e.g. string_opt.mesh_track.primary_track('mesh'), changes the solve without changing its inputs)."""
    g = globals()
    if any(g.get(k) is not v for k, v in _PRISTINE_GLOBALS.items()):
        return False
    c = vars(DrawForceSim)
    return len(c) == len(_PRISTINE_CLASS) and all(c.get(k) is v for k, v in _PRISTINE_CLASS.items())
