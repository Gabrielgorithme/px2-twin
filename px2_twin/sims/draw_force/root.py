"""STR-10: two-support limb root and CAD tip grip for draw_force (options; the default stays the rigid clamp).

Frame, per limb (same as data/cad_snapshots/2026-12-01_asbuilt_2.json key limb_root, CAD-09): s along the
limb's straight root axis (15.000 deg in B for the left limbs) from the twin clamp point B(-286.43, 72.74),
+ toward the tip; n normal to it, + = the tension (convex) face side, n = 0 on the limb mid-plane of the
straight, unloaded limb. +n is the axis rotated +90 deg (counter-clockwise in B for the left limbs), so a
counter-clockwise rotation in B is a positive root rotation.

The root model
--------------
The limb is a beam from its butt (s = -58) to a junction section s_j (default 22.0, past everything that
touches the limb). That segment is a linear Euler-Bernoulli beam-column (Hermite elements, w = n
displacement of the mid-plane, w' = slope), loaded at s_j by the internal force and moment of the free
elastica that starts there, and held by one-sided contacts:

* RearLimbHolder on the tension (+n) face: flat at n +2.500 over s -56.30..-43.00, then the blend that
  lifts off (profile read from the CAD-01 export mesh, slice z 4.3, fitted below), R 1.7 at the rear end.
* CylLimbRetainer on the compression (-n) face: crown R 100 (apex s 15.3429, n -2.150), end blends R 1.0
  out to s 9.7733 and 20.9126 where the side faces drop away (CAD-09 limb_root).
* LimbCushion (TPU 95A) on the tension face, optional: Winkler foundation on its s-profile (flat n +2.000
  over s 8.4345..15.4345, R 5 fillets), modulus, effective width and thickness assumed. Off by default.
* M3x6 head, optional: a rigid stop at n +3.000 over s 9.18..14.68 (head dia 5.5 at s 11.9345). Off by
  default; the gap to it is always reported.

Contacts are penalty springs at sample points inside the elements (nodes and mid-points), with the
face-offset term linearised (the contact point of a section sits t/2 sin(w') from the section). Active sets
are iterated to convergence. Penalty stiffness is proportional to EI, so positions and strains stay exactly
independent of E when the cushion is off. The axial force of the free limb acts on the whole segment
(geometric stiffness; axial reaction assumed at the butt, s = -58), and the junction moves back by
int 1/2 w'^2 ds from the butt (consistent with that geometric stiffness).

The CAD limb is drawn curved from s = 0 and passes through the crown; that drawn shape is not used: the
limb here is straight and unstressed when unloaded, as in the rigid-clamp model.

Provenance: geometry 'nominal CAD geometry read from the export / CAD-09 (in rework)'; results simulated;
E, TPU modulus and the axial reaction point assumed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.linalg import LinAlgError, solveh_banded

# RearLimbHolder-1, slice z 4.3 of export 2026-11-30_v1, lower envelope facing the limb's +n face
# (docs/strings/root_geometry.py prints it). n shifted by -0.002 so that the flat is the CAD's n +2.500.
REAR_HOLDER_MESH_SN = (
    (-57.095, 2.305), (-56.9, 2.386), (-56.743, 2.441), (-56.534, 2.468), (-56.502, 2.479), (-56.304, 2.502),
    (-49.969, 2.502), (-43.004, 2.502), (-42.292, 2.511), (-41.644, 2.519), (-41.547, 2.521), (-40.895, 2.554),
    (-39.973, 2.594), (-39.307, 2.629), (-38.793, 2.668), (-38.716, 2.672), (-38.13, 2.736), (-37.746, 2.766),
    (-37.093, 2.837), (-36.228, 2.935), (-36.178, 2.94), (-36.01, 2.966), (-35.434, 3.066), (-34.778, 3.167),
    (-34.231, 3.262), (-33.756, 3.353), (-33.652, 3.376), (-33.604, 3.388), (-33.056, 3.524), (-32.531, 3.644),
    (-32.344, 3.69), (-32.009, 3.785), (-31.703, 3.889), (-31.469, 3.955), (-31.057, 4.094), (-30.611, 4.249),
    (-30.502, 4.295), (-30.478, 4.306), (-30.216, 4.416), (-29.852, 4.589),
)


def _fit_rear_blend() -> tuple[float, float, float]:
    """Least-squares rise(x) = c2 x^2 + c3 x^3 + c4 x^4, x = s + 43.0 >= 0 (tangent to the flat at -43.0)."""
    p = np.array(REAR_HOLDER_MESH_SN)
    k = p[:, 0] >= -43.004
    x = p[k, 0] + 43.0
    r = p[k, 1] - 2.502
    a = np.c_[x**2, x**3, x**4]
    c = np.linalg.lstsq(a, r, rcond=None)[0]
    return float(c[0]), float(c[1]), float(c[2])


REAR_BLEND_COEF = _fit_rear_blend()


@dataclass(frozen=True)
class RootGeometry:
    """Nominal root geometry, s/n per limb. Sources in the module docstring; CAD-09 (in rework) for all
    values except the rear-holder blend (export mesh)."""

    # CylLimbRetainer crown (compression face). crown_R None = a true flat at apex_n.
    crown_R: float | None = 100.0  # D1@Sketch4@CylLimbRetainerStock
    crown_apex_s: float = 15.3429  # post axis s
    crown_apex_n: float = -2.15  # post axis n -7.00 + 4.85
    crown_edge_s: tuple[float, float] = (9.7733, 20.9126)  # side faces (outer ends of the R 1.0 blends)
    blend_R: float = 1.0  # D1@Fillet2
    crown_shift_s: float = 0.0  # sensitivity: move the whole retainer along s
    crown_shift_n: float = 0.0  # sensitivity: move the whole retainer along n (+ = more squeeze)
    # RearLimbHolder (tension face)
    rear_flat_n: float = 2.5
    rear_flat_s: tuple[float, float] = (-56.3, -43.0)
    rear_end_R: float = 1.7  # Fillet6 at the rear end of the flat
    rear_shift_s: float = 0.0
    rear_shift_n: float = 0.0
    # LimbCushion (tension face), used only when RootOption.tpu_E_MPa is set
    cushion_flat_n: float = 2.0
    cushion_flat_s: tuple[float, float] = (8.4345, 15.4345)
    cushion_fillet_R: float = 5.0
    cushion_body_s: tuple[float, float] = (3.4345, 20.4345)
    # M3x6 head (tension face): head top n, s range (axis 11.9345, head dia 5.5)
    screw_head_n: float = 3.0
    screw_head_s: tuple[float, float] = (11.9345 - 2.75, 11.9345 + 2.75)
    # limb
    butt_s: float = -58.0  # end of the 58.0 straight (D3@Sketch1@25mm Limb)

    # --- surfaces -------------------------------------------------------------------------------------
    def crown_n(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Height of the retainer surface under the limb's -n face and its slope dn/ds; -inf where absent."""
        s = np.asarray(s, dtype=float) - self.crown_shift_s
        a_s, a_n = self.crown_apex_s, self.crown_apex_n + self.crown_shift_n
        e0, e1 = self.crown_edge_s
        rb = self.blend_R
        n = np.full(s.shape, -np.inf)
        dn = np.zeros(s.shape)
        # blend centres: tangent to the side face s = e (vertical) and to the crown
        bc_s = (e0 + rb, e1 - rb)
        if self.crown_R is None:
            bc_n = (a_n - rb, a_n - rb)
            tang = bc_s
        else:
            R = self.crown_R
            cn = a_n - R
            bc_n = tuple(cn + math.sqrt((R - rb) ** 2 - (b - a_s) ** 2) for b in bc_s)
            tang = tuple(a_s + (b - a_s) * R / (R - rb) for b in bc_s)
        mid = (s >= tang[0]) & (s <= tang[1])
        if self.crown_R is None:
            n[mid] = a_n
        else:
            dx = s[mid] - a_s
            root = np.sqrt(self.crown_R**2 - dx**2)
            n[mid] = a_n - self.crown_R + root
            dn[mid] = -dx / root
        for side, (bs, bn) in enumerate(zip(bc_s, bc_n)):
            k = ((s < tang[0]) & (s >= e0)) if side == 0 else ((s > tang[1]) & (s <= e1))
            dx = s[k] - bs
            root = np.sqrt(np.maximum(rb**2 - dx**2, 1e-12))
            n[k] = bn + root
            dn[k] = -dx / root
        return n, dn

    def crown_face_s(self) -> tuple[float, float]:
        """s range of the crown proper (between the blend tangency points), shifted."""
        e0, e1 = self.crown_edge_s
        rb = self.blend_R
        bc_s = (e0 + rb, e1 - rb)
        if self.crown_R is None:
            t = bc_s
        else:
            t = tuple(self.crown_apex_s + (b - self.crown_apex_s) * self.crown_R / (self.crown_R - rb) for b in bc_s)
        return (t[0] + self.crown_shift_s, t[1] + self.crown_shift_s)

    def rear_n(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Height of the rear holder surface over the limb's +n face and its slope; +inf where absent."""
        s = np.asarray(s, dtype=float) - self.rear_shift_s
        f0, f1 = self.rear_flat_s
        n0 = self.rear_flat_n + self.rear_shift_n
        n = np.full(s.shape, np.inf)
        dn = np.zeros(s.shape)
        k = (s >= f0) & (s <= f1)
        n[k] = n0
        c2, c3, c4 = REAR_BLEND_COEF
        k = (s > f1) & (s <= f1 + 13.5)
        x = s[k] - f1
        n[k] = n0 + c2 * x**2 + c3 * x**3 + c4 * x**4
        dn[k] = 2 * c2 * x + 3 * c3 * x**2 + 4 * c4 * x**3
        r = self.rear_end_R
        k = (s < f0) & (s >= f0 - r * 0.999)
        dx = f0 - s[k]
        root = np.sqrt(r**2 - dx**2)
        n[k] = n0 + r - root
        dn[k] = -dx / root
        return n, dn

    def cushion_n(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        s = np.asarray(s, dtype=float)
        a, b = self.cushion_flat_s
        b0, b1 = self.cushion_body_s
        r = self.cushion_fillet_R
        n = np.full(s.shape, np.inf)
        dn = np.zeros(s.shape)
        k = (s >= a) & (s <= b)
        n[k] = self.cushion_flat_n
        for lo, hi, ref, sg in ((max(b0, a - r * 0.999), a, a, -1.0), (b, min(b1, b + r * 0.999), b, 1.0)):
            k = (s >= lo) & (s < hi) if sg < 0 else (s > lo) & (s <= hi)
            dx = s[k] - ref
            root = np.sqrt(r**2 - dx**2)
            n[k] = self.cushion_flat_n + r - root
            dn[k] = dx / root
        return n, dn

    def screw_n(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        s = np.asarray(s, dtype=float)
        n = np.where((s >= self.screw_head_s[0]) & (s <= self.screw_head_s[1]), self.screw_head_n, np.inf)
        return n, np.zeros(s.shape)


@dataclass(frozen=True)
class RootOption:
    """Two-support root. Pass to DrawForceSim.run_with / solve_at_string_x (root=...)."""

    geometry: RootGeometry = field(default_factory=RootGeometry)
    s_junction: float = 22.0  # start of the free elastica (nothing touches the limb beyond 20.9126)
    h_fine: float = 0.2  # element length in the contact zones
    h_coarse: float = 1.0  # elsewhere
    refine: int = 1  # divide both element lengths (convergence: 1, 2, 4)
    penalty_per_EI: float = 1.0  # contact stiffness per sample, k = penalty_per_EI * EI(2 limbs) [N/mm]
    tpu_E_MPa: float | None = None  # None: the cushion carries nothing (base case)
    tpu_thickness_mm: float = 7.5  # D1@Boss-Extrude1@LimbCushion (assumed: full thickness acts)
    tpu_width_mm: float = 5.0  # effective bearing width per limb (assumed; flat is 5 wide, fillets carry more)
    screw_contact: bool = False  # True: the M3x6 head is a rigid stop
    geometric_stiffness: bool = True

    def with_geometry(self, **kw) -> "RootOption":
        return replace(self, geometry=replace(self.geometry, **kw))


@dataclass(frozen=True)
class TipGrip:
    """Tip boundary as the CAD's LimbClamp grips it (CAD-09 limb_tip_clamp): the limb is free up to 20 mm
    from its end and held rigidly over the last 20 mm; the axle is 10 mm from the start of the grip."""

    free_length_mm: float = 212.0
    axle_offset_local: tuple[float, float] = (10.0, 7.76)


def _hermite(xi: np.ndarray, h: np.ndarray):
    """Shape functions (w) and their s-derivatives, local dof order (w0, th0, w1, th1)."""
    n = np.stack([1 - 3 * xi**2 + 2 * xi**3, h * (xi - 2 * xi**2 + xi**3), 3 * xi**2 - 2 * xi**3,
                  h * (-(xi**2) + xi**3)], axis=-1)
    dn = np.stack([(-6 * xi + 6 * xi**2) / h, 1 - 4 * xi + 3 * xi**2, (6 * xi - 6 * xi**2) / h,
                   -2 * xi + 3 * xi**2], axis=-1)
    d2n = np.stack([(-6 + 12 * xi) / h**2, (-4 + 6 * xi) / h, (6 - 12 * xi) / h**2, (-2 + 6 * xi) / h], axis=-1)
    return n, dn, d2n


class RootModel:
    """Built once per run for given EI (2 limbs), thickness and option."""

    GROUPS = ("rear", "crown", "cushion", "screw")

    def __init__(self, opt: RootOption, ei: float, thickness: float):
        self.opt = opt
        self.ei = float(ei)
        self.t = float(thickness)
        g = opt.geometry
        sj = float(opt.s_junction)
        hf = opt.h_fine / opt.refine
        hc = opt.h_coarse / opt.refine
        e0, e1 = g.crown_edge_s
        fine = [(-45.0 + g.rear_shift_s, -29.0 + g.rear_shift_s), (min(3.0, e0 - 2.0 + g.crown_shift_s), sj)]
        bps = [(g.butt_s, fine[0][0], hc), (fine[0][0], fine[0][1], hf), (fine[0][1], 0.0, hc), (0.0, fine[1][0], hc),
               (fine[1][0], sj, hf)]
        nodes = [g.butt_s]
        for a, b, h in bps:
            if b <= a + 1e-12:
                continue
            m = max(1, int(math.ceil((b - a) / h - 1e-9)))
            nodes.extend(list(np.linspace(a, b, m + 1)[1:]))
        self.s = np.array(nodes, dtype=float)
        self.h = np.diff(self.s)
        self.ne = len(self.h)
        self.ndof = 2 * (self.ne + 1)
        h = self.h
        # elastic stiffness, banded upper storage (u = 3)
        ke = np.zeros((self.ne, 4, 4))
        ke[:, 0, 0] = ke[:, 2, 2] = 12.0
        ke[:, 0, 2] = ke[:, 2, 0] = -12.0
        ke[:, 0, 1] = ke[:, 1, 0] = ke[:, 0, 3] = ke[:, 3, 0] = 6.0 * h
        ke[:, 2, 1] = ke[:, 1, 2] = ke[:, 2, 3] = ke[:, 3, 2] = -6.0 * h
        ke[:, 1, 1] = ke[:, 3, 3] = 4.0 * h**2
        ke[:, 1, 3] = ke[:, 3, 1] = 2.0 * h**2
        ke *= (self.ei / h**3)[:, None, None]
        self.ke = ke
        kg = np.zeros((self.ne, 4, 4))  # times -P/(30 h)
        kg[:, 0, 0] = kg[:, 2, 2] = 36.0
        kg[:, 0, 2] = kg[:, 2, 0] = -36.0
        kg[:, 0, 1] = kg[:, 1, 0] = kg[:, 0, 3] = kg[:, 3, 0] = 3.0 * h
        kg[:, 2, 1] = kg[:, 1, 2] = kg[:, 2, 3] = kg[:, 3, 2] = -3.0 * h
        kg[:, 1, 1] = kg[:, 3, 3] = 4.0 * h**2
        kg[:, 1, 3] = kg[:, 3, 1] = -(h**2)
        self.kg_unit = kg * (1.0 / (30.0 * h))[:, None, None]
        self.dof = 2 * np.arange(self.ne)[:, None] + np.arange(4)[None, :]
        self.band_e = self._band(self.ke)
        self.band_g_unit = self._band(self.kg_unit)

        # contact samples: nodes and element mid-points
        e_idx = np.r_[np.arange(self.ne), np.arange(self.ne), self.ne - 1]
        xi = np.r_[np.zeros(self.ne), np.full(self.ne, 0.5), 1.0]
        s_samp = self.s[e_idx] + xi * self.h[e_idx]
        o = np.argsort(s_samp, kind="stable")
        e_idx, xi, s_samp = e_idx[o], xi[o], s_samp[o]
        nn, dn, _ = _hermite(xi, self.h[e_idx])
        ds = np.gradient(s_samp)  # tributary length (Winkler)
        half = self.t / 2.0
        k_pen = opt.penalty_per_EI * self.ei
        rows = []
        surfaces = [("rear", g.rear_n, +1.0, k_pen), ("crown", g.crown_n, -1.0, k_pen)]
        if opt.tpu_E_MPa is not None:
            # per limb: E * width / thickness [N/mm^2], times 2 limbs per cam (EI is for 2 limbs too)
            kw = 2.0 * opt.tpu_E_MPa * opt.tpu_width_mm / opt.tpu_thickness_mm
            surfaces.append(("cushion", g.cushion_n, +1.0, kw))
        if opt.screw_contact:
            surfaces.append(("screw", g.screw_n, +1.0, k_pen))
        for name, fn, side, k in surfaces:
            sn, sd = fn(s_samp)
            ok = np.isfinite(sn)
            if not ok.any():
                continue
            if name == "cushion":
                kk = k * ds[ok]
            else:
                kk = np.full(ok.sum(), k)
            if side > 0:  # surface above the +n face: gap = S - S' (t/2) w' - w - t/2
                a = -nn[ok] - (sd[ok] * half)[:, None] * dn[ok]
                b = sn[ok] - half
            else:  # surface below the -n face: gap = w - t/2 - S - S' (t/2) w'
                a = nn[ok] - (sd[ok] * half)[:, None] * dn[ok]
                b = -half - sn[ok]
            rows.append(dict(group=name, e=e_idx[ok], a=a, b=b, k=kk, s=s_samp[ok], side=side))
        self.rows = {r["group"]: r for r in rows}
        self.cat = dict(
            group=np.concatenate([np.full(len(r["e"]), i) for i, r in enumerate(rows)]),
            names=[r["group"] for r in rows],
            e=np.concatenate([r["e"] for r in rows]),
            a=np.concatenate([r["a"] for r in rows]),
            b=np.concatenate([r["b"] for r in rows]),
            k=np.concatenate([r["k"] for r in rows]),
            s=np.concatenate([r["s"] for r in rows]),
            side=np.concatenate([np.full(len(r["e"]), r["side"]) for r in rows]),
        )
        # outer products of each sample row (for banded assembly)
        a = self.cat["a"]
        self.aa = a[:, :, None] * a[:, None, :]
        # start: rear flat front end and crown apex
        cs = self.cat["s"]
        grp = np.array(self.cat["names"])[self.cat["group"]]
        act = np.zeros(len(cs), dtype=bool)
        for name, s0 in (("rear", g.rear_flat_s[1] + g.rear_shift_s), ("crown", g.crown_apex_s + g.crown_shift_s)):
            k = np.where(grp == name)[0]
            if len(k):
                act[k[np.argmin(np.abs(cs[k] - s0))]] = True
        self._active0 = act
        self._active = act.copy()
        # quadrature for the axial shortening (3-point Gauss per element)
        gx = np.array([0.5 - math.sqrt(0.15), 0.5, 0.5 + math.sqrt(0.15)])
        gw = np.array([5.0, 8.0, 5.0]) / 18.0
        _, dq, _ = _hermite(np.tile(gx, (self.ne, 1)), self.h[:, None])
        self._gq = (dq, gw)

    def _band(self, mats: np.ndarray, e_idx: np.ndarray | None = None) -> np.ndarray:
        ab = np.zeros((4, self.ndof))
        e = np.arange(len(mats)) if e_idx is None else e_idx
        for i in range(4):
            for j in range(i, 4):
                np.add.at(ab[3 + i - j], 2 * e + j, mats[:, i, j])
        return ab

    def solve(self, m_j: float, v_j: float, p_comp: float) -> dict:
        """m_j: moment at s_j (CCW +), v_j: force along +n at s_j, p_comp: axial compression (both limbs)."""
        base = self.band_e - (p_comp * self.band_g_unit if self.opt.geometric_stiffness else 0.0)
        f = np.zeros(self.ndof)
        f[-2] = v_j
        f[-1] = m_j
        c = self.cat
        act = self._active.copy()
        u = None
        for _ in range(60):
            if not act.any():
                act = self._active0.copy()
            kk = c["k"][act]
            ab = base + self._band(self.aa[act] * kk[:, None, None], c["e"][act])
            rhs = f.copy()
            np.add.at(rhs, self.dof[c["e"][act]], -(kk * c["b"][act])[:, None] * c["a"][act])
            try:
                u = solveh_banded(ab, rhs, lower=False, check_finite=False)
            except LinAlgError as exc:
                raise ValueError("root: singular (contacts lost)") from exc
            gap = np.einsum("ij,ij->i", c["a"], u[self.dof[c["e"]]]) + c["b"]
            new = gap < 0.0
            if np.array_equal(new, act):
                break
            act = new
        else:
            raise ValueError("root: contact active set did not converge")
        self._active = act
        return self._post(u, gap, act, p_comp, m_j, v_j)

    def _post(self, u: np.ndarray, gap: np.ndarray, act: np.ndarray, p_comp: float, m_j: float, v_j: float) -> dict:
        c = self.cat
        force = np.where(act, -c["k"] * gap, 0.0)  # >0, pushes the limb away from the surface
        grp = np.array(c["names"])[c["group"]]
        ue = u[self.dof]
        _, dq, _ = _hermite(np.array([0.0, 1.0])[None, :].repeat(self.ne, 0), self.h[:, None])
        _, _, d2 = _hermite(np.array([0.0, 1.0])[None, :].repeat(self.ne, 0), self.h[:, None])
        curv = np.einsum("ekj,ej->ek", d2, ue)  # w'' at both ends of each element
        mom = self.ei * curv  # both limbs
        w = u[0::2]
        th = u[1::2]
        dqq, gw = self._gq
        slope_g = np.einsum("ekj,ej->ek", dqq, ue)
        shorten = float(np.sum((0.5 * slope_g**2) @ gw * self.h))
        energy_e = 0.5 * float(u @ self._kmul(u))
        energy_c = float(np.sum(0.5 * np.where(act, c["k"] * gap**2, 0.0)))
        # bending moment by statics (exact for the linear beam-column; the curvature of the cubic elements is
        # not, next to a contact force inside an element): loads on the tip side of the section
        th_s = np.interp(c["s"], self.s, th)
        s_f = c["s"] - c["side"] * (self.t / 2.0) * th_s  # where the force acts on the limb face
        f_n = np.where(c["side"] > 0, -force, force)  # along +n, on the limb
        on = force > 0
        s_eval = np.unique(np.r_[self.s, s_f[on], s_f[on] - 1e-9, s_f[on] + 1e-9])
        s_eval = s_eval[(s_eval >= self.s[0]) & (s_eval <= self.s[-1])]
        w_eval = np.interp(s_eval, self.s, w)
        sj, wj = self.s[-1], w[-1]
        lev = s_f[on][None, :] - s_eval[:, None]
        m_stat = m_j + (sj - s_eval) * v_j + (wj - w_eval) * p_comp + np.sum(np.where(lev > 0, lev, 0.0) * f_n[on][None, :], 1)
        out = dict(w=w, th=th, mom_e=mom, s_eval=s_eval, m_stat=m_stat, shorten=shorten,
                   energy=energy_e + energy_c, energy_elastic=energy_e, p_comp=p_comp)
        for name in self.GROUPS:
            k = grp == name
            fk = force[k]
            tot = float(fk.sum())
            sk = c["s"][k]
            # face point of the section: s - side * t/2 * w'  (side +1 for +n face)
            if tot > 0:
                ths = np.interp(sk, self.s, th)
                s_face = sk - c["side"][k] * (self.t / 2.0) * ths
                on = fk > 0
                out[name] = dict(R=tot, s=float((fk * s_face).sum() / tot), s_min=float(s_face[on].min()),
                                 s_max=float(s_face[on].max()))
            else:
                out[name] = dict(R=0.0, s=float("nan"), s_min=float("nan"), s_max=float("nan"))
        return out

    def _kmul(self, u: np.ndarray) -> np.ndarray:
        ue = u[self.dof]
        r = np.einsum("eij,ej->ei", self.ke, ue)
        y = np.zeros(self.ndof)
        np.add.at(y, self.dof, r)
        return y
