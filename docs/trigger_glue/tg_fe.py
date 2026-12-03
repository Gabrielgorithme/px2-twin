"""TRIG-GLUE: whole-nut 2D plane-strain FE of a 7075 nut + steel catch piece joined by an adhesive layer.

Copy-based on TRIG-NUT (docs/trigger_nut/tn_fe.py, itself TRIG-MFG / TRIG-CHK2 pass 3): same frame, same load model
(sear dowel Hertz patch at the 14 positions s -0.015..1.345, N_ns = TRIG-FIX run maxima, friction +-mu along the
face, string force balancing the moment about the pivot, pin arc fixed where the pin pushes), same element (bilinear
quads, plane strain) and mesh levels (P.LEVELS h_min 0.02 / 0.01 mm). What is new:
  * three bodies: steel piece (mat 1), adhesive layer (mat 2, E_a, nu 0.38, its own cells, thickness t_b resolved by
    >= 5 rows), 7075 nut (mat 3), on the C-open outline of TRIG-NUT (tn_geom.SteelNutO, the bought nut's outline);
  * bond stresses per cell in the local frame of its interface: sigma_n (> 0 = tension / peel), tau;
  * 'lost' mode: the adhesive debonded everywhere. Each debonded cell carries only compression normal to its
    interface (frictionless, no tension), solved by an active-set iteration; this is the bond-lost safety case.
Loads simulated (TRIG-FIX tables); stresses assumed (2D plane strain, linear elastic); nothing measured.
"""
import sys
from pathlib import Path

import numpy as np
import shapely
from scipy.sparse.linalg import splu
from shapely.geometry import Point, box
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "docs" / "trigger_nut", ROOT / "docs" / "trigger_mfg", ROOT / "docs" / "trigger_chk2",
          ROOT / "docs" / "trigger_v3"):
    sys.path.insert(0, str(p))

import tn_fe as TF  # noqa: E402
import tn_geom as TG  # noqa: E402

NG, P, FN, M3, MF = TF.NG, TF.P, TF.FN, TF.M3, TF.MF
W = M3.W                      # least width 6.55 mm (TRIG-FIX 5.2)
NU_A = 0.38
EPS_E = 1e-3                  # MPa, regularising stiffness of debonded cells (keeps K non-singular)


def c_open_outline():
    """TRIG-NUT C-open outline (riser opened into R1.0, tip R0.15): the bought nut's outline, used for every option."""
    return TG.SteelNutO().outline


class Joint:
    """A 7075 nut with a steel piece = union of axis-aligned rectangles clipped by the outline; adhesive = the band of
    width t_b around the steel's interior faces (mitred corners), clipped by the outline. 7075 = the rest."""

    def __init__(self, name, rects, label):
        self.name, self.rects, self.label = name, rects, label
        self.outline = c_open_outline()
        st = shapely.union_all([box(*r) for r in rects]).intersection(self.outline)
        self.steel = st.buffer(0)
        self.bore = NG.bore_local(1.5)

    def bond(self, tb):
        band = self.steel.buffer(tb, join_style=2, mitre_limit=10).difference(self.steel)
        return band.intersection(self.outline).difference(self.bore)

    def breaks(self, tb):
        sb, zb = [], []
        for (s0, z0, s1, z1) in self.rects:
            sb += [s0, s1, s0 - tb, s1 + tb]
            zb += [z0, z1, z0 - tb, z1 + tb]
        return sb, zb


