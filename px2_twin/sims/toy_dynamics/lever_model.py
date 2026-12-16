"""TOY-LEVER-REF: the cocking lever let go under load, reduced to one coordinate and stepped by THE_SCHEME.

The Python reference of Play mode's live lever (docs/twin/TOY_PLAN.md section 0, run2/specs/TOY-LEVER-REF.md). The
browser port (TOY-LEVER) is tested against ``lever_step`` step for step, so the step is scalar arithmetic in a fixed
order on uniform tables (index = (x - x0) * inv, linear), with no numpy inside it. Not registered in the sim DAG.

Coordinate: the lever angle theta (rad, |atan2| of the crank tip about the pivot, as carriage_statics), increasing
towards the rear stop (the pulling sense). Equation (Lagrange, T = 1/2 I(theta) theta_dot^2):

    I theta_ddot + 1/2 I' theta_dot^2 = Qc + Q_friction + Q_hand

- I(theta) = lever (CAD, about the pivot) + midarm (its real plane motion) + carriage with its sliders (translation
  and tilt) + the bow referred to the hooks, M_bow(s) (ds/dtheta)^2, M_bow from the shot family (BAL-01 bodies,
  referred_bow_mass_beta: mu(beta) (dbeta/ds)^2 + the string's own term). Masses: CAD export (STL x density,
  assumed). The bow term is zero on the stow range (string off the hooks).
- Qc = minus the mean of carriage_statics' pulling and returning lever torques, Qf = half their difference (>= 0):
  the friction band [Qc - Qf, Qc + Qf] is then exactly the two statics senses (mu |N| in the slots).
- Hand: THE_SCHEME's implicit spring-damper towards the target, force limited to +-150 N at the grip. Assumed (it is
  the user, not the bow).
Tables: two uniform tables on theta, ``hooks`` (catch -> rear stop, string on the hooks) and ``stow`` (stowed ->
catch, no string load), selected by comparing theta with the catch angle. U is the potential of the interpolated Qc
(exact integral of the linear table), so the ledger's stored energy is the work of the table's own torque.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[3]
CAD_DIR = REPO / "data" / "cad_exports" / "2026-12-07_p2"
LEVER_MODEL_VERSION = "1.0.0"

H_STEP_S = 50e-6                # the shipped substep (TOY_PLAN): 20 000 steps per simulated second
HAND_K_N_PER_MM = 25.0          # hand stiffness at the grip (assumed; see handoff Decisions)
HAND_LIMIT_N = 150.0            # the design's hand limit at the grip
N_HOOKS = 1025                  # nodes catch -> rear stop
N_STOW = 257                    # nodes stowed -> catch
SCHEMES = ("baseline", "half")
SHIP_SCHEME = "baseline"        # set from the measured comparison (handoff ## Decisions); the pack carries it
MU_BAND = (0.1, 0.2, 0.3)
INERTIA_BAND = (0.9, 1.1)       # assumed uncertainty of the lever-chain inertia (STL x density, BAL-01 bow bodies)
T_STEP_REL = 3e-3               # T-step: lever flight time and arrival speed
T_PORT_REL = 1e-9
LEDGER_TOL_J = 1e-6

CARRIAGE_GROUPS = ("carriage", "closer_bushings", "front_pin_sliders", "rear_pin_sliders")


# ---------------------------------------------------------------------------------------------------------------
# masses from the CAD export (assumed: STL x material-card density)

def cad_masses(pivot_xz: tuple[float, float]) -> dict[str, Any]:
    """Mass, CoM (x, z in B) and the moment about the lateral axis (B y) of the lever-chain groups, from
    mass_properties_load.json + groups.json (Load configuration = stowed). Lever: about the pivot; others: about
    their own CoM. g, mm, g*mm^2. Every member is listed with its contribution (the sum is shown, not quoted)."""
    groups = json.loads((CAD_DIR / "groups.json").read_text(encoding="utf-8"))["groups"]
    comps = json.loads((CAD_DIR / "mass_properties_load.json").read_text(encoding="utf-8"))["components"]
    px, pz = float(pivot_xz[0]), float(pivot_xz[1])

    def agg(names: tuple[str, ...]) -> dict[str, Any]:
        rows, m, mx, mz = [], 0.0, 0.0, 0.0
        for g in names:
            for mem in groups[g]["members"]:
                c = comps[mem]
                x, _, z = c["com_B_mm"]
                mi = float(c["mass_g"])
                rows.append({"part": mem, "group": g, "mass_g": mi, "com_xz_mm": [x, z],
                             "Iyy_com_gmm2": float(c["inertia_com_B_gmm2"][1][1])})
                m += mi
                mx += mi * x
                mz += mi * z
        cx, cz = mx / m, mz / m
        i_cg = sum(r["Iyy_com_gmm2"] + r["mass_g"] * ((r["com_xz_mm"][0] - cx) ** 2 + (r["com_xz_mm"][1] - cz) ** 2)
                   for r in rows)
        i_piv = sum(r["Iyy_com_gmm2"] + r["mass_g"] * ((r["com_xz_mm"][0] - px) ** 2 + (r["com_xz_mm"][1] - pz) ** 2)
                    for r in rows)
        for r in rows:
            r["Iyy_about_pivot_gmm2"] = r["Iyy_com_gmm2"] + r["mass_g"] * ((r["com_xz_mm"][0] - px) ** 2 +
                                                                          (r["com_xz_mm"][1] - pz) ** 2)
        return {"mass_g": m, "com_xz_mm": [cx, cz], "I_cg_gmm2": i_cg, "I_pivot_gmm2": i_piv, "members": rows}

    return {"lever": agg(("lever",)), "midarm": agg(("midarm",)), "carriage": agg(CARRIAGE_GROUPS),
            "source": "data/cad_exports/2026-12-07_p2 mass_properties_load.json + groups.json (Load = stowed)",
            "provenance": "assumed (STL display tessellation x material-card density, CAD-Z export)",
            "axis": "B y (lateral): moment = Iyy_com + m ((x - x_pivot)^2 + (z - z_pivot)^2)"}


# ---------------------------------------------------------------------------------------------------------------
# kinematics: theta -> carriage, midarm, string draw (the closure of toy_pack / carriage_statics / stow_kinematics)

class LeverKinematics:
    """Positions of the lever chain as functions of theta, on the hooks branch (carriage upright on the straight
    slots, catch -> rear stop) and the stow branch (straight run, then the front pin on the stow arc)."""

    def __init__(self, design: Any, brace_x: float, x_stowed: float, masses: dict[str, Any] | None = None):
        from px2_twin.twin.toy_pack import _stow_geom, lever_manifest

        self.design = design
        cg, lv = design.carriage, design.lever
        self.lv = lever_manifest(design, {})
        self.g = _stow_geom(design, brace_x)
        self.px, self.pz = float(lv.pivot_B[0]), float(lv.pivot_B[1])
        self.r, self.L = float(lv.crank_radius_mm), float(lv.midarm_length_mm)
        self.grip_mm = float(lv.grip_radius_mm)
        self.qx, self.qz, self.zR, self.hx = float(cg.qx), float(cg.qz), float(cg.zR), float(cg.hx)
        self.x_catch = float(self.g["x_catch"])
        self.x_rear = float(cg.rear_stop_x_B)
        self.x_stowed = float(x_stowed)
        self.x_run_end = self.x_catch + float(self.g["run_mm"])
        self.th_catch = self._upright(self.x_catch)["th"]
        self.th_rear = self._upright(self.x_rear)["th"]
        self.th_run_end = self._upright(self.x_run_end)["th"]
        lo, hi = 0.0, float(self.g["arc_rad"])
        for _ in range(200):                      # arc angle whose rear pin is at the stowed x
            mid = 0.5 * (lo + hi)
            if self._arc(mid)["xR"] < self.x_stowed:
                lo = mid
            else:
                hi = mid
        self.ph_stowed = 0.5 * (lo + hi)
        self.th_stowed = self._arc(self.ph_stowed)["th"] if self.x_stowed > self.x_run_end else \
            self._upright(self.x_stowed)["th"]
        self.masses = masses or cad_masses((self.px, self.pz))
        self._local_frames()

    # -- elementary poses
    def _joint(self, qx: float, qz: float) -> tuple[float, float]:
        dx, dz = qx - self.px, qz - self.pz
        d = math.hypot(dx, dz)
        a = (self.r * self.r - self.L * self.L + d * d) / (2.0 * d)
        h = math.sqrt(max(self.r * self.r - a * a, 0.0))
        ex, ez = dx / d, dz / d
        c1 = (self.px + a * ex - h * ez, self.pz + a * ez + h * ex)
        c2 = (self.px + a * ex + h * ez, self.pz + a * ez - h * ex)
        return c1 if c1[1] < c2[1] else c2

    def _pose(self, xR: float, tilt: float) -> dict[str, Any]:
        c, s = math.cos(tilt), math.sin(tilt)
        qx = self.qx * c - self.qz * s + xR
        qz = self.qx * s + self.qz * c + self.zR
        j = self._joint(qx, qz)
        th = abs(math.atan2(j[1] - self.pz, j[0] - self.px))
        return {"xR": xR, "tilt": tilt, "q": (qx, qz), "J": j, "th": th}

    def _upright(self, xR: float) -> dict[str, Any]:
        return self._pose(xR, 0.0)

    def _arc(self, ph: float) -> dict[str, Any]:
        from px2_twin.twin.toy_pack import _stow_arc

        _, _, d2x, tilt = _stow_arc(self.design, self.g, ph)
        return self._pose(float(d2x), float(tilt))

    def pose(self, th: float, branch: str) -> dict[str, Any]:
        """The pose at lever angle th on a branch ('hooks' or 'stow'); each branch is extended a little past its
        ends (for derivatives at the table ends)."""
        if branch == "hooks" or (branch == "stow" and th >= self.th_run_end):
            lo, hi = (self.x_rear - 15.0, self.x_catch + 15.0) if branch == "hooks" else \
                (self.x_catch - 15.0, self.x_run_end)
            for _ in range(100):
                mid = 0.5 * (lo + hi)
                if self._upright(mid)["th"] > th:
                    lo = mid
                else:
                    hi = mid
            return self._upright(0.5 * (lo + hi))
        lo, hi = 0.0, float(self.g["arc_rad"]) + 0.05
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if self._arc(mid)["th"] > th:
                lo = mid
            else:
                hi = mid
        return self._arc(0.5 * (lo + hi))

    # -- bodies
    def _local_frames(self) -> None:
        """CoM of the midarm in its own frame (origin the crank tip J, x along J -> q) and of the carriage in the
        carriage frame C, from the CAD Load pose (= stowed)."""
        p = self.pose(self.th_stowed, "stow")
        jx, jz = p["J"]
        qx, qz = p["q"]
        phi = math.atan2(qz - jz, qx - jx)
        gx, gz = self.masses["midarm"]["com_xz_mm"]
        c, s = math.cos(phi), math.sin(phi)
        self.mid_local = ((gx - jx) * c + (gz - jz) * s, -(gx - jx) * s + (gz - jz) * c)
        cx, cz = self.masses["carriage"]["com_xz_mm"]
        c, s = math.cos(p["tilt"]), math.sin(p["tilt"])
        dx, dz = cx - p["xR"], cz - self.zR
        # B = (lx c - lz s + xR, lx s + lz c + zR)  ->  local = R^T (B - origin)
        self.car_local = (dx * c + dz * s, -dx * s + dz * c)
        self.midarm_length_check_mm = math.hypot(qx - jx, qz - jz)

    def bodies(self, th: float, branch: str) -> dict[str, float]:
        p = self.pose(th, branch)
        jx, jz = p["J"]
        qx, qz = p["q"]
        phi = math.atan2(qz - jz, qx - jx)
        c, s = math.cos(phi), math.sin(phi)
        lx, lz = self.mid_local
        gx, gz = jx + lx * c - lz * s, jz + lx * s + lz * c
        c, s = math.cos(p["tilt"]), math.sin(p["tilt"])
        ax, az = self.car_local
        cx, cz = ax * c - az * s + p["xR"], ax * s + az * c + self.zR
        return {"xR": p["xR"], "tilt": p["tilt"], "phi": phi, "gx": gx, "gz": gz, "cx": cx, "cz": cz}


# ---------------------------------------------------------------------------------------------------------------
# inertia

class LeverInertia:
    """I(theta) in kg m^2 and its parts. mbow(s_mm) -> (g, dg/dmm): the bow referred to the string at draw s."""

    E1 = 1e-5   # rad, central difference of positions

    def __init__(self, kin: LeverKinematics, mbow):
        self.kin, self.mbow = kin, mbow
        m = kin.masses
        self.I_lever = m["lever"]["I_pivot_gmm2"] * 1e-9
        self.m_mid, self.I_mid = m["midarm"]["mass_g"] * 1e-3, m["midarm"]["I_cg_gmm2"] * 1e-9
        self.m_car, self.I_car = m["carriage"]["mass_g"] * 1e-3, m["carriage"]["I_cg_gmm2"] * 1e-9

    def rates(self, th: float, branch: str) -> dict[str, float]:
        """Velocity ratios per rad of lever (m/rad, rad/rad) and the second derivative of the draw."""
        e = self.E1
        a, b, c = self.kin.bodies(th + e, branch), self.kin.bodies(th - e, branch), self.kin.bodies(th, branch)
        d = {k: (a[k] - b[k]) / (2.0 * e) for k in a}
        d2x = (a["xR"] - 2.0 * c["xR"] + b["xR"]) / (e * e)
        return {"dG": math.hypot(d["gx"], d["gz"]) * 1e-3, "dphi": d["phi"], "dC": math.hypot(d["cx"], d["cz"]) * 1e-3,
                "dtilt": d["tilt"], "sp": -d["xR"] * 1e-3, "spp": -d2x * 1e-3, "xR": c["xR"]}

    def parts(self, th: float, branch: str) -> dict[str, float]:
        r = self.rates(th, branch)
        out = {"lever": self.I_lever, "midarm": self.m_mid * r["dG"] ** 2 + self.I_mid * r["dphi"] ** 2,
               "carriage": self.m_car * r["dC"] ** 2 + self.I_car * r["dtilt"] ** 2, "bow": 0.0, "Mb_kg": 0.0,
               "dMb_kg_per_m": 0.0, "sp": r["sp"], "spp": r["spp"], "xR": r["xR"]}
        if branch == "hooks":
            s_mm = self.kin.x_catch - r["xR"]
            mb, dmb = self.mbow(max(s_mm, 0.0))
            out["Mb_kg"], out["dMb_kg_per_m"] = mb * 1e-3, dmb
            out["bow"] = out["Mb_kg"] * r["sp"] ** 2
        out["I"] = out["lever"] + out["midarm"] + out["carriage"] + out["bow"]
        return out

    def I(self, th: float, branch: str) -> float:
        return self.parts(th, branch)["I"]


def bow_mass_function(setup: Any):
    """M(s): the bow referred to the nock on the shot family (g, both sides), mu(beta) (dbeta/ds)^2 + m_str(s), and
    its slope (g/mm == kg/m). From the family's points (referred_bow_mass_beta, dbeta/ds = H / (2 Tp) of each static
    state, as family_beta integrates it), shape-preserving cubic in s."""
    from scipy.interpolate import PchipInterpolator

    from px2_twin.sims.shot_dynamics.model import family_beta

    fam = setup.family
    family_beta(fam)                                  # raises if the family is not monotone
    dbds = np.r_[0.0, fam.H[1:] / (2.0 * fam.Tp[1:])]  # dbeta/ds = sigma, draw_force's static lever ratio (exact)
    mu = np.asarray(sum(np.asarray(v, float) for v in fam.mu_beta_terms.values()), float)
    m = mu * dbds ** 2 + np.asarray(fam.m_str, float)
    p = PchipInterpolator(fam.s, m)
    dp = p.derivative()
    smax = float(fam.s[-1])

    def f(s_mm: float) -> tuple[float, float]:
        s_ = min(max(s_mm, 0.0), smax)
        return float(p(s_)), float(dp(s_))

    f.s_max = smax
    f.values = (fam.s.copy(), m)
    return f


# ---------------------------------------------------------------------------------------------------------------
# the step (THE_SCHEME): scalar arithmetic, fixed order, uniform tables. This is what the browser port copies.

class Tables:
    """The pack's two tables as plain Python lists (what the step reads)."""

    def __init__(self, pack: dict[str, Any], mu: float | None = None, inertia_scale: float = 1.0,
                 hand_scale: float = 1.0):
        c = pack["manifest"]["constants"]
        self.th_catch, self.th_stow, self.th_rear = c["catch_rad"], c["stow_stop_rad"], c["rear_stop_rad"]
        self.grip_m = c["grip_radius_m"]
        self.K = c["hand_K_Nm_per_rad"] * hand_scale
        self.tau_max = c["hand_limit_N"] * self.grip_m
        self.scheme = c["scheme"]
        sfx = "" if mu is None or abs(mu - c["mu"]) < 1e-12 else f"_mu{mu:g}"
        self.t = {}
        for name in ("hooks", "stow"):
            tab = pack["tables"][name]
            xs = tab["x"]["values"]
            cols = tab["columns"]
            n = len(xs)
            qc = list(cols["Qc_Nm" + sfx]["values"]) if ("Qc_Nm" + sfx) in cols else list(cols["Qc_Nm"]["values"])
            qf = list(cols["Qf_Nm" + sfx]["values"]) if ("Qf_Nm" + sfx) in cols else list(cols["Qf_Nm"]["values"])
            hcell = (xs[-1] - xs[0]) / (n - 1)
            u = [0.0] * n                     # potential of the interpolated Qc (exact integral of the linear table)
            for i in range(1, n):
                u[i] = u[i - 1] - 0.5 * (qc[i - 1] + qc[i]) * hcell
            self.t[name] = {"x0": xs[0], "inv": (n - 1) / (xs[-1] - xs[0]), "n": n, "h": hcell,
                            "I": [v * inertia_scale for v in cols["I_kgm2"]["values"]], "Qc": qc, "Qf": qf, "U": u}
        # the hooks table starts at the catch: its potential is offset so that U is continuous (stow U = 0)
        self.U_offset_hooks = 0.0


