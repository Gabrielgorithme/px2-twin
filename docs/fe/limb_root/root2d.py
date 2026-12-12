"""LIMB-ROOT: 2D plane-stress contact model of the limb root (CalculiX, local) and of the tip in the LimbClamp.

Units mm, N, MPa. Plane of the model: the limb's bending plane, root frame (s, n) of docs/fe/limb_root/loads.py.
- Limb: orthotropic laminate (1 = fibre = s, through-thickness = n, `assumed` ranges in MATERIALS), CPS8R, thickness
  b_eff = 27.95 mm so that the 2D bending stiffness equals the 30 x 5 stadium's I = 291.1 mm^4 (`CAD` section).
- Root: crown R 40 (CAD, D1@Sketch4@CylLimbRetainerStock read 12-11), apex s 15.3429 n -2.150, R 1.0 end blends
  (draw_force/root.py RootGeometry, crown_R=40); RearLimbHolder flat n +2.5 s -56.3..-43.0 with the measured blend.
  Both 6061-T6 (DESIGN_LOCK: retainers and holders stay 6061-T6), deformable, held on their far face.
  Limb from its butt s -58.0 to the cut s 45.0, where the twin's section resultants (loads.json) are applied.
  The butt face's centre node is held along s (the limb's axial stop); friction at the contacts shares the axial load.
- Cushion: not in the stiffness (Gabriel 12-11: a contact that stays open). Its gap to the limb's tension face is
  read at every state from the solved limb (flat n +2.000, s 8.435..15.435, CAD-09).
- Tip: the limb end in the LimbClamp slot, see tip2d.py.
Run: python docs/fe/limb_root/root2d.py [cases...]   (PYTHONPATH=repo root)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
HERE = Path(__file__).parent
WORK = REPO / "scratch" / "limb_root"
T = 5.0
I_STADIUM = 291.0963  # mm^4 per limb (30 x 5, R 2.5 edges)
B_EFF = I_STADIUM * 12.0 / T**3  # 27.95 mm
B_FLAT = 25.0  # the flat that bears on the crown (STR-08 R4: crown covers the full 30 mm, R 0.5 breaks beyond 25)

# --- limb material (all `assumed` except E1, which is `measured` 34-35.5 GPa, nominal 35) -------------------
MATERIALS = {
    "nom": dict(E1=35000.0, E2=9000.0, nu12=0.30, nu23=0.40, G12=3800.0),
    "soft": dict(E1=35000.0, E2=6500.0, nu12=0.28, nu23=0.42, G12=2800.0),  # polyester, low Vf, voids
    "stiff": dict(E1=35000.0, E2=12000.0, nu12=0.32, nu23=0.38, G12=4800.0),  # epoxy/vinylester, upper bound
}
AL6061 = dict(E=68900.0, nu=0.33)


def matline(m, E1=None):
    E1 = E1 or m["E1"]
    E2, nu12, nu23, G12 = m["E2"], m["nu12"], m["nu23"], m["G12"]
    G23 = E2 / (2 * (1 + nu23))
    return f"{E1:.6g},{E2:.6g},{E2:.6g},{nu12:.4g},{nu12:.4g},{nu23:.4g},{G12:.6g},{G12:.6g}\n{G23:.6g}\n"


def grid1d(lo, hi, zones, h_far):
    """Node positions lo..hi; zones = [(a, b, h)] refined spans; geometric-ish transition by midpoint rule."""
    def h_at(x):
        h = h_far
        for a, b, hz in zones:
            if a <= x <= b:
                h = min(h, hz)
            else:
                d = min(abs(x - a), abs(x - b))
                h = min(h, hz + 0.35 * d)  # grows 35 % of the distance away from the zone
        return h
    xs = [lo]
    while xs[-1] < hi - 1e-9:
        x = xs[-1]
        h = h_at(x)
        h = min(h, h_at(x + h))
        xs.append(min(hi, x + h))
    if hi - xs[-2] < 0.3 * h_at(hi):
        xs.pop(-2)
    return np.array(xs)


class Deck:
    def __init__(self):
        self.nodes = []  # (x, y)
        self.elems = {}  # elset -> list of 8-node tuples (1-based)
        self.surf = {}

    def block(self, name, s, ytop_fn, ybot_fn, ny, grade=None):
        """Mapped CPS8R block: columns at s (corner positions), rows between ybot(s) and ytop(s).
        grade(t) maps 0..1 -> 0..1 through the thickness (None: uniform). Returns index grid of corner/mid nodes."""
        nx = len(s) - 1
        sq = np.empty(2 * nx + 1)
        sq[0::2] = s
        sq[1::2] = 0.5 * (s[:-1] + s[1:])
        t = np.linspace(0, 1, 2 * ny + 1)
        if grade is not None:
            t = grade(t)
        yb, yt = ybot_fn(sq), ytop_fn(sq)
        ids = -np.ones((2 * nx + 1, 2 * ny + 1), dtype=np.int64)
        for i in range(2 * nx + 1):
            for j in range(2 * ny + 1):
                if i % 2 == 1 and j % 2 == 1:
                    continue
                self.nodes.append((sq[i], yb[i] + (yt[i] - yb[i]) * t[j]))
                ids[i, j] = len(self.nodes)
        els = []
        bot, top = [], []
        for i in range(nx):
            for j in range(ny):
                a, b = 2 * i, 2 * j
                e = (ids[a, b], ids[a + 2, b], ids[a + 2, b + 2], ids[a, b + 2],
                     ids[a + 1, b], ids[a + 2, b + 1], ids[a + 1, b + 2], ids[a, b + 1])
                els.append(e)
                k = len(els) - 1
                if j == 0:
                    bot.append(k)
                if j == ny - 1:
                    top.append(k)
        self.elems[name] = els
        self.surf[name] = dict(bot=bot, top=top)
        return ids

    def write(self, path, body):
        off = {}
        n = 0
        for k, v in self.elems.items():
            off[k] = n
            n += len(v)
        with open(path, "w", newline="\n") as f:
            f.write("*NODE, NSET=NALL\n")
            for i, (x, y) in enumerate(self.nodes):
                f.write(f"{i + 1},{x:.9g},{y:.9g},0\n")
            for k, els in self.elems.items():
                f.write(f"*ELEMENT, TYPE=CPS8R, ELSET={k}\n")
                for j, e in enumerate(els):
                    f.write(f"{off[k] + j + 1}," + ",".join(str(int(v)) for v in e) + "\n")
            f.write(body(off))
        return off


def surface_lines(name, elset_off, idx, face):
    return f"*SURFACE, NAME={name}, TYPE=ELEMENT\n" + "".join(f"{elset_off + k + 1},S{face}\n" for k in idx)


def cut_loads(ys, ids_col, M, Fs, Fn, b=B_EFF):
    """Consistent nodal forces on a straight cut x = const for sigma(y) = Fs/A - M y / I, tau(y) parabolic,
    along CPS8R edges (nodes ids_col with y positions ys, quadratic, ordered)."""
    A, I = b * T, b * T**3 / 12.0
    f = np.zeros((len(ys), 2))
    g, w = np.polynomial.legendre.leggauss(4)
    for e in range(0, len(ys) - 2, 2):
        y0, y2 = ys[e], ys[e + 2]
        for xi, wi in zip(g, w):
            N = np.array([xi * (xi - 1) / 2, 1 - xi**2, xi * (xi + 1) / 2])
            y = 0.5 * (y0 + y2) + 0.5 * (y2 - y0) * xi
            J = 0.5 * (y2 - y0)
            sig = Fs / A - M * y / I
            tau = 1.5 * Fn / A * (1 - (2 * y / T) ** 2)
            f[e:e + 3, 0] += N * sig * b * J * wi
            f[e:e + 3, 1] += N * tau * b * J * wi
    return f


def run_deck(inp: Path):
    """Solve one deck. LIMB-CROWN2 (12-12, coordinator): on Winder through tools/fe's queue (one job at a time), local
    only if Winder fails (the shared PC saturates and hit the 1800 s local timeout). Same deck, same method."""
    import os
    from tools.fe import ccx
    from tools.fe.case import settings
    if os.environ.get("PX2_ROOT2D_LOCAL") != "1":
        try:  # the runner only takes decks under the FE cache: own sub-folder there, results copied back
            import hashlib
            import shutil
            h = hashlib.sha256(inp.read_bytes()).hexdigest()[:10]
            jd = Path(settings()["cache"]) / f"limb_crown2_{h}"
            jd.mkdir(parents=True, exist_ok=True)
            jinp = jd / inp.name
            shutil.copyfile(inp, jinp)
            ccx.run_ccx(jinp, where="winder", timeout_s=5400.0)
            for ext in (".frd", ".dat", ".sta", ".log", ".cvg"):
                if (jd / f"{inp.stem}{ext}").exists():
                    shutil.copyfile(jd / f"{inp.stem}{ext}", inp.with_suffix(ext))
            return "CCX_DONE 0 winder"
        except Exception as e:  # noqa: BLE001
            print(f"winder failed for {inp.name} ({str(e)[:160]}); solving locally", flush=True)
    s = settings()
    out = ccx._run_local(s["ccx_local"], inp.parent, inp.stem, 2, 1800.0)
    log = (inp.parent / f"{inp.stem}.log").read_text(errors="replace") if (inp.parent / f"{inp.stem}.log").exists() else ""
    if not out.startswith("CCX_DONE 0") or "*ERROR" in log or not (inp.parent / f"{inp.stem}.frd").exists():
        bad = next((ln for ln in log.splitlines() if "*ERROR" in ln), out)
        raise RuntimeError(f"ccx failed for {inp.name}: {bad}")
    return out


def solve_finished(inp: Path) -> bool:
    """A cached .frd counts only if CalculiX finished it (a stopped local solve leaves a part-written .frd)."""
    frd, log = inp.with_suffix(".frd"), inp.with_suffix(".log")
    if not frd.exists():
        return False
    if log.exists():
        return "Total CalculiX Time" in log.read_text(errors="replace")[-4000:]
    return True  # older Winder results: no local .log, the .frd came back only from a finished solve


def strain_x(S, m, E1):
    """Fibre strain from the plane stresses (sxx, syy): eps_x = sxx/E1 - nu12 syy / E1."""
    return S[:, 0] / E1 - m["nu12"] * S[:, 1] / E1


# ------------------------------------------------------------------------------------------- root model
CROWN_R = 40.0
CUSHION = dict(n=2.0, s=(8.4345, 15.4345))
# CylLimbRetainerStock as saved by Gabriel (read 2026-12-11, SolidWorks, read-only): Sketch4 crown R 40.0 (D1), but
# Fillet2 (asymmetric, 5.0 / 1.0) blends it into the 20 deg side faces from 0.55 mm either side of the apex. The
# profile seen by the limb, sampled on the face at mid-width (z 20): (s from the apex, radial distance from the post
# axis), mm. Symmetric to 1e-3. Apex 4.85 above the post axis (n -7.00) = n -2.150, unchanged.
CAD_CROWN = [(0.0, 4.85), (0.17, 4.8496), (0.339, 4.8486), (0.509, 4.8468), (0.645, 4.8445), (0.773, 4.8411),
             (0.902, 4.8364), (1.03, 4.8304), (1.158, 4.8231), (1.286, 4.8146), (1.414, 4.8048), (1.541, 4.7939),
             (1.667, 4.7817), (1.793, 4.7683), (1.917, 4.7538), (2.041, 4.7381), (2.163, 4.7214), (2.283, 4.7035),
             (2.403, 4.6846), (2.52, 4.6648), (2.636, 4.644), (2.75, 4.6222), (2.861, 4.5996), (2.971, 4.5762),
             (3.078, 4.5521), (3.183, 4.5273), (3.285, 4.5018), (3.384, 4.4758), (3.481, 4.4493), (3.575, 4.4223),
             (3.666, 4.3951)]


class CadCrown:
    """Root geometry with the CAD crown profile (else RootGeometry's rear holder, cushion, apex)."""

    def __init__(self):
        from px2_twin.sims.draw_force.root import RootGeometry
        self.base = RootGeometry(crown_R=CROWN_R)
        self.crown_apex_s = self.base.crown_apex_s
        a = np.array(CAD_CROWN)
        ds = np.concatenate([-a[:0:-1, 0], a[:, 0]])
        x = np.concatenate([a[:0:-1, 1], a[:, 1]])
        from scipy.interpolate import CubicSpline
        self._sp = CubicSpline(ds, x)
        self.half = float(a[-1, 0])
        self.crown_edge_s = (self.crown_apex_s - self.half, self.crown_apex_s + self.half)

    def crown_n(self, s):
        s = np.asarray(s, float)
        ds = np.clip(s - self.crown_apex_s, -self.half, self.half)
        n = -7.0 + self._sp(ds)
        return n, self._sp(ds, 1)

    def crown_face_s(self):
        return self.crown_edge_s

    def front_tangent_deg(self):
        return math.degrees(math.atan(-float(self._sp(self.half, 1))))

    def local_radius(self, s):
        ds = float(s) - self.crown_apex_s
        d1, d2 = float(self._sp(ds, 1)), float(self._sp(ds, 2))
        return (1 + d1 * d1) ** 1.5 / abs(d2) if d2 else float("inf")

    def rear_n(self, s):
        return self.base.rear_n(s)


def root_geometry(geo="cad"):
    if geo == "cad":
        return CadCrown()
    if geo != "r40":  # LIMB-CROWN candidate profiles (docs/fe/limb_crown/crowns.py)
        sys.path.insert(0, str(HERE.parent / "limb_crown"))
        import crowns
        return crowns.OPTIONS[geo]()
    from px2_twin.sims.draw_force.root import RootGeometry
    return RootGeometry(crown_R=CROWN_R)


def root_case(state, mu=0.2, mat="nom", dens=1, E1=None, loads=None, geo="cad", ref=1, cushion=None):
    """ref > 1: third mesh (rework 12-11) = dens mesh plus the crown contact zone refined ref times along s and the
    limb / crown graded toward the contact face (t**1.4: first limb layer 0.04 mm at dens 2)."""
    loads = loads or json.loads((HERE / "loads.json").read_text(encoding="utf-8"))
    st = loads["states"][state]
    E1 = E1 or st["E_MPa"]
    m = MATERIALS[mat]
    g = root_geometry(geo)
    s_lo, s_hi = -58.0, loads["s_cut_root"]
    hf = 0.10 / dens
    cf = g.crown_face_s()
    zones = [(-45.0, -38.0, hf * 1.5), (cf[0] - 0.5, g.crown_edge_s[1] + 0.3, hf)]
    if geo != "r40":
        zones[1] = (g.crown_apex_s - 0.5, g.crown_edge_s[1], hf)
    hc = hf / ref
    if ref > 1:
        zones[1] = (zones[1][0], zones[1][1], hc)
    s_limb = grid1d(s_lo, s_hi, zones, 1.0 / dens)
    ny = int(16 * dens)
    d = Deck()
    # limb, uniform through the thickness (ref > 1: graded toward the crown face, j = 0)
    L = d.block("LIMB", s_limb, lambda x: np.full_like(x, T / 2), lambda x: np.full_like(x, -T / 2), ny,
                grade=(lambda t: t ** 1.4) if ref > 1 else None)
    # crown block: its top is the crown surface where defined (blends to 45 deg), bottom n -7.0 (post axis)
    e0, e1 = g.crown_edge_s
    if geo != "r40":
        sc_lo, sc_hi = e0, e1
    else:
        sc_lo, sc_hi = e0 + 1.0 - 1.0 * 0.7071 + 1e-4, e1 - 1.0 + 1.0 * 0.7071 - 1e-4
    s_cr = grid1d(sc_lo, sc_hi, [(g.crown_apex_s - 0.5, e1, hc * 1.2)], 0.5)
    crown_top = lambda x: g.crown_n(x)[0]
    C = d.block("CROWN", s_cr, crown_top, lambda x: np.full_like(x, -7.0), max(6, int(8 * dens)),
                grade=(lambda t: 1 - (1 - t) ** 1.4) if ref > 1 else (lambda t: t))  # nodes j=top at index -1
    # rear holder block: bottom = holder surface, top n +7
    s_rh = grid1d(-56.3 + 1e-6, -43.0 + 9.0, [(-45.0, -38.0, hf * 1.5)], 0.6 / dens)
    H = d.block("HOLDER", s_rh, lambda x: np.full_like(x, 7.0), lambda x: np.minimum(g.rear_n(x)[0], 6.0), max(6, int(6 * dens)))
    nL = len(d.nodes)
    # LIMB-CROWN: pre-squeezed TPU cushion (Gabriel 12-11), face n +2.0 over s 8.435..15.435 as the CAD has it,
    # 7.5 mm thick to its seat (held there), 5.0 mm wide (z). cushion = dict(E=MPa, nu=...)
    if cushion:
        s_cu = grid1d(CUSHION["s"][0], CUSHION["s"][1], [], 0.25 / dens)
        CU = d.block("CUSH", s_cu, lambda x: np.full_like(x, CUSHION["n"] + 7.5), lambda x: np.full_like(x, CUSHION["n"]), 8)
    # cut nodes (limb, last column), butt centre node
    cut_col = L[-1, :]
    ys = np.array([d.nodes[i - 1][1] for i in cut_col])
    Fsn = st["root_cut"]["F_root_sn"]
    fn = cut_loads(ys, cut_col, st["root_cut"]["M_Nmm"], Fsn[0], Fsn[1])
    butt = int(L[0, L.shape[1] // 2])
    k_c = 20.0 * min(m["E2"], AL6061["E"])

    def body(off):
        b = []
        b.append(f"*MATERIAL, NAME=LIMBM\n*ELASTIC, TYPE=ENGINEERING CONSTANTS\n{matline(m, E1)}")
        b.append(f"*MATERIAL, NAME=AL\n*ELASTIC\n{AL6061['E']},{AL6061['nu']}\n")
        b.append(f"*SOLID SECTION, ELSET=LIMB, MATERIAL=LIMBM\n{B_EFF:.6g}\n")
        b.append(f"*SOLID SECTION, ELSET=CROWN, MATERIAL=AL\n{B_EFF:.6g}\n")
        b.append(f"*SOLID SECTION, ELSET=HOLDER, MATERIAL=AL\n{B_EFF:.6g}\n")
        if cushion:
            b.append(f"*MATERIAL, NAME=TPU\n*ELASTIC\n{cushion['E']},{cushion['nu']}\n")
            b.append("*SOLID SECTION, ELSET=CUSH, MATERIAL=TPU\n5.0\n")
            b.append(surface_lines("CUBOT", off["CUSH"], d.surf["CUSH"]["bot"], 1))
            kcu = 20.0 * cushion["E"]
            b.append(f"*SURFACE INTERACTION, NAME=SICU\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{kcu:.6g}\n")
            b.append("*CONTACT PAIR, INTERACTION=SICU, TYPE=SURFACE TO SURFACE\nLTOP,CUBOT\n")
            fixu = sorted(set(int(v) for v in CU[:, -1] if v > 0))
            b.append("*NSET, NSET=FIXU\n" + "".join(f"{v},\n" for v in fixu) + "*BOUNDARY\nFIXU,1,2\n")
        b.append(surface_lines("LBOT", off["LIMB"], d.surf["LIMB"]["bot"], 1))
        b.append(surface_lines("LTOP", off["LIMB"], d.surf["LIMB"]["top"], 3))
        b.append(surface_lines("CTOP", off["CROWN"], d.surf["CROWN"]["top"], 3))
        b.append(surface_lines("HBOT", off["HOLDER"], d.surf["HOLDER"]["bot"], 1))
        for nm, ss, ms in (("SIC", "LBOT", "CTOP"), ("SIH", "LTOP", "HBOT")):
            b.append(f"*SURFACE INTERACTION, NAME={nm}\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{k_c:.6g}\n")
            if mu > 0:
                b.append(f"*FRICTION\n{mu:.4g},{k_c / 10:.6g}\n")
            b.append(f"*CONTACT PAIR, INTERACTION={nm}, TYPE=SURFACE TO SURFACE\n{ss},{ms}\n")
        fixc = sorted(set(int(v) for v in C[:, 0] if v > 0))
        fixh = sorted(set(int(v) for v in H[:, -1] if v > 0))
        b.append("*NSET, NSET=FIXC\n" + "".join(f"{v},\n" for v in fixc))
        b.append("*NSET, NSET=FIXH\n" + "".join(f"{v},\n" for v in fixh))
        b.append("*BOUNDARY\nFIXC,1,2\nFIXH,1,2\n")
        b.append(f"*BOUNDARY\n{butt},1,1\n")
        # weak n springs at the butt and the cut (rigid-body stabilisers, 0.5 N/mm; their force is reported)
        b.append(f"*ELEMENT, TYPE=SPRING1, ELSET=ESPR\n{sum(len(v) for v in d.elems.values()) + 1},{butt}\n"
                 f"{sum(len(v) for v in d.elems.values()) + 2},{int(cut_col[len(cut_col)//2])}\n")
        b.append("*SPRING, ELSET=ESPR\n2\n0.5\n")
        b.append("*STEP, INC=400\n*STATIC\n0.05,1.0,1e-6,0.1\n")
        b.append("*CLOAD\n" + "".join(f"{int(nid)},1,{fx:.9g}\n{int(nid)},2,{fy:.9g}\n" for nid, (fx, fy) in zip(cut_col, fn)))
        b.append("*NODE FILE\nU\n*EL FILE\nS\n*CONTACT FILE\nCDIS,CSTR\n*NODE PRINT, NSET=FIXC, TOTALS=ONLY\nRF\n"
                 "*NODE PRINT, NSET=FIXH, TOTALS=ONLY\nRF\n" + ("*NODE PRINT, NSET=FIXU, TOTALS=ONLY\nRF\n" if cushion else "")
                 + "*EL PRINT, ELSET=ESPR\nS\n*END STEP\n")
        return "".join(b)
    meta = dict(kind="root", state=state, mu=mu, mat=mat, dens=dens, E1=E1, geo=geo, **({"ref": ref} if ref > 1 else {}),
                **({"cushion": cushion} if cushion else {}),
                crown=("CAD 12-11: R 40 apex +-0.55, Fillet2 5.0/1.0 blends" if geo == "cad" else
                       "pure R 40 (STR-08)" if geo == "r40" else g.desc))
    key = hashlib.sha256(json.dumps([meta, st["root_cut"], len(d.nodes)], sort_keys=True).encode()).hexdigest()[:12]
    name = f"root_{geo}_{state}_{mat}_mu{int(mu*100):02d}_d{dens}{f'r{ref}' if ref > 1 else ''}{'_cu' if cushion else ''}_{key}"
    WORK.mkdir(parents=True, exist_ok=True)
    inp = WORK / f"{name}.inp"
    off = d.write(inp, body)
    return dict(inp=inp, deck=d, L=L, C=C, H=H, m=m, E1=E1, meta=meta, st=st, g=g, butt=butt, fn=fn)


def post_root(c):
    from tools.fe.ccx import read_frd
    inp, d, L = c["inp"], c["deck"], c["L"]
    frd = inp.with_suffix(".frd")
    if not solve_finished(inp):
        run_deck(inp)
    r = read_frd(frd, len(d.nodes))
    X = np.array(d.nodes)
    U, S = r["DISP"], r["STRESS"]
    CT = r.get("CONTACT")
    m, E1, g = c["m"], c["E1"], c["g"]
    bot = L[0::2, 0]
    top = L[0::2, -1]
    sb, st_ = X[bot - 1, 0], X[top - 1, 0]
    eps_b = strain_x(S[bot - 1], m, E1) * 100
    eps_t = strain_x(S[top - 1], m, E1) * 100
    # contact on the limb's bottom (crown) and top (holder)
    cp_b = CT[bot - 1, 3] if CT is not None else np.zeros(len(bot))
    cp_t = CT[top - 1, 3] if CT is not None else np.zeros(len(top))
    cp_b = np.nan_to_num(cp_b)
    cp_t = np.nan_to_num(cp_t)
    on = cp_b > 0.5
    crown_lo, crown_hi = g.crown_face_s()
    s_on = sb[on]
    # interior stresses of the limb (all limb nodes)
    lim_nodes = np.unique(L[L > 0])
    xl = X[lim_nodes - 1]
    Sl = S[lim_nodes - 1]
    near = (xl[:, 0] > -50) & (xl[:, 0] < c["meta"].get("s_post_hi", 40.0))
    k_tau = np.argmax(np.abs(Sl[:, 3]) * near)
    k_syt = np.argmax(Sl[:, 1] * near)
    k_syc = np.argmin(Sl[:, 1] * near)
    # cushion gap: cushion flat n +2.0 minus the limb's top face, over the flat
    kc = (st_ >= CUSHION["s"][0]) & (st_ <= CUSHION["s"][1])
    top_n = X[top - 1, 1] + U[top - 1, 1]
    gap = CUSHION["n"] - top_n[kc]
    # root rotation: slope of the limb centreline between the crown and the holder (deformed), deg
    # limb tangent at the front end of the crown contact (deformed bottom face), deg, + = turning toward -n
    xb = X[bot - 1] + U[bot - 1, :2]
    if s_on.size:
        j = int(np.argmin(np.abs(sb - s_on.max())))
        rot = -math.degrees(math.atan2(xb[j + 2, 1] - xb[j - 2, 1], xb[j + 2, 0] - xb[j - 2, 0]))
    else:
        rot = float("nan")
    front_tangent = g.front_tangent_deg() if hasattr(g, "front_tangent_deg") else         math.degrees(math.asin((crown_hi - g.crown_apex_s) / CROWN_R))
    p_s = float(sb[int(np.argmax(cp_b))])
    r_loc = g.local_radius(p_s) if hasattr(g, "local_radius") else CROWN_R
    zone = (sb > -45) & (sb < 40)
    ib = int(np.argmin(np.where(zone, eps_b, 1e9)))
    it = int(np.argmax(np.where(zone, eps_t, -1e9)))
    # line load on the crown (N/mm of width) and the flat-pressure equivalent
    lb = cp_b[on]
    out = dict(
        **c["meta"],
        top_max_pct=float(eps_t[it]), top_max_s=float(st_[it]),
        bot_min_pct=float(eps_b[ib]), bot_min_s=float(sb[ib]),
        peak_abs_pct=float(max(eps_t[it], -eps_b[ib])),
        crown_contact_s=[float(s_on.min()), float(s_on.max())] if s_on.size else None,
        crown_face_s=[float(crown_lo), float(crown_hi)],
        crown_margin_mm=float(crown_hi - s_on.max()) if s_on.size else None,
        on=("crown" if s_on.size and s_on.max() <= crown_hi and s_on.min() >= crown_lo else "blend") if s_on.size else "none",
        p_crown_max_MPa=float(cp_b.max()), p_crown_max_flat_MPa=float(cp_b.max() * B_EFF / B_FLAT),
        p_crown_at_s=float(sb[int(np.argmax(cp_b))]),
        p_holder_max_MPa=float(cp_t.max()), p_holder_at_s=float(st_[int(np.argmax(cp_t))]),
        tau_max_MPa=float(Sl[k_tau, 3]), tau_at=[float(xl[k_tau, 0]), float(xl[k_tau, 1])],
        sig_n_max_MPa=float(Sl[k_syt, 1]), sig_n_max_at=[float(xl[k_syt, 0]), float(xl[k_syt, 1])],
        sig_n_min_MPa=float(Sl[k_syc, 1]), sig_n_min_at=[float(xl[k_syc, 0]), float(xl[k_syc, 1])],
        cushion_gap_min_mm=float(gap.min()), cushion_gap_max_mm=float(gap.max()),
        limb_tangent_at_contact_deg=rot, crown_front_tangent_deg=front_tangent,
        crown_margin_deg=front_tangent - rot, crown_local_radius_at_peak_mm=float(r_loc),
        n_nodes=len(d.nodes),
        profile=dict(s_top=[round(float(v), 3) for v in st_], eps_top=[round(float(v), 5) for v in eps_t],
                     s_bot=[round(float(v), 3) for v in sb], eps_bot=[round(float(v), 5) for v in eps_b],
                     p_bot=[round(float(v), 3) for v in cp_b], p_top=[round(float(v), 3) for v in cp_t]),
    )
    # beam check away from the ends: twin rigid-clamp strain at s 30 vs this model at s 30
    prof = c["st"]["profile"]
    tw_top = float(np.interp(30.0, prof["s"], prof["top_pct"]))
    out["beam_check_s30"] = dict(twin_top_pct=tw_top, fe_top_pct=float(np.interp(30.0, st_, eps_t)),
                                 diff_pct=float((np.interp(30.0, st_, eps_t) - tw_top) / tw_top * 100))
    # equilibrium: holder + crown reaction vs applied
    out["applied_N"] = [float(c["fn"][:, 0].sum()), float(c["fn"][:, 1].sum())]
    return out


def solve_root(state, **kw):  # noqa: D103
    c = root_case(state, **kw)
    o = post_root(c)
    print(f"{o['state']:10s} {o['mat']:5s} mu {o['mu']:.2f} d{o['dens']}: peak {o['peak_abs_pct']:.4f} % "
          f"(top {o['top_max_pct']:.4f} @ {o['top_max_s']:.2f}, bot {o['bot_min_pct']:.4f} @ {o['bot_min_s']:.2f}) "
          f"contact {o['crown_contact_s']} on {o['on']} R_loc {o['crown_local_radius_at_peak_mm']:.1f} margin {o['crown_margin_mm']} p {o['p_crown_max_flat_MPa']:.1f} MPa "
          f"holder {o['p_holder_max_MPa']:.1f}; tau {o['tau_max_MPa']:.1f}; sn {o['sig_n_min_MPa']:.1f}/{o['sig_n_max_MPa']:.1f}; "
          f"gap {o['cushion_gap_min_mm']:.3f}..{o['cushion_gap_max_mm']:.3f}; tangent {o['limb_tangent_at_contact_deg']:.2f} (margin {o['crown_margin_deg']:.2f} deg); "
          f"beam s30 {o['beam_check_s30']['diff_pct']:+.2f} %; n {o['n_nodes']}", flush=True)
    return o


if __name__ == "__main__":
    args = sys.argv[1:] or ["full"]
    for a in args:
        solve_root(a)