class GlueNut(FN.FullNut):
    def __init__(self, geo, level, tb, E_a):
        self.geo, self.level, self.tb, self.E_a, self.substrate = geo, level, tb, E_a, "7075"
        self.t = self.t2 = self.tw = self.t_h = tb
        self.walls, self.hook = "bonded", "bonded"
        h_min, nb, _ = P.LEVELS[level]
        h_max = FN.H_MAX_FAR[level]
        b = geo.outline.bounds
        self._lo, self._hi = (b[0] - 0.1, b[1] - 0.1), (b[2] + 0.1, b[3] + 0.1)
        fs, fz = geo.breaks(tb)
        fs = [x for x in fs if self._lo[0] < x < self._hi[0]]
        fz = [x for x in fz if self._lo[1] < x < self._hi[1]]
        sb = fs + [NG.S_SH, NG.S_CH, NG.S_OUT, TG.RISER[0], FN.PIV[0] - FN.R_BORE, FN.PIV[0] + FN.R_BORE,
                   FN.STR[0]] + [s + d for s in M3.S_TRAVEL for d in (-P.A_HZ, P.A_HZ)] + \
            list(np.arange(-6.5, 1.6, 0.25)) + list(np.arange(-3.0, -1.85, h_min))
        zb = fz + [0.0, NG.Z_TIP, FN.PIV[1] - FN.R_BORE, FN.PIV[1] + FN.R_BORE, FN.STR[1]] + \
            list(np.arange(-1.0, 4.8, 0.2)) + list(np.arange(-1.45, 0.05, h_min))
        se = [NG.S_SH, NG.S_CH, NG.S_OUT] + fs
        ze = [0.0, NG.Z_TIP] + fz
        s = MF._with_breaks(P.graded(sb, self._lo[0], self._hi[0], h_min, h_max), se, h_min)
        z = MF._with_breaks(P.graded(zb, self._lo[1], self._hi[1], h_min, h_max), ze, h_min)
        nrow = max(nb, int(np.ceil(tb / h_min - 1e-9)))
        # the adhesive band: nrow equal rows across t_b on each side of every steel face
        for (s0, z0, s1, z1) in geo.rects:
            for c, d in ((s0, -tb), (s1, tb)):
                a, bb = sorted((c, c + d))
                s = np.r_[s[(s <= a + 1e-9) | (s >= bb - 1e-9)], np.linspace(a, bb, nrow + 1)]
            for c, d in ((z0, -tb), (z1, tb)):
                a, bb = sorted((c, c + d))
                z = np.r_[z[(z <= a + 1e-9) | (z >= bb - 1e-9)], np.linspace(a, bb, nrow + 1)]
        self.s, self.z = np.unique(np.round(s, 9)), np.unique(np.round(z, 9))
        self._st, self._bd, self._out = prep(geo.steel), prep(geo.bond(tb)), prep(geo.outline)
        self._cells()

    def mat(self, s, z):
        if (s - FN.PIV[0]) ** 2 + (z - FN.PIV[1]) ** 2 < FN.R_BORE ** 2:
            return 0, None
        pt = Point(s, z)
        if self._st.contains(pt):
            return 1, None
        if self._bd.contains(pt):
            return 2, None
        if self._out.contains(pt):
            return 3, None
        return 0, None

    def D(self, m):
        def iso(E, nu):
            c = E / ((1 + nu) * (1 - 2 * nu))
            return c * np.array([[1 - nu, nu, 0], [nu, 1 - nu, 0], [0, 0, (1 - 2 * nu) / 2]])
        if m in (5, 6, 7):                         # debonded adhesive: 5 = compression along z, 6 = along s, 7 = open
            Ea = self.E_a * 1e3
            cn = Ea * (1 - NU_A) / ((1 + NU_A) * (1 - 2 * NU_A))
            D = iso(EPS_E, 0.3)
            if m == 5:
                D[1, 1] += cn
            elif m == 6:
                D[0, 0] += cn
            return D
        if m == 2:
            return iso(self.E_a * 1e3, NU_A)
        return iso(*P.MAT[m])