def _look(T: dict[str, Any], x: float) -> tuple[int, float]:
    u = (x - T["x0"]) * T["inv"]
    n1 = T["n"] - 1
    if u <= 0.0:
        return 0, 0.0
    if u >= n1:
        return n1 - 1, 1.0
    i = int(u)
    return i, u - i


def _tab(P: Tables, x: float) -> dict[str, Any]:
    return P.t["hooks"] if x >= P.th_catch else P.t["stow"]


def lookup(P: Tables, x: float) -> tuple[float, float, float, float]:
    """I, I', Qc, Qf at x (one index computation, linear). I' is the slope of the I table in the cell: the exact
    derivative of the interpolated I, so 1/2 I' w^2 is consistent with the kinetic energy 1/2 I w^2 the ledger keeps."""
    T = _tab(P, x)
    i, a = _look(T, x)
    b = 1.0 - a
    i0, i1 = T["I"][i], T["I"][i + 1]
    return (i0 * b + i1 * a, (i1 - i0) * T["inv"], T["Qc"][i] * b + T["Qc"][i + 1] * a,
            T["Qf"][i] * b + T["Qf"][i + 1] * a)


def potential(P: Tables, x: float) -> float:
    """Stored energy of the scheme's conservative torque: U(x) = -integral of the linear Qc table (J)."""
    T = _tab(P, x)
    i, a = _look(T, x)
    q0, q1 = T["Qc"][i], T["Qc"][i + 1]
    return T["U"][i] - (q0 * a + 0.5 * (q1 - q0) * a * a) * T["h"]


def inertia_at(P: Tables, x: float, table: str | None = None) -> float:
    T = P.t[table] if table else _tab(P, x)
    i, a = _look(T, x)
    return T["I"][i] * (1.0 - a) + T["I"][i + 1] * a


def new_state(P: Tables, th: float, w: float = 0.0) -> dict[str, Any]:
    th = min(max(th, P.th_stow), P.th_rear)
    e = 0.5 * inertia_at(P, th) * w * w + potential(P, th)
    return {"th": th, "w": w, "t": 0.0, "n": 0, "E": e, "E0": e, "W_hand": 0.0, "E_fric": 0.0, "E_stop": 0.0,
            "E_bow": 0.0, "E_pick": 0.0, "E_num": 0.0, "E_created": 0.0, "tau": 0.0, "events": []}


def lever_step(P: Tables, s: dict[str, Any], h: float, target: float | None, scheme: str | None = None) -> float:
    """One fixed substep of THE_SCHEME. ``target``: the hand's target angle (rad) or None (released: K = 0).
    ``scheme``: 'baseline' (tables at x, x += h v_new) or 'half' (tables at x + h v / 2, x += h (v + v_new) / 2).
    Updates ``s`` in place and returns the hand torque (N m, + = pulling)."""
    scheme = scheme or P.scheme
    th, w = s["th"], s["w"]
    xl = th
    if scheme == "half":
        xl = th + 0.5 * h * w
        if xl < P.th_stow:
            xl = P.th_stow
        elif xl > P.th_rear:
            xl = P.th_rear
    # 1. look-ups
    I, dI, Qc, Qf = lookup(P, xl)
    q = Qc - 0.5 * dI * w * w
    # 2. hand
    den = 1.0
    tau = 0.0
    K = P.K
    c = 0.0
    if target is not None:
        c = 2.0 * math.sqrt(K * I)
        dd = 1.0 + h * c / I + h * h * K / I
        w_try = (w + h * (q + K * (target - th)) / I) / dd
        tau = K * (target - th - h * w_try) - c * w_try
        if tau > P.tau_max or tau < -P.tau_max:
            tau = P.tau_max if tau > 0.0 else -P.tau_max
            w_free = w + h * (q + tau) / I
        else:
            den = dd
            w_free = w_try
    else:
        w_free = w + h * q / I
    # 3. friction: a limit on the speed change
    j = h * Qf / (I * den)
    if abs(w_free) <= j:
        w_new = 0.0
    else:
        w_new = w_free - j if w_free > 0.0 else w_free + j
    if den != 1.0:
        tau = K * (target - th - h * w_new) - c * w_new
    # 4. position, stops (clamps)
    if scheme == "half":
        th_new = th + 0.5 * h * (w + w_new)
    else:
        th_new = th + h * w_new
    if th_new == th:
        w_new = 0.0          # a speed that moves the lever by less than float64 resolution in a step is zero
    d_stop = 0.0
    stop = None
    if th_new <= P.th_stow:
        th_new, stop = P.th_stow, "stow_stop"
    elif th_new >= P.th_rear:
        th_new, stop = P.th_rear, "rear_stop"
    if stop is not None:
        # the arriving energy: the kinetic energy at the stop, never more than the step had available
        d_stop = 0.5 * inertia_at(P, th_new) * w_new * w_new
        avail = s["E"] + tau * (th_new - th) - Qf * abs(th_new - th) - potential(P, th_new)
        if d_stop > avail:
            d_stop = avail if avail > 0.0 else 0.0
        s["events"].append((stop, s["t"] + h, d_stop, w_new))
        w_new = 0.0
    # 5. events: the catch (string reaches brace / the hooks pick the string up)
    d_bow = 0.0
    d_pick = 0.0
    tc = P.th_catch
    if th >= tc > th_new:
        ih, is_ = inertia_at(P, tc, "hooks"), inertia_at(P, tc, "stow")
        d_bow = 0.5 * (ih - is_) * w_new * w_new          # the bow keeps its own kinetic energy (it rings at brace)
        f = (th - tc) / (th - th_new)
        s["events"].append(("catch", s["t"] + f * h, w_new, 0.5 * is_ * w_new * w_new, d_bow))
    elif th < tc <= th_new:
        ih, is_ = inertia_at(P, tc, "hooks"), inertia_at(P, tc, "stow")
        w_after = w_new * is_ / ih                          # the hooks take up the string at rest: momentum kept
        d_pick = 0.5 * is_ * w_new * w_new - 0.5 * ih * w_after * w_after
        w_new = w_after
        s["events"].append(("pickup", s["t"] + h, w_new, d_pick))
    # 6. ledger: hand work in, friction / stops / bow / pick-up out; the scheme may lose energy, never create it
    dx = th_new - th
    d_w = tau * dx
    d_f = Qf * (dx if dx > 0.0 else -dx)
    budget = s["E"] + d_w - d_f - d_stop - d_bow - d_pick
    u_new = potential(P, th_new)
    i_new = inertia_at(P, th_new)
    e_new = 0.5 * i_new * w_new * w_new + u_new
    if e_new > budget:
        ke = budget - u_new
        if ke > 0.0:
            w_new = math.sqrt(2.0 * ke / i_new) * (1.0 if w_new > 0.0 else -1.0)
            e_new = budget
        else:
            w_new = 0.0
            e_new = u_new
            s["E_created"] += e_new - budget
    s["E_num"] += budget - e_new
    s["W_hand"] += d_w
    s["E_fric"] += d_f
    s["E_stop"] += d_stop
    s["E_bow"] += d_bow
    s["E_pick"] += d_pick
    s["E"] = e_new
    s["th"], s["w"] = th_new, w_new
    s["t"] += h
    s["n"] += 1
    s["tau"] = tau
    return tau


def ledger_residual(s: dict[str, Any]) -> float:
    """Energy now minus (energy at start + hand work - friction - stops - bow - pick-up): <= 0 (J)."""
    return s["E"] - (s["E0"] + s["W_hand"] - s["E_fric"] - s["E_stop"] - s["E_bow"] - s["E_pick"])


# ---------------------------------------------------------------------------------------------------------------
# drivers

def simulate_lever(P: Tables, events: list[tuple[int, str, float | None]], dt: float, n_steps: int,
                   th0: float, scheme: str | None = None, record_every: int = 1) -> dict[str, Any]:
    """Step-stamped events: (step index, 'grab' | 'target' | 'release', value). 'grab' with value None grabs where
    the lever is. Returns the trajectory (every ``record_every`` steps) and the final state."""
    s = new_state(P, th0)
    ev = sorted(events, key=lambda e: e[0])
    k = 0
    target = None
    holding = False
    rec = {"t": [], "th": [], "w": [], "tau": [], "ledger": []}
    for n in range(n_steps):
        while k < len(ev) and ev[k][0] <= n:
            _, kind, val = ev[k]
            if kind == "grab":
                holding, target = True, (s["th"] if val is None else val)
            elif kind == "target":
                target = val
            elif kind == "release":
                holding = False
            k += 1
        lever_step(P, s, dt, target if holding else None, scheme)
        if (n + 1) % record_every == 0:
            rec["t"].append(s["t"])
            rec["th"].append(s["th"])
            rec["w"].append(s["w"])
            rec["tau"].append(s["tau"])
            rec["ledger"].append(ledger_residual(s))
    return {"rec": rec, "state": s}


def _script_target(path: list[tuple[float, float]], t: float) -> float:
    if t <= path[0][0]:
        return path[0][1]
    for (t0, x0), (t1, x1) in zip(path, path[1:]):
        if t <= t1:
            return x0 + (x1 - x0) * (t - t0) / (t1 - t0)
    return path[-1][1]


def run_frames(P: Tables, script: dict[str, Any], fps: float, h: float = H_STEP_S, scale: float = 1.0,
               scheme: str | None = None) -> dict[str, Any]:
    """The browser's frame loop. ``script``: {th0, t_end, grab: [t...], release: [t...], path: [(t, target)]}
    (wall-clock times). The pointer position is read once per frame; grabs and releases carry their own time stamps
    (pointer events do) and apply from the first substep after them. Each frame: frame time x scale accumulated,
    the whole substeps it holds are run, the hand's target ramped linearly across them by their time inside the
    frame, and the drawn angle interpolated between the last two states by the accumulator's remainder."""
    s = new_state(P, script["th0"])
    dt_f = 1.0 / fps
    n_frames = int(round(script["t_end"] * fps))
    grabs, rels = sorted(script.get("grab", [])), sorted(script.get("release", []))
    path = script.get("path") or [(0.0, script["th0"])]

    def held(ts: float) -> bool:
        g = [t for t in grabs if t < ts]
        r = [t for t in rels if t < ts]
        return bool(g) and (not r or r[-1] < g[-1])

    t_prev, tgt_prev = 0.0, _script_target(path, 0.0)
    done = 0
    frames = []
    prev_th = s["th"]
    for k in range(1, n_frames + 1):
        tf = k * dt_f
        tgt_cur = _script_target(path, tf)
        n_target = int(math.floor(tf * scale / h + 1e-9))
        while done < n_target:
            ts = (done + 1) * h / scale
            prev_th = s["th"]
            if held(ts):
                a = (ts - t_prev) / (tf - t_prev)
                lever_step(P, s, h, tgt_prev + (tgt_cur - tgt_prev) * a, scheme)
            else:
                lever_step(P, s, h, None, scheme)
            done += 1
        alpha = tf * scale / h - done
        frames.append((tf, prev_th + (s["th"] - prev_th) * alpha))
        t_prev, tgt_prev = tf, tgt_cur
    return {"state": s, "frames": frames}