class Problem:
    """Linear bonded problem (no contact lines: the bond joins the bodies). Precomputes the unit responses."""

    def __init__(self, geo, level, tb=0.10, E_a=3.0):
        M = GlueNut(geo, level, tb, E_a)
        self.M, self.geo = M, geo
        self.ndof = 2 * len(M.Pu)
        self.fn, self.ft = [], []
        for sc in M3.S_TRAVEL:
            self.fn.append(M.balanced(M.face_load(sc, "n"))[0])
            self.ft.append(M.balanced(M.face_load(sc, "t"))[0])
        f0 = self.fn[len(M3.S_TRAVEL) // 2]
        Fs = np.array([f0[0::2].sum(), f0[1::2].sum()])
        rdir = -Fs / np.linalg.norm(Fs)
        d = M.Pu - FN.PIV
        rr = np.hypot(d[:, 0], d[:, 1])
        on = (np.abs(rr - FN.R_BORE) < 0.6 * (M.s[1] - M.s[0] + 0.2)) & (rr < FN.R_BORE + 0.25)
        fixed = np.where(on & ((d @ rdir) / np.maximum(rr, 1e-12) > 0.5))[0]
        self.free = np.setdiff1d(np.arange(self.ndof), np.r_[2 * fixed, 2 * fixed + 1])
        self.mats0 = M.mats.copy()
        self._factor()
        self.un = [self._solve(f) for f in self.fn]
        self.ut = [self._solve(f) for f in self.ft]
        self._bond_frame()
        self._corners()

    def _factor(self):
        K = M3.assemble(self.M)
        self.lu = splu(K[self.free][:, self.free].tocsc())

    def _solve(self, f):
        u = np.zeros(self.ndof)
        u[self.free] = self.lu.solve(f[self.free])
        return u

    def u(self, k, scale, mu, fdir):
        return scale * (self.un[k] + fdir * mu * self.ut[k])

    # ---- geometry helpers -------------------------------------------------------------------------------------
    def _bond_frame(self):
        M = self.M
        sel = np.where(self.mats0 == 2)[0]
        X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
        line = shapely.shortest_line(self.geo.steel.boundary, shapely.points(X))
        q = np.array([np.asarray(g.coords)[0] for g in line])
        n = X - q
        n /= np.linalg.norm(n, axis=1)[:, None]
        kind = np.where(np.abs(n[:, 1]) > 0.98, "z", np.where(np.abs(n[:, 0]) > 0.98, "s", "corner"))
        # face id: orientation, signed normal and the steel face coordinate; along = coordinate along the face
        face = np.array([f"{k}{'+' if (nn[1] if k == 'z' else nn[0]) > 0 else '-'}@{(qq[1] if k == 'z' else qq[0]):.3f}"
                         if k != "corner" else "corner" for k, nn, qq in zip(kind, n, q)])
        along = np.where(kind == "z", q[:, 0], q[:, 1])
        self.bsel, self.bX, self.bn, self.bkind, self.bface, self.balong = sel, X, n, kind, face, along
        # distance of each bond cell's foot point to the nearest end of its face (free edge or corner)
        self.bend = np.full(len(sel), np.inf)
        for f in np.unique(face):
            if f == "corner":
                continue
            m = face == f
            a = along[m]
            self.bend[m] = np.minimum(a - a.min(), a.max() - a)

    def _corners(self):
        """Joint corners: corners of the steel rectangles inside the outline (pocket corners) and the points where the
        interior faces reach the outline (bond ends at a free surface). The outline's own vertices are not corners."""
        geo = self.geo
        R = shapely.union_all([box(*r) for r in geo.rects])
        pts = [p for p in np.asarray(R.exterior.coords) if geo.outline.buffer(-1e-6).contains(Point(*p))]
        x = R.boundary.intersection(geo.outline.boundary)
        pts += [np.asarray(g.coords)[0] for g in getattr(x, "geoms", [x]) if g.geom_type == "Point"]
        self.jc = np.array(pts)

    # ---- stresses ----------------------------------------------------------------------------------------------
    def cell_sigma(self, u, sel):
        M = self.M
        dof = M._dof[sel]
        a, b = M._a[sel], M._b[sel]
        dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
        dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(sel), 3, 8))
        B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
        return np.einsum("eij,ejk,ek->ei", M._Dm[sel], B, u[dof])

    def metal(self, u, mat, sc, excl_corner=0.1):
        M = self.M
        sel = np.where(self.mats0 == mat)[0]
        X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
        sg = self.cell_sigma(u, sel)
        sx, sy, txy = sg.T
        nu = P.MAT[mat][1]
        sz = nu * (sx + sy)
        vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * txy ** 2)
        c, r = (sx + sy) / 2, np.sqrt(((sx - sy) / 2) ** 2 + txy ** 2)
        s1 = c + r
        ok = (np.hypot(*(X - FN.PIV).T) > FN.R_BORE + 0.3) & (np.hypot(X[:, 0] - sc, X[:, 1]) > 0.35)
        dc = np.min(np.hypot(X[:, None, 0] - self.jc[None, :, 0], X[:, None, 1] - self.jc[None, :, 1]), axis=1)
        return X, s1, vm, ok, ok & (dc > excl_corner)

    def bond(self, u):
        sg = self.cell_sigma(u, self.bsel)
        sx, sy, txy = sg.T
        n = self.bn
        t = np.c_[-n[:, 1], n[:, 0]]
        sn = n[:, 0] ** 2 * sx + n[:, 1] ** 2 * sy + 2 * n[:, 0] * n[:, 1] * txy
        tau = t[:, 0] * n[:, 0] * sx + t[:, 1] * n[:, 1] * sy + (t[:, 0] * n[:, 1] + t[:, 1] * n[:, 0]) * txy
        return sn, tau

    def bond_faces(self, u, end_excl):
        """Per face: max / min sigma_n and max |tau| over cells (all, and > end_excl from the face ends), the
        thickness-averaged station values, and the integrated normal / shear force (N, over width W)."""
        sn, tau = self.bond(u)
        M = self.M
        sel = self.bsel
        Acell = M._a[sel] * M._b[sel]
        out = {}
        for f in np.unique(self.bface):
            m = self.bface == f
            r = {"n_cells": int(m.sum())}
            for tag, mm in (("all", m), ("ends_excl", m & (self.bend > end_excl))):
                if not mm.any():
                    continue
                r[tag] = {"sn_max": round(float(sn[mm].max()), 2), "sn_min": round(float(sn[mm].min()), 2),
                          "tau_absmax": round(float(np.abs(tau[mm]).max()), 2),
                          "sn_max_at": [round(float(v), 3) for v in self.bX[mm][np.argmax(sn[mm])]]}
            if f != "corner":
                L = self.balong[m].max() - self.balong[m].min()
                r["length_mm"] = round(float(L), 3)
                # thickness-average (force / area): sum(sigma * cell area) / t_b per unit length -> resultant
                r["F_n_N"] = round(float((sn[m] * Acell[m]).sum() / self.M.tb * W), 1)
                r["F_t_N"] = round(float((tau[m] * Acell[m]).sum() / self.M.tb * W), 1)
                r["tension_area_frac"] = round(float((Acell[m] * (sn[m] > 0)).sum() / Acell[m].sum()), 3)
            out[f] = r
        return out

    # ---- bond lost ---------------------------------------------------------------------------------------------
    def solve_lost(self, k, scale, mu, fdir, it_max=25):
        """Adhesive debonded: each bond cell is compression-only normal to its interface, frictionless; corner cells
        open. Active-set iteration on the sign of the normal strain (stops when <= 0.2 % of the cells change). Returns (u, n_iter, n_compressed)."""
        M = self.M
        f = scale * (self.fn[k] + fdir * mu * self.ft[k])
        sel = self.bsel
        comp = np.ones(len(sel), bool)
        base = np.where(self.bkind == "z", 5, np.where(self.bkind == "s", 6, 7))
        for it in range(it_max):
            M.mats = self.mats0.copy()
            M.mats[sel] = np.where(comp, base, 7)
            self._factor()
            u = self._solve(f)
            sg = self.cell_sigma(u, sel)
            # strain normal to the interface from the D of the compressed state
            dof = M._dof[sel]
            a, b = M._a[sel], M._b[sel]
            dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
            dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
            ex = (dNx * u[dof][:, 0::2]).sum(1)
            ez = (dNy * u[dof][:, 1::2]).sum(1)
            en = np.where(self.bkind == "z", ez, ex)
            new = (en < 0) & (base != 7)
            changed = int((new != comp).sum())
            comp = new
            if changed <= max(2, int(0.002 * len(sel))):     # converged (<= 0.2 % of cells chattering at a contact edge)
                break
        self.lost_sigma = sg
        M.mats = self.mats0.copy()
        self._factor()
        return u, it + 1, int(comp.sum())

    def rigid_motion(self, u):
        """Steel piece displacement relative to the 7075 at the catch (mean over the catch-face steel nodes minus the
        mean of the 7075 nodes within 0.5 mm of the steel), in mm, local (s, z)."""
        M = self.M
        cs = np.unique(M.map[M.cells[self.mats0 == 1]])
        ca = np.unique(M.map[M.cells[self.mats0 == 3]])
        Xs, Xa = M.Pu[cs], M.Pu[ca]
        top = cs[(np.abs(Xs[:, 1]) < 1e-9) & (Xs[:, 0] > -0.5) & (Xs[:, 0] < 1.4)]
        dist = shapely.distance(self.geo.steel, shapely.points(Xa))
        near = ca[dist < 0.5]
        us = np.c_[u[2 * top], u[2 * top + 1]].mean(axis=0)
        ua = np.c_[u[2 * near], u[2 * near + 1]].mean(axis=0)
        return us, ua