# ---------------------------------------------------------------------------------------------------------------
# the tight reference of the same equations, and releases

def reference_release(P: Tables, th0: float, rtol: float = 1e-10) -> dict[str, float]:
    """solve_ivp (rtol 1e-10) of I th'' + 1/2 I' th'^2 = Qc + Qf (moving forward) on the same tables, from rest at
    th0 to the catch; then free flight on the stow table to the stow stop. Same table look-ups as the step."""
    from scipy.integrate import solve_ivp

    tc = P.th_catch

    def f(t, y):
        I, dI, Qc, Qf = lookup(P, y[0])
        fr = Qf if y[1] < 0.0 else -Qf
        return [y[1], (Qc + fr - 0.5 * dI * y[1] * y[1]) / I]

    I0, _, Qc0, Qf0 = lookup(P, th0)
    if Qc0 + Qf0 >= 0.0:
        return {"moves": False}
    ev = lambda t, y: y[0] - tc  # noqa: E731
    ev.terminal, ev.direction = True, -1
    so = solve_ivp(f, [0.0, 2.0], [th0, -1e-12], method="DOP853", events=ev, rtol=rtol, atol=1e-13, max_step=2e-4)
    t_c, w_c = float(so.t_events[0][0]), float(so.y_events[0][0][1])
    ih, is_ = inertia_at(P, tc, "hooks"), inertia_at(P, tc, "stow")
    ev2 = lambda t, y: y[0] - P.th_stow  # noqa: E731
    ev2.terminal, ev2.direction = True, -1
    so2 = solve_ivp(f, [0.0, 2.0], [tc - 1e-13, w_c], method="DOP853", events=ev2, rtol=rtol, atol=1e-13,
                    max_step=2e-4)
    t_s, w_s = float(so2.t_events[0][0]), float(so2.y_events[0][0][1])
    return {"moves": True, "t_catch": t_c, "w_catch": w_c, "ke_lever_catch": 0.5 * is_ * w_c * w_c,
            "ke_bow_catch": 0.5 * (ih - is_) * w_c * w_c, "t_stow": t_c + t_s, "w_stow": w_s,
            "ke_stow": 0.5 * inertia_at(P, P.th_stow) * w_s * w_s}


def release(P: Tables, th0: float, h: float = H_STEP_S, scheme: str | None = None, t_max: float = 0.5,
            hook_check: dict | None = None) -> dict[str, Any]:
    """Let go at rest at th0 and run to the stow stop. Catch time and speed, energies, ledger; with ``hook_check``
    (the hooks table's Fs, sp, spp, Mb columns) the smallest hook force / static string force on the way."""
    s = new_state(P, th0)
    hmin = math.inf
    hmin_th = None
    n = int(t_max / h)
    for _ in range(n):
        th, w = s["th"], s["w"]
        lever_step(P, s, h, None, scheme)
        if hook_check is not None and th >= P.th_catch and s["th"] >= P.th_catch and w != 0.0:
            acc = (s["w"] - w) / h
            T = hook_check
            i, a = _look(T, th)
            g = lambda c: T[c][i] * (1.0 - a) + T[c][i + 1] * a  # noqa: E731
            fs, sp, spp, mb = g("Fs"), g("sp"), g("spp"), g("Mb")
            dmb = (T["Mb"][i + 1] - T["Mb"][i]) * T["inv"] / sp      # dM/ds from the table's own slope
            if fs > 1.0:
                sd = sp * w
                sdd = sp * acc + spp * w * w
                hk = fs + mb * sdd + 0.5 * dmb * sd * sd
                if hk / fs < hmin:
                    hmin, hmin_th = hk / fs, th
        if any(e[0] == "stow_stop" for e in s["events"]) or (s["w"] == 0.0 and s["n"] > 10 and
                                                               s["th"] > P.th_catch):
            break
    out = {"state": s, "ledger": ledger_residual(s), "moves": True}
    cat = [e for e in s["events"] if e[0] == "catch"]
    stp = [e for e in s["events"] if e[0] == "stow_stop"]
    if cat:
        out.update(t_catch=cat[0][1], w_catch=cat[0][2], ke_lever_catch=cat[0][3], ke_bow_catch=cat[0][4])
    else:
        out.update(moves=False, stuck_at=s["th"])
    if stp:
        out.update(t_stow=stp[0][1], ke_stow=stp[0][2], w_stow=stp[0][3])
    if hook_check is not None:
        out.update(hook_ratio_min=hmin, hook_ratio_min_th=hmin_th)
    return out


# ---------------------------------------------------------------------------------------------------------------
# the bake: tables solved from the sims at every node and midpoint (T-grid measured), then the analyses

def _with_mu(design: Any, mu: float) -> Any:
    return design.model_copy(update={"plates_sliders": design.plates_sliders.model_copy(update={"mu": float(mu)})})


def lever_context(name: str) -> dict[str, Any]:
    """The build's design and bow (TOY-TAB's cocking solve, memoised), the shot family (as TwinService builds it),
    the kinematics and inertia."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import _v, build_design, cam_mass_overrides, cam_polylines, load_definition, nock_kink
    from px2_twin.twin.toy_pack import solve_cocking

    raw = solve_cocking(name)
    defn = load_definition(name)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    design = raw["design"]
    t0 = time.perf_counter()
    nky, nkr = nock_kink(defn)
    d2 = build_design(defn)
    setup = family_setup(d2, cad, nky, float(_v(defn, "length_kink_y")), cam_mass_overrides(defn, d2, cad),
                         cam_polylines(defn, d2), nock_kink_r=nkr)
    t_fam = time.perf_counter() - t0
    mbow = bow_mass_function(setup)
    kin = LeverKinematics(design, raw["brace_x"], raw["x_stowed"])
    return {"name": name, "raw": raw, "defn": defn, "cad": cad, "design": design, "setup": setup, "mbow": mbow,
            "kin": kin, "inertia": LeverInertia(kin, mbow), "t_family_s": t_fam, "nock_kink": (nky, nkr)}


def _probe_string(ctx: dict[str, Any], xRs: list[float]) -> list[dict[str, float]]:
    """draw_force solved with the string on the hooks at rear-pin x (TOY-TAB's call): string force and energy.

    TOY-PLAY-FIX: each call runs draw_force's whole sweep (about a minute; cam_polylines turns its memo off), then
    marches every probe on its own from the sweep's nearest solved point (draw_force _solve_raw step 5), so a probe's
    result does not depend on the other probes of the call. The results are kept per rear-pin x in ctx
    ("probe_memo"): an x asked again, or fetched before in a batch (prefetch_statics), costs no sweep and has the
    same bits."""
    from px2_twin.sims.draw_force.sim import DrawForceSim
    from px2_twin.twin.build import _v, cam_polylines

    raw, defn, design = ctx["raw"], ctx["defn"], ctx["design"]
    memo = ctx.setdefault("probe_memo", {})
    hx = float(design.carriage.hx)
    xc = raw["x_catch"]
    want = list(dict.fromkeys(x for x in xRs if x < xc - 1e-9 and x not in memo))
    ub = float(raw["df"]["brace"]["U_J"])
    if not want:
        return [memo.get(x, {"F": 0.0, "U": ub}) for x in xRs]
    sxs = [float(x + hx) for x in want]
    out, probes = DrawForceSim().solve_at_string_x(design, ctx["cad"], sxs,
                                                   length_kink_y=float(_v(defn, "length_kink_y")),
                                                   cam_polylines=cam_polylines(defn, design), points_seat=raw["seat"],
                                                   hook_seat=raw["seat"])
    got = {}
    for x, p in zip(want, probes):
        if p is None:
            raise RuntimeError(f"draw_force did not converge on the hooks at rear pin x {x:.4f}")
        got[x] = {"F": float(p.hook_N), "U": float(p.U_J)}
    memo.update(got)
    ctx["probe_sweeps"] = ctx.get("probe_sweeps", 0) + 1
    return [memo.get(x, {"F": 0.0, "U": ub}) for x in xRs]


def _statics(design: Any, xR: float, F: float, mu: float) -> dict[str, float]:
    from px2_twin.sims.carriage_statics.return_stroke import solve_point_sense

    d = _with_mu(design, mu)
    out = {}
    for name, sense in (("pull", 1.0), ("return", -1.0), ("frictionless", 0.0)):
        r = solve_point_sense(d, xR, F, sense)
        if not r["converged"]:
            raise RuntimeError(f"carriage statics ({name}, mu {mu}) did not converge at xR {xR:.4f}, F {F:.3f}")
        out[name + "_tau"] = float(r["tau_Nmm"]) * 1e-3
        out[name + "_hand"] = float(r["hand_signed_N"])
    return out


def _rows(ctx: dict[str, Any], ths: np.ndarray, branch: str, mu0: float) -> list[dict[str, float]]:
    inert, kin, design = ctx["inertia"], ctx["kin"], ctx["design"]
    e2 = 2e-4
    rows = []
    for th in ths:
        p = inert.parts(float(th), branch)
        di = (inert.I(float(th) + e2, branch) - inert.I(float(th) - e2, branch)) / (2.0 * e2)
        rows.append({"I_kgm2": p["I"], "dI_kgm2": di, "I_bow_kgm2": p["bow"], "sp_m": p["sp"], "spp_m": p["spp"],
                     "Mb_kg": p["Mb_kg"], "dMb_kg_per_m": p["dMb_kg_per_m"], "xR": p["xR"],
                     "s_mm": kin.x_catch - p["xR"] if branch == "hooks" else 0.0})
    if branch == "hooks":
        bow = _probe_string(ctx, [r["xR"] for r in rows])
        for r, b in zip(rows, bow):
            r["Fs_N"] = b["F"]
            r["U_bow_J"] = b["U"]
            for mu in MU_BAND:
                st = _statics(design, r["xR"], b["F"], mu)
                sfx = "" if abs(mu - mu0) < 1e-12 else f"_mu{mu:g}"
                r["Qc_Nm" + sfx] = -0.5 * (st["pull_tau"] + st["return_tau"])
                r["Qf_Nm" + sfx] = 0.5 * (st["pull_tau"] - st["return_tau"])
                if not sfx:
                    r.update(pull_hand_N=st["pull_hand"], return_hand_N=st["return_hand"],
                             frictionless_hand_N=st["frictionless_hand"], Qs_Nm=-st["frictionless_tau"])
    else:
        ub = float(ctx["raw"]["df"]["brace"]["U_J"])
        for r in rows:
            r.update(Fs_N=0.0, U_bow_J=ub, pull_hand_N=0.0, return_hand_N=0.0, frictionless_hand_N=0.0, Qs_Nm=0.0)
            for mu in MU_BAND:
                sfx = "" if abs(mu - mu0) < 1e-12 else f"_mu{mu:g}"
                r["Qc_Nm" + sfx] = 0.0
                r["Qf_Nm" + sfx] = 0.0
    return rows


def _lever_columns(src: dict[str, str], mu0: float) -> dict[str, dict[str, Any]]:
    from px2_twin.twin.toy_pack import _col

    red = "reduced model (TOY-LEVER-REF lever_model)"
    ine = ("lever-chain inertia about the pivot: CAD masses (assumed) on the closure's kinematics + the bow referred "
           "to the hooks (shot family, BAL-01 bodies, assumed)")
    cs = src["cs"]
    cols = {
        "I_kgm2": _col("kg*m^2", "load", "CAD export + closure + " + src["shot"], ine),
        "I_bow_kgm2": _col("kg*m^2", "load", src["shot"], "bow referred to the hooks: M_bow(s) (ds/dtheta)^2"),
        "Qc_Nm": _col("N*m", "load", cs, f"conservative generalised torque = -(pull + return)/2 lever torque, mu {mu0}"),
        "Qf_Nm": _col("N*m", "load", cs, f"friction capacity = (pull - return)/2 >= 0, mu {mu0}"),
        "Qs_Nm": _col("N*m", "load", cs, "string torque alone (frictionless sense), restoring < 0"),
        "Fs_N": _col("N", "load", src["df"], "string force on the hooks"),
        "U_bow_J": _col("J", "load", src["df"], "bow energy (limbs) on the hooks"),
        "s_mm": _col("mm", "pose", "geometry", "draw on the hooks = x_catch - xR"),
        "sp_m": _col("m/rad", "load", "closure", "ds/dtheta (string draw per rad of lever)"),
        "spp_m": _col("m/rad^2", "load", "closure", "d2s/dtheta2"),
        "Mb_kg": _col("kg", "load", src["shot"], "bow referred to the string at draw s (nock family, both sides)"),
        "pull_hand_N": _col("N", "load", cs, "hand force at the grip, pulling sense"),
        "return_hand_N": _col("N", "load", cs, "hand force at the grip, returning sense"),
        "frictionless_hand_N": _col("N", "load", cs, "hand force at the grip, mu = 0"),
    }
    for mu in MU_BAND:
        if abs(mu - mu0) > 1e-12:
            cols[f"Qc_Nm_mu{mu:g}"] = _col("N*m", "load", cs, f"Qc at mu {mu} (band)")
            cols[f"Qf_Nm_mu{mu:g}"] = _col("N*m", "load", cs, f"Qf at mu {mu} (band)")
    for c in cols.values():
        c["basis"] = red + ": " + c["basis"]
    return cols


def _u_column(qc_nodes: np.ndarray, qc_mid: np.ndarray, h: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Scheme potential at the nodes (trapezoid = exact integral of the linear table), and a reference of the
    potential of the sims' own torque (Simpson through node, midpoint, node) at the nodes and midpoints."""
    u_tab = np.r_[0.0, -np.cumsum(0.5 * (qc_nodes[1:] + qc_nodes[:-1]) * h)]
    cell = h * (qc_nodes[:-1] + 4.0 * qc_mid + qc_nodes[1:]) / 6.0
    u_ref_nodes = np.r_[0.0, -np.cumsum(cell)]
    u_ref_mid = u_ref_nodes[:-1] - h * (5.0 * qc_nodes[:-1] + 8.0 * qc_mid - qc_nodes[1:]) / 24.0
    return u_tab, u_ref_nodes, u_ref_mid


def build_lever_tables(ctx: dict[str, Any], n_hooks: int = N_HOOKS, n_stow: int = N_STOW) -> dict[str, Any]:
    from px2_twin.twin.toy_pack import bound_of, interp_column, make_table

    kin, design = ctx["kin"], ctx["design"]
    mu0 = float(design.plates_sliders.mu)
    sv = ctx["raw"]["sim_versions"]
    src = {"df": f"draw_force {sv['draw_force']}", "cs": f"carriage_statics {sv['carriage_statics']} "
           "(return_stroke.solve_point_sense)", "shot": f"shot_dynamics {sv.get('shot_dynamics', '?')} family "
           "(referred_bow_mass_beta)"}
    cols = _lever_columns(src, mu0)
    tabs = {}
    for name, lo, hi, n in (("hooks", kin.th_catch, kin.th_rear, n_hooks), ("stow", kin.th_stowed, kin.th_catch,
                                                                            n_stow)):
        xs = np.linspace(lo, hi, n)
        if name == "stow" and kin.th_run_end < kin.th_catch - 1e-9:
            # I' jumps where the straight run meets the stow arc: put a node on it. The cell is chosen so that the
            # junction and the catch are both nodes; the table starts at or just below the stow stop (a clamp).
            h_t = (hi - lo) / (n - 1)
            m = max(1, int(round((kin.th_catch - kin.th_run_end) / h_t)))
            hc = (kin.th_catch - kin.th_run_end) / m
            nb = int(math.ceil((kin.th_catch - kin.th_stowed) / hc - 1e-9))
            xs = kin.th_catch - hc * np.arange(nb, -1, -1, dtype=float)
            xs[-1] = kin.th_catch
        mids = 0.5 * (xs[1:] + xs[:-1])
        rn, rm = _rows(ctx, xs, name, mu0), _rows(ctx, mids, name, mu0)
        use = {k: v for k, v in cols.items() if k in rn[0]}
        against = (f"the same quantities solved exactly at the {len(mids)} midpoints of the {len(xs)}-node theta grid "
                   f"({src['df']} probes on the hooks, carriage statics there, closure and inertia evaluated there)")
        tab = make_table("lever_theta", xs, use, rn, mids, rm, against)
        tab["x"]["unit"] = "rad"
        # U: the scheme's potential (exact integral of the linear Qc table) against the sims' potential
        hcell = float(xs[1] - xs[0])
        u_tab, u_ref_n, u_ref_m = _u_column(np.array([r["Qc_Nm"] for r in rn]), np.array([r["Qc_Nm"] for r in rm]),
                                            hcell)
        meta = {"unit": "J", "kind": "load", "provenance": "simulated", "source": src["cs"],
                "basis": "reduced model: stored energy of Qc, U = -integral Qc dtheta from the catch (exact integral of "
                         "the linear table, what the step's ledger uses)"}
        tab["columns"]["U_J"] = {**meta, "values": u_tab.tolist()}
        got_m = np.array([0.0] * len(mids))
        for i in range(len(mids)):        # the step's own potential() at the midpoints
            got_m[i] = u_tab[i] - (rn[i]["Qc_Nm"] * 0.5 + 0.5 * (rn[i + 1]["Qc_Nm"] - rn[i]["Qc_Nm"]) * 0.25) * hcell
        e = np.abs(got_m - u_ref_m)
        e_n = np.abs(u_tab - u_ref_n)
        k = int(np.argmax(e))
        tab["error"]["U_J"] = {"bound": bound_of(meta, u_tab), "measured": float(max(e.max(), e_n.max())),
                               "unit": "J", "at_x": float(mids[k]), "n_check": int(len(mids)),
                               "against": "potential of the solved Qc by Simpson through node, midpoint, node"}
        iv = np.array([r["I_kgm2"] for r in rn])
        slope = np.diff(iv) / hcell
        di_mid = np.array([r["dI_kgm2"] for r in rm])
        k2 = int(np.argmax(np.abs(slope - di_mid)))
        tab["dI_note"] = {"how": "I' in the step is the slope of the I table in the cell (no dI column)",
                          "max_abs_diff_from_exact_at_midpoints_kgm2_per_rad": float(np.abs(slope - di_mid).max()),
                          "at_x": float(mids[k2]), "max_abs_exact": float(np.abs(di_mid).max()),
                          "why": "I' has real kinks (stow run -> arc junction; the bow's referred mass where the "
                                 "cam's wrap changes): a tabulated I' cannot meet a pointwise bound there, the slope "
                                 "of the I table is exact for the interpolated I"}
        tabs[name] = tab
        _ = interp_column
    return {"tables": tabs, "src": src, "mu0": mu0}


# ---------------------------------------------------------------------------------------------------------------
# analyses (each one is also a test; the bake writes their numbers into the pack)

SWEEP_STEPS_S = (1e-3, 5e-4, 2e-4, 1e-4, 5e-5, 2e-5, 1e-5)
RELEASE_DEG = (45.0, 70.0, 100.0, 134.0, None)          # None = the rear stop (139.69 deg on p2_sized)


def release_angles(P: Tables) -> list[float]:
    return [P.th_rear if d is None else math.radians(d) for d in RELEASE_DEG]


def tstep_sweep(P: Tables, scheme: str, steps=SWEEP_STEPS_S) -> dict[str, Any]:
    rows = []
    for th0 in release_angles(P):
        ref = reference_release(P, th0)
        for h in steps:
            r = release(P, th0, h, scheme)
            rows.append({"release_deg": math.degrees(th0), "h_s": h,
                         "t_catch_ms": r["t_catch"] * 1e3, "t_ref_ms": ref["t_catch"] * 1e3,
                         "err_time": abs(r["t_catch"] / ref["t_catch"] - 1.0),
                         "err_speed": abs(r["w_catch"] / ref["w_catch"] - 1.0),
                         "ledger_J": r["ledger"]})
    worst = {}
    for h in steps:
        sel = [r for r in rows if r["h_s"] == h]
        worst[f"{h:g}"] = {"time": max(r["err_time"] for r in sel), "speed": max(r["err_speed"] for r in sel)}
    return {"scheme": scheme, "rows": rows, "worst": worst,
            "against": "scipy solve_ivp DOP853 rtol 1e-10 of the same equations on the same tables"}


def hold_at(P: Tables, th_target: float, sense: str, h: float = H_STEP_S, ramp_s: float = 0.2,
            hold_s: float = 0.4, scheme: str | None = None, swing_rad: float = math.radians(3.0)) -> dict[str, float]:
    """Slow pull (sense 'pull': from 3 deg below) or slow let-down ('return': from 3 deg above) to the target,
    then hold still. Returns the hand force at the grip (N), the angle and speed at the end."""
    start = th_target - swing_rad if sense == "pull" else th_target + swing_rad
    s = new_state(P, start)
    # the hand grabs with its spring already at the friction edge of the motion it is about to make (a hand that has
    # been pulling / letting down), then moves its target by the swing
    _, _, qc, qf = lookup(P, start)
    edge = -qc + qf if sense == "pull" else -qc - qf
    t0 = start + edge / P.K
    t1 = t0 + (th_target - start)
    n_ramp, n_hold = int(ramp_s / h), int(hold_s / h)
    for k in range(n_ramp + n_hold):
        tgt = t0 + (t1 - t0) * min(1.0, (k + 1) / n_ramp)
        lever_step(P, s, h, tgt, scheme)
    return {"hand_N": s["tau"] / P.grip_m, "th": s["th"], "w": s["w"], "lag_deg": math.degrees(t1 - s["th"])}


def statics_at(ctx: dict[str, Any], ths: list[float], mu: float | None = None) -> list[dict[str, float]]:
    """carriage_statics' hand force (both senses) solved exactly at the lever angles given (hooks branch)."""
    kin, design = ctx["kin"], ctx["design"]
    mu = float(design.plates_sliders.mu) if mu is None else mu
    xs = [kin.pose(float(t), "hooks")["xR"] for t in ths]
    bow = _probe_string(ctx, xs)
    return [{"th": t, "xR": x, "F": b["F"], **_statics(design, x, b["F"], mu)} for t, x, b in zip(ths, xs, bow)]


def held_angles(P: Tables, n: int = 20) -> list[float]:
    """n angles over the loaded stroke (a little inside the catch and the rear stop)."""
    return [float(v) for v in np.linspace(P.th_catch + math.radians(3.5), P.th_rear - math.radians(3.5), n)]


def held_runs(P: Tables, scheme: str | None = None) -> dict[str, list[dict[str, float]]]:
    """The held lever at held_angles, pulled up to them and let down to them (hold_at)."""
    angs = held_angles(P)
    return {sense: [hold_at(P, a, sense, scheme=scheme) for a in angs] for sense in ("pull", "return")}


def prefetch_statics(ctx: dict[str, Any], runs: list[dict[str, list[dict[str, float]]]]) -> None:
    """TOY-PLAY-FIX: the string force at every angle of several held checks in ONE draw_force sweep (_probe_string's
    memo); statics_at then finds them there. Same bits as one sweep per check (the probes are independent)."""
    kin = ctx["kin"]
    _probe_string(ctx, [kin.pose(float(r["th"]), "hooks")["xR"] for rr in runs for hs in rr.values() for r in hs])


def held_check(ctx: dict[str, Any], P: Tables, scheme: str | None = None,
               runs: dict[str, list[dict[str, float]]] | None = None) -> dict[str, Any]:
    runs = held_runs(P, scheme) if runs is None else runs
    out = {}
    for sense in ("pull", "return"):
        hs = runs[sense]
        ref = statics_at(ctx, [r["th"] for r in hs])
        errs = [abs(r["hand_N"] - q[sense + "_hand"]) for r, q in zip(hs, ref)]
        out[sense] = {"max_err_N": max(errs), "at_deg": math.degrees(hs[int(np.argmax(errs))]["th"]),
                      "max_lag_deg": max(abs(r["lag_deg"]) for r in hs), "max_speed": max(abs(r["w"]) for r in hs),
                      "hand_N": [r["hand_N"] for r in hs], "ref_N": [q[sense + "_hand"] for q in ref],
                      "th_deg": [math.degrees(r["th"]) for r in hs]}
    return out


def selflock(P_by_mu: dict[float, Tables], hooks_cols: dict[str, Any]) -> dict[str, Any]:
    """Net return torque = -(Qc + Qf) = string torque minus the returning-sense friction, at the hooks nodes where
    the string is loaded; and releases at rest from 10 angles between the catch and the rear stop."""
    out = {}
    fs = hooks_cols["Fs_N"]["values"]
    for mu, P in P_by_mu.items():
        T = P.t["hooks"]
        xs = [T["x0"] + i / T["inv"] for i in range(T["n"])]
        net = [-(T["Qc"][i] + T["Qf"][i]) for i in range(T["n"])]
        loaded = [i for i in range(T["n"]) if fs[i] > 0.0]
        k = min(loaded, key=lambda i: net[i])
        band = [i for i in loaded if net[i] <= 0.0]
        rel = []
        for th0 in np.linspace(P.th_catch + math.radians(0.5), P.th_rear, 10):
            r = release(P, float(th0), H_STEP_S)
            rel.append({"release_deg": math.degrees(th0), "reaches_catch": bool(r["moves"]),
                        "t_catch_ms": r.get("t_catch", math.nan) * 1e3,
                        "stuck_deg": None if r["moves"] else math.degrees(r["stuck_at"])})
        out[f"{mu:g}"] = {"min_net_return_Nm": net[k], "at_deg": math.degrees(xs[k]),
                          "min_net_return_N_at_grip": net[k] / P.grip_m,
                          "min_ratio_return_to_pull": min(
                              (-(T["Qc"][i] + T["Qf"][i])) / (-(T["Qc"][i] - T["Qf"][i])) for i in loaded),
                          "stay_band_deg": None if not band else [math.degrees(xs[band[0]]), math.degrees(xs[band[-1]])],
                          "releases": rel, "all_reach_catch": all(r["reaches_catch"] for r in rel)}
    return out


def release_band(P_by_mu: dict[float, Tables], pack: dict[str, Any], hook_cols: dict[str, list]) -> dict[str, Any]:
    """p2_sized numbers: time to the catch, grip speed, lever-chain energy at the catch and at the stow stop, for the
    release angles, over mu 0.1-0.3 and the inertia band."""
    rows = []
    for mu, P0 in P_by_mu.items():
        for sc in (INERTIA_BAND[0], 1.0, INERTIA_BAND[1]):
            P = Tables(pack, mu=mu, inertia_scale=sc)
            for th0 in release_angles(P):
                r = release(P, th0, H_STEP_S, hook_check=hook_cols)
                rows.append({"mu": mu, "inertia_scale": sc, "release_deg": math.degrees(th0),
                             "t_catch_ms": r["t_catch"] * 1e3, "grip_speed_mps": abs(r["w_catch"]) * P.grip_m,
                             "ke_lever_catch_J": r["ke_lever_catch"], "ke_bow_kept_J": r["ke_bow_catch"],
                             "ke_stow_J": r.get("ke_stow"), "t_stow_ms": r.get("t_stow", math.nan) * 1e3,
                             "friction_J": r["state"]["E_fric"], "hook_ratio_min": r["hook_ratio_min"],
                             "hook_ratio_min_deg": None if r["hook_ratio_min_th"] is None else
                             math.degrees(r["hook_ratio_min_th"]), "ledger_J": r["ledger"]})
    summ = {}
    for d in sorted({round(r["release_deg"], 4) for r in rows}):
        sel = [r for r in rows if round(r["release_deg"], 4) == d]
        nom = [r for r in sel if r["mu"] == 0.2 and r["inertia_scale"] == 1.0][0]
        summ[f"{d:.2f}"] = {k: {"nominal": nom[k], "min": min(r[k] for r in sel), "max": max(r[k] for r in sel)}
                            for k in ("t_catch_ms", "grip_speed_mps", "ke_lever_catch_J", "ke_bow_kept_J", "ke_stow_J",
                                      "hook_ratio_min")}
    return {"rows": rows, "summary": summ}


def torture(P: Tables, scheme: str, h: float, hand_scale: float = 1.0, seconds: float = 3.0,
            seed: int = 1) -> dict[str, Any]:
    """Random grabs and releases for ``seconds``: targets anywhere from beyond the stow stop to beyond the rear stop,
    moved linearly, held, let go. Finite, inside the stops, ledger never positive."""
    import random

    rnd = random.Random(seed)
    Pk = P if hand_scale == 1.0 else _scaled(P, hand_scale=hand_scale)
    s = new_state(Pk, Pk.th_stow + rnd.random() * (Pk.th_rear - Pk.th_stow))
    n = int(round(seconds / h))
    holding, target, goal, rate = False, None, None, 0.0
    worst_ledger, finite, inside = -math.inf, True, True
    next_switch = 0
    for k in range(n):
        if k >= next_switch:
            holding = not holding if rnd.random() < 0.7 else holding
            if holding:
                target = s["th"] if target is None or rnd.random() < 0.5 else target
                goal = Pk.th_stow - 0.3 + rnd.random() * (Pk.th_rear - Pk.th_stow + 0.6)
                rate = (goal - target) / max(rnd.uniform(0.005, 0.5), h)
            else:
                target = None
            next_switch = k + max(1, int(rnd.uniform(0.002, 0.4) / h))
        if holding:
            target = target + rate * h
            if (rate > 0 and target > goal) or (rate < 0 and target < goal):
                target = goal
        lever_step(Pk, s, h, target if holding else None, scheme)
        if not (math.isfinite(s["th"]) and math.isfinite(s["w"]) and math.isfinite(s["E"])):
            finite = False
            break
        if not (Pk.th_stow <= s["th"] <= Pk.th_rear):
            inside = False
        worst_ledger = max(worst_ledger, ledger_residual(s))
    return {"finite": finite, "inside": inside, "max_ledger_J": worst_ledger, "created_J": s["E_created"],
            "scheme_loss_J": s["E_num"], "steps": n, "h_s": h, "hand_scale": hand_scale}


def _scaled(P: Tables, inertia_scale: float = 1.0, hand_scale: float = 1.0) -> Tables:
    import copy

    Q = copy.copy(P)
    Q.K = P.K * hand_scale
    Q.t = {}
    for k, T in P.t.items():
        T2 = dict(T)
        T2["I"] = [v * inertia_scale for v in T["I"]]
        Q.t[k] = T2
    return Q


def frame_script(P: Tables, to_deg: float = 100.0) -> dict[str, Any]:
    """Pull from the stowed lever to ``to_deg`` in 1.5 s, hold 0.5 s, let go, watch 0.5 s (every time on a 30 Hz
    frame boundary, so both frame rates read the same pointer)."""
    return {"th0": P.th_stow, "t_end": 2.6, "grab": [0.1], "release": [2.1],
            "path": [(0.1, P.th_stow), (1.6, math.radians(to_deg)), (2.1, math.radians(to_deg))]}


def frame_check(P: Tables, scheme: str | None = None) -> dict[str, Any]:
    out = {}
    for fps in (60.0, 30.0):
        r = run_frames(P, frame_script(P), fps, scheme=scheme)
        s = r["state"]
        cat = [e for e in s["events"] if e[0] == "catch"]
        stp = [e for e in s["events"] if e[0] == "stow_stop"]
        out[f"{fps:g}"] = {"catch_t": cat[0][1] if cat else None, "stop_J": stp[0][2] if stp else None,
                           "th": s["th"], "w": s["w"], "E": s["E"], "n": s["n"]}
    a, b = out["60"], out["30"]
    rel = max(abs(a[k] - b[k]) / max(abs(a[k]), abs(b[k]), 1e-300) for k in ("catch_t", "stop_J", "th", "E")
              if a[k] is not None and b[k] is not None)
    out["max_rel_diff"] = rel
    out["same_w"] = a["w"] == b["w"]
    return out


def elastic_check(ctx: dict[str, Any], P: Tables, hooks_cols: dict[str, Any],
                  release_deg=(None, 134.0, 100.0, 70.0)) -> dict[str, Any]:
    """The rigid-string reduction against the shot model's elastic-string equations (shot_dynamics.simulate on the
    build's nock family at its string EA), with the lever chain's referred mass on the nock as a constant mass
    (simulate takes one mass): bracketed by its smallest and largest value between the release and the catch. The
    rigid counterpart is the same family with the string inextensible: (m + M_bow(s)) s'' + 1/2 M_bow' s'^2 =
    -dU/ds, solved to rtol 1e-10. No damping, limb loss or rail friction in either (the reduction alone)."""
    from scipy.integrate import solve_ivp
    from scipy.interpolate import PchipInterpolator

    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.twin.build import run_build

    setup, mbow = ctx["setup"], ctx["mbow"]
    ea = float(run_build(ctx["name"]).sims["shot_dynamics"]["ea_N"])
    t0 = time.perf_counter()
    f = setup.fields(ea)
    t_fields = time.perf_counter() - t0
    fam = setup.family
    dU = PchipInterpolator(fam.s, fam.U).derivative()
    T = P.t["hooks"]
    xs = [T["x0"] + i / T["inv"] for i in range(T["n"])]
    I_ = hooks_cols["I_kgm2"]["values"]
    Ib = hooks_cols["I_bow_kgm2"]["values"]
    sp = hooks_cols["sp_m"]["values"]
    s_mm = hooks_cols["s_mm"]["values"]
    u_hooks = hooks_cols["U_bow_J"]["values"]
    rows = []
    for d in release_deg:
        th0 = P.th_rear if d is None else math.radians(d)
        idx = [i for i in range(T["n"]) if xs[i] <= th0 + 1e-12]
        m_ref = [(I_[i] - Ib[i]) / sp[i] ** 2 for i in idx]
        s0 = float(np.interp(th0, xs, s_mm))
        u_nock = float(np.interp(s0, fam.s, fam.U))
        u_hk = float(np.interp(th0, xs, u_hooks))
        x_l = fam.x_brace - s0
        e = f.energy_above_brace_at_x(x_l)
        for which, m in (("min", min(m_ref)), ("max", max(m_ref))):
            r = simulate(f, m * 1e3, e, x_l, zeta=0.0, rail_mu=0.0, limb_loss=0.0, crossbow_mass_g=1e12,
                         t_max_ms=400.0)
            t_el = r.at_brace["t_ms"] * 1e-3
            hs = r.history
            v_nock = r.at_brace["v_mps"]
            v_el = abs(float(np.interp(t_el, hs["t_s"], hs["v_bolt_mps"])))   # the mass may leave the string

            def rhs(t, y):
                s_mm = max(y[0], 0.0) * 1e3
                mb, dmb = mbow(s_mm)                     # g, g/mm (= kg/m)
                mt = m + mb * 1e-3
                return [y[1], (-dU(s_mm) * 1e3 - 0.5 * dmb * y[1] * y[1]) / mt]   # dU/ds: J/mm -> N

            ev = lambda t, y: y[0]  # noqa: E731
            ev.terminal, ev.direction = True, -1
            so = solve_ivp(rhs, [0.0, 2.0], [s0 * 1e-3, 0.0], method="DOP853", events=ev, rtol=1e-10, atol=1e-14,
                           max_step=1e-4)
            t_rg, v_rg = float(so.t_events[0][0]), abs(float(so.y_events[0][0][1]))
            rows.append({"release_deg": math.degrees(th0), "mass": which, "m_kg": m, "draw_mm": s0,
                         "t_elastic_ms": t_el * 1e3, "t_rigid_ms": t_rg * 1e3,
                         "dt_rel": t_el / t_rg - 1.0, "ke_elastic_J": 0.5 * m * v_el ** 2,
                         "ke_rigid_J": 0.5 * m * v_rg ** 2, "dE_rel": (v_el / v_rg) ** 2 - 1.0,
                         "v_nock_elastic_mps": v_nock, "v_mass_elastic_mps": v_el, "v_rigid_mps": v_rg,
                         "U_hooks_minus_nock_J": u_hk - u_nock, "U_above_brace_nock_J": u_nock - fam.U_brace})
    worst_t = max(abs(r["dt_rel"]) for r in rows)
    worst_e = max(abs(r["dE_rel"]) for r in rows)
    return {"rows": rows, "max_abs_dt_rel": worst_t, "max_abs_dE_rel": worst_e, "limit_rel": 0.05,
            "ea_N": ea, "t_fields_s": t_fields, "elasticity_needed": bool(worst_t > 0.05 or worst_e > 0.05),
            "bridge": ("the bow's referred mass comes from the nock family (shot_dynamics' holder, kink at the nock) "
                       "and is used at the same draw on the hooks (kink 4.4 mm); the string force and energy come "
                       "from the hooks curve. Cost: U_hooks - U_nock at the same draw per row (J)")}


def invariance(ctx: dict[str, Any], pack: dict[str, Any], scheme: str | None = None) -> dict[str, Any]:
    """Inertia x0.5 and x2, hand stiffness x0.1 and x10: held hand force at 20 angles against carriage_statics,
    and the event angles of a full-draw release."""
    P0 = Tables(pack)
    out = {"variants": {}}
    base_ev = None
    variants = {label: _scaled(P0, inertia_scale=isc, hand_scale=hsc)
                for label, isc, hsc in (("nominal", 1.0, 1.0), ("inertia_x0.5", 0.5, 1.0), ("inertia_x2", 2.0, 1.0),
                                        ("hand_x0.1", 1.0, 0.1), ("hand_x10", 1.0, 10.0))}
    runs = {label: held_runs(P, scheme) for label, P in variants.items()}
    prefetch_statics(ctx, list(runs.values()))  # TOY-PLAY-FIX: one draw_force sweep for the five variants
    for label, P in variants.items():
        hc = held_check(ctx, P, scheme, runs[label])
        r = release(P, P.th_rear, H_STEP_S, scheme)
        ev = {e[0]: e for e in r["state"]["events"]}
        angles = {"catch_deg": math.degrees(P.th_catch), "stow_stop_deg": math.degrees(r["state"]["th"]),
                  "catch_fired": "catch" in ev, "stop_fired": "stow_stop" in ev}
        base_ev = base_ev or angles
        out["variants"][label] = {"held_max_err_N": max(hc["pull"]["max_err_N"], hc["return"]["max_err_N"]),
                                  "held_pull": hc["pull"]["hand_N"], "held_return": hc["return"]["hand_N"],
                                  "max_lag_deg": max(hc["pull"]["max_lag_deg"], hc["return"]["max_lag_deg"]),
                                  "event_angles": angles}
    nom = out["variants"]["nominal"]
    out["largest_held_force_change_N"] = max(abs(v["held_max_err_N"] - nom["held_max_err_N"])
                                             for v in out["variants"].values())
    out["largest_held_force_change_note"] = ("each variant holds at its own angle (the lag differs); the change is "
                                             "that of the held force's difference from carriage_statics at the held "
                                             "angle, against the nominal variant")
    out["largest_held_err_vs_statics_N"] = max(v["held_max_err_N"] for v in out["variants"].values())
    out["largest_event_angle_change_deg"] = max(
        abs(v["event_angles"][k] - base_ev[k]) for v in out["variants"].values() for k in ("catch_deg",
                                                                                          "stow_stop_deg"))
    out["note"] = ("held numbers: at rest every term carrying an assumed input (inertia, hand stiffness and damping) "
                   "is zero; the held force is the statics band's edge. Hand-over (latch) is not in this model "
                   "(TOY-LATCH-TAB); events here: catch, stow stop, rear stop")
    return out


def steepest_fall(hooks_cols: dict[str, Any], grip_m: float, xs: list[float]) -> dict[str, float]:
    tau = np.array(hooks_cols["pull_hand_N"]["values"]) * grip_m
    d = np.gradient(tau, np.array(xs))
    k = int(np.argmin(d))
    return {"steepest_fall_Nm_per_rad": float(-d[k]), "at_deg": math.degrees(xs[k]),
            "peak_hand_N": float(tau.max() / grip_m), "peak_deg": math.degrees(xs[int(np.argmax(tau))])}


# ---------------------------------------------------------------------------------------------------------------
# the pack

def constants(ctx: dict[str, Any], scheme: str, mu0: float) -> dict[str, Any]:
    kin = ctx["kin"]
    R = kin.grip_mm * 1e-3
    return {"scheme": scheme, "schemes_available": list(SCHEMES), "h_s": H_STEP_S, "grip_radius_m": R,
            "hand_K_N_per_mm": HAND_K_N_PER_MM, "hand_K_Nm_per_rad": HAND_K_N_PER_MM * 1e3 * R * R,
            "hand_damping": "c = 2 sqrt(K I) (critical, solved in the step)", "hand_limit_N": HAND_LIMIT_N,
            "hand_provenance": "assumed: the hand is the user, not the bow",
            "catch_rad": kin.th_catch, "stow_stop_rad": kin.th_stowed, "rear_stop_rad": kin.th_rear,
            "catch_deg": math.degrees(kin.th_catch), "stow_stop_deg": math.degrees(kin.th_stowed),
            "rear_stop_deg": math.degrees(kin.th_rear), "mu": mu0, "mu_band": list(MU_BAND),
            "inertia_band": list(INERTIA_BAND), "stops": "clamps (x at the stop, v = 0, arriving energy recorded); "
            "the stop itself (its compliance, rebound and load) is not modelled",
            "catch_event": "forward: the string reaches brace and leaves the hooks; the lever keeps its speed, the bow "
            "keeps its own kinetic energy (ledger E_bow, it rings at brace). Backward: the hooks take up the string "
            "at rest, generalised momentum kept (ledger E_pick)",
            "ledger": "E = 1/2 I w^2 + U; E - (E0 + hand work - friction - stops - bow - pick-up) <= 0; when a step "
            "would create energy its speed is scaled down to the budget (E_num)"}


def bake_lever(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    ctx = lever_context(name)
    tb = build_lever_tables(ctx)
    mu0 = tb["mu0"]
    pack = {"manifest": {"build": name, "part": "lever", "lever_model_version": LEVER_MODEL_VERSION,
                         "constants": constants(ctx, SHIP_SCHEME, mu0)},
            "tables": tb["tables"]}
    analysis = analyse(ctx, pack)
    pack["manifest"].update(analysis)
    pack["manifest"]["constants"]["scheme"] = analysis["scheme_choice"]["shipped"]
    pack["manifest"]["bake_s"] = round(time.perf_counter() - t0, 1)
    return pack


def analyse(ctx: dict[str, Any], pack: dict[str, Any]) -> dict[str, Any]:
    hooks = pack["tables"]["hooks"]
    hc = hooks["columns"]
    xs = hooks["x"]["values"]
    P = Tables(pack)
    hook_cols = {"x0": xs[0], "inv": (len(xs) - 1) / (xs[-1] - xs[0]), "n": len(xs),
                 "Fs": hc["Fs_N"]["values"], "sp": hc["sp_m"]["values"], "spp": hc["spp_m"]["values"],
                 "Mb": hc["Mb_kg"]["values"]}
    out: dict[str, Any] = {}
    sweeps = {sc: tstep_sweep(P, sc) for sc in SCHEMES}
    stab = {}
    held_by_sc = {sc: held_runs(P, sc) for sc in SCHEMES}
    prefetch_statics(ctx, list(held_by_sc.values()))  # TOY-PLAY-FIX: one draw_force sweep for both schemes
    for sc in SCHEMES:
        tor = [torture(P, sc, h, k) for h in (50e-6, 1e-3, 5e-3) for k in (1.0, 100.0)]
        fc = frame_check(P, sc)
        still = [hold_at(P, a, "pull", scheme=sc)["w"] for a in held_angles(P, 5)]
        held = held_check(ctx, P, sc, held_by_sc[sc])
        ok = (all(t["finite"] and t["inside"] and t["max_ledger_J"] <= LEDGER_TOL_J for t in tor)
              and fc["max_rel_diff"] <= T_PORT_REL and all(w == 0.0 for w in still)
              and max(held["pull"]["max_err_N"], held["return"]["max_err_N"]) <= 0.1)
        stab[sc] = {"passes": ok, "torture": tor, "frames": fc, "held_still_w": still,
                    "held_max_err_N": {k: held[k]["max_err_N"] for k in ("pull", "return")},
                    "held_max_lag_deg": {k: held[k]["max_lag_deg"] for k in ("pull", "return")}}
    w50 = {sc: sweeps[sc]["worst"][f"{H_STEP_S:g}"] for sc in SCHEMES}
    half_better = (w50["half"]["time"] < w50["baseline"]["time"] and w50["half"]["speed"] < w50["baseline"]["speed"])
    shipped = "half" if (stab["half"]["passes"] and half_better) else "baseline"
    out["scheme_choice"] = {"shipped": shipped, "t_step_at_50us": w50, "stability_passes":
                            {sc: stab[sc]["passes"] for sc in SCHEMES},
                            "rule": "the half-step variant ships only if it passes every stability test and has the "
                                    "smaller T-step error (time and speed) at 50 us"}
    out["t_step"] = {sc: {"worst": sweeps[sc]["worst"], "rows": sweeps[sc]["rows"]} for sc in SCHEMES}
    out["t_step"]["tolerance_rel"] = T_STEP_REL
    out["t_step"]["against"] = sweeps["baseline"]["against"]
    out["stability"] = stab
    P_by_mu = {mu: Tables(pack, mu=mu) for mu in MU_BAND}
    for Pm in P_by_mu.values():
        Pm.scheme = shipped
    P.scheme = shipped
    out["no_self_lock"] = selflock(P_by_mu, hc)
    out["release_band"] = release_band(P_by_mu, pack | {"manifest": {**pack["manifest"], "constants": {
        **pack["manifest"]["constants"], "scheme": shipped}}}, hook_cols)
    out["invariance"] = invariance(ctx, pack, shipped)
    out["hand_vs_fall"] = steepest_fall(hc, P.grip_m, xs) | {"hand_K_Nm_per_rad": P.K}
    out["elastic_check"] = elastic_check(ctx, P, hc)
    m = ctx["kin"].masses
    out["inertias"] = {"provenance": "assumed", "source": m["source"],
                       "lever_I_pivot_kgm2": m["lever"]["I_pivot_gmm2"] * 1e-9,
                       "midarm": {"mass_kg": m["midarm"]["mass_g"] * 1e-3, "I_cg_kgm2": m["midarm"]["I_cg_gmm2"] * 1e-9},
                       "carriage_with_sliders": {"mass_kg": m["carriage"]["mass_g"] * 1e-3,
                                                 "I_cg_kgm2": m["carriage"]["I_cg_gmm2"] * 1e-9},
                       "members": {g: m[g]["members"] for g in ("lever", "midarm", "carriage")},
                       "I_total_range_kgm2": [min(hc["I_kgm2"]["values"] + pack["tables"]["stow"]["columns"]["I_kgm2"]
                                                  ["values"]),
                                              max(hc["I_kgm2"]["values"])],
                       "bow": "shot family's referred_bow_mass_beta (BAL-01 bodies, assumed) on the nock family"}
    return out
