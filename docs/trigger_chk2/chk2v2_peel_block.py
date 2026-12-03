"""TRIG-CHK2 (second pass): peel of the trigger release block bond (TRIG-FIX 5.4 / 5.5), 2D plane-strain continuum.

Geometry (frame B, TRIG-FIX spec regenerated with px2_twin.sims.latch_contact.trigger_v3): the O1 block (its exact
polygon `L["_trig_blade"]`) and the 7075 trigger body (the generated union minus the block), the body moved t away
from the block along the back normal so that a bond layer of thickness t lies on the back wherever the body backs
it. Ends of the pocket unbonded (gap t). Lips over the side steps (|y| 2.75-3.5) are out of plane: not in the 2D model.
Grid: rectilinear Q4 aligned with the block back (u along the back from the back corner B(-196.4698, 1.3964), v along
the back normal, + into the block), graded to h_min at the bond lines, whole trigger meshed.
Load: roller (Ø6) normal to the R6 face arc at contact points from the latch contact to the release tangent, N_st =
TRIG-FIX run maximum (380.4 N at 600 N, 327.6 N at 517 N), per mm over the 5.0 roller width, Hertz patch b 0.044,
friction +-0.005 N. Supports: the pin holds the Ø3 bore arc (+-60 deg) facing the reaction; the finger (groove
B(-216.9843, -23.7656), along the pull direction) balances the moment about the pivot.

    python docs/trigger_chk2/chk2v2_peel_block.py      -> docs/trigger_chk2/chk2v2_peel_block.json
Loads simulated; stresses and adhesive constants assumed; nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from shapely.geometry import LineString, Point, Polygon
from shapely.prepared import prep

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))
import trigchk2_peel as P  # noqa: E402  (graded grid)

SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
OUT = HERE / "chk2v2_peel_block.json"
BACK0, BACK1 = np.array([-196.4698, 1.3964]), np.array([-197.4674, -2.2067])
LBACK = float(np.linalg.norm(BACK1 - BACK0))
EU = (BACK1 - BACK0) / LBACK
EV = np.array([-EU[1], EU[0]])
if np.dot(EV, np.array([-198.973, -0.149]) - BACK0) < 0:
    EV = -EV                                        # + v into the block (toward the face)
FACE_C, FACE_R = np.array([-193.1905, -1.7504]), 6.0
C_LATCH, TANGENT = np.array([-198.9730, -0.1494]), np.array([-198.6769, 0.6785])
T_PIV, R_BORE = np.array([-215.89, 6.0]), 1.5
FINGER = np.array([-216.9843, -23.7656])
N_ST = {517: 327.6, 600: 380.4}
W_ROLL = 5.0
B_HZ = 0.044
MAT = {1: (210e3, 0.29), 3: (71.7e3, 0.33)}
NU_A = 0.38
LEVELS = {1: (0.02, 2, 0.25), 2: (0.01, 4, 0.15), 3: (0.005, 8, 0.10)}


def to_uv(p):
    d = np.asarray(p) - BACK0
    return np.array([d @ EU, d @ EV])


def to_B(u, v):
    return BACK0 + u * EU + v * EV


def geometry():
    from px2_twin.sims.latch_contact import trigger_v3 as G
    spec = json.loads(SPEC.read_text())
    store = {}
    orig = G._trigger

    def wrap(p, L, cad, sb):
        trig, f = orig(p, L, cad, sb)
        store["blade"], store["trig"] = L["_trig_blade"], trig
        return trig, f
    G._trigger = wrap
    try:
        G.generate(spec["parameters"])
    finally:
        G._trigger = orig
    blade = store["blade"]
    body = store["trig"].difference(blade.buffer(1e-6))
    body = body.difference(Point(*T_PIV).buffer(R_BORE, quad_segs=64))
    return blade, body


def contacts(n=7):
    """Contact points from the latch contact to the release tangent along the R6 face arc, with inward normals."""
    a0 = math.atan2(*(C_LATCH - FACE_C)[::-1])
    a1 = math.atan2(*(TANGENT - FACE_C)[::-1])
    out = []
    for k in range(n):
        a = a0 + (a1 - a0) * k / (n - 1)
        p = FACE_C + FACE_R * np.array([math.cos(a), math.sin(a)])
        out.append((p, (FACE_C - p) / FACE_R))
    return out


class Block:
    def __init__(self, t, E_a, level, blade, body):
        self.t, self.E_a = t, E_a
        h_min, nb, h_max = LEVELS[level]
        uvb = np.array([to_uv(q) for q in body.exterior.coords])
        uvs = np.array([to_uv(q) for q in blade.exterior.coords])
        lo = uvb.min(axis=0) - 0.1
        hi = uvb.max(axis=0) + 0.1
        cu = [to_uv(c)[0] for c, _ in contacts()]
        cv = [to_uv(c)[1] for c, _ in contacts()]
        ub = [0.0, LBACK, uvs[:, 0].min(), uvs[:, 0].max()] + [c + d for c in cu for d in (-B_HZ, B_HZ)] + \
            list(np.arange(-1.0, LBACK + 1.0, 0.25))
        vb = [0.0, -t, uvs[:, 1].max()] + cv + list(np.arange(-3.0, 2.6, 0.25))
        self.u = P.graded(ub, lo[0], hi[0], h_min, h_max)
        v = P.graded(vb, lo[1], hi[1], h_min, h_max)
        v = np.r_[v[(v <= -t + 1e-9) | (v >= 1e-9)], np.linspace(-t, 0.0, nb + 1)]
        self.v = np.unique(np.round(v, 9))
        self.blade = prep(blade)
        self.body_shift = prep(Polygon([to_uv(q) - np.array([0.0, -t]) * 0 for q in body.exterior.coords]))
        self.body_uv = prep(Polygon([to_uv(q) for q in body.exterior.coords]))
        self.blade_uv = prep(Polygon([to_uv(q) for q in blade.exterior.coords]))
        self._cells()

    def mat(self, u, v):
        t = self.t
        if self.blade_uv.contains(Point(u, v)):
            return 1
        if -t < v < 0 and 0 < u < LBACK and self.body_uv.contains(Point(u, v - 0.02)):
            return 2                                       # bond on the back, where a floor backs it
        # body moved t away from the block (along -v) near the block; elsewhere the body as drawn
        near = -t - 1e-9 < v < 2.6 and -0.5 < u < LBACK + 0.5
        if near:
            return 3 if self.body_uv.contains(Point(u, v + t)) and not self.blade_uv.contains(Point(u, v + t)) and v < -t + 1e-12 or \
                (v >= 0 and self.body_uv.contains(Point(u, v)) and not self._pocket_end(u, v)) else 0
        return 3 if self.body_uv.contains(Point(u, v)) else 0

    def _pocket_end(self, u, v):
        """Gap t around the block ends (unbonded pocket walls)."""
        for du, dv in ((self.t, 0), (-self.t, 0), (0, -self.t), (0, self.t)):
            if self.blade_uv.contains(Point(u + du, v + dv)):
                return True
        return False

    def _cells(self):
        u, v = self.u, self.v
        uc, vc = 0.5 * (u[:-1] + u[1:]), 0.5 * (v[:-1] + v[1:])
        nv = len(v)
        cells, mats = [], []
        for i, a in enumerate(uc):
            for j, b in enumerate(vc):
                m = self.mat(a, b)
                if m:
                    n0 = i * nv + j
                    cells.append([n0, n0 + nv, n0 + nv + 1, n0 + 1])
                    mats.append(m)
        self.cells, self.mats = np.array(cells), np.array(mats)
        U, V = np.meshgrid(u, v, indexing="ij")
        self.P = np.c_[U.ravel(), V.ravel()]
        used = np.unique(self.cells)
        self.map = -np.ones(len(self.P), int)
        self.map[used] = np.arange(len(used))
        self.Pu = self.P[used]

    def D(self, m):
        if m == 2:
            E, nu = self.E_a * 1e3, NU_A
        else:
            E, nu = MAT[m]
        c = E / ((1 + nu) * (1 - 2 * nu))
        return c * np.array([[1 - nu, nu, 0], [nu, 1 - nu, 0], [0, 0, (1 - 2 * nu) / 2]])

    def assemble(self):
        cn = self.map[self.cells]
        X = self.Pu[cn]
        a = X[:, 1, 0] - X[:, 0, 0]
        b = X[:, 3, 1] - X[:, 0, 1]
        g = 1 / math.sqrt(3)
        xi_n, et_n = np.array([-1, 1, 1, -1.0]), np.array([-1, -1, 1, 1.0])
        Dm = np.array([self.D(m) for m in self.mats])
        Ke = np.zeros((len(cn), 8, 8))
        for xi, et in ((-g, -g), (g, -g), (g, g), (-g, g)):
            dNx = (xi_n * (1 + et * et_n) / 4)[None, :] * (2 / a)[:, None]
            dNy = (et_n * (1 + xi * xi_n) / 4)[None, :] * (2 / b)[:, None]
            B = np.zeros((len(cn), 3, 8))
            B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
            Ke += np.einsum("eki,ekl,elj->eij", B, Dm, B) * (a * b / 4)[:, None, None]
        dof = np.stack([2 * cn, 2 * cn + 1], axis=2).reshape(len(cn), 8)
        n = 2 * len(self.Pu)
        self.K = coo_matrix((Ke.ravel(), (np.repeat(dof, 8, axis=1).ravel(), np.tile(dof, (1, 8)).ravel())),
                            shape=(n, n)).tocsc()
        self._dof, self._Dm, self._a, self._b = dof, Dm, a, b

    def point_load(self, pB, dirB, total=1.0, half=B_HZ, solid=1):
        """Distribute `total` (N per mm) in direction dirB over the nodes of material `solid` cells within `half`
        (at least 3 nodes) of pB."""
        puv, duv = to_uv(pB), np.array([np.asarray(dirB) @ EU, np.asarray(dirB) @ EV])
        nodes = np.unique(self.map[self.cells[self.mats == solid]])
        d = np.hypot(*(self.Pu[nodes] - puv).T)
        sel = nodes[d <= max(half, np.sort(d)[2])]
        w = np.maximum(1e-3, 1 - (d[np.isin(nodes, sel)] / max(half, d[np.isin(nodes, sel)].max())) ** 2)
        f = np.zeros(2 * len(self.Pu))
        f[2 * sel] += total * duv[0] * w / w.sum()
        f[2 * sel + 1] += total * duv[1] * w / w.sum()
        return f

    def solve(self, f):
        Fs = np.array([f[0::2].sum(), f[1::2].sum()])
        Fs_B = Fs[0] * EU + Fs[1] * EV
        rdir = -Fs_B / np.linalg.norm(Fs_B)
        piv = to_uv(T_PIV)
        d = self.Pu - piv
        r = np.hypot(d[:, 0], d[:, 1])
        rdir_uv = np.array([rdir @ EU, rdir @ EV])
        on = (r < R_BORE + 0.3) & (r > R_BORE - 0.05)
        fixed = np.where(on & ((d @ rdir_uv) / np.maximum(r, 1e-9) > 0.5))[0]   # pin bears along rdir
        n = 2 * len(self.Pu)
        fd = np.r_[2 * fixed, 2 * fixed + 1]
        free = np.setdiff1d(np.arange(n), fd)
        u = np.zeros(n)
        u[free] = splu(self.K[free][:, free]).solve(f[free])
        return u

    def bond(self, u):
        sel = np.where(self.mats == 2)[0]
        dof = self._dof[sel]
        a, b = self._a[sel], self._b[sel]
        dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
        dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(sel), 3, 8))
        B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
        sig = np.einsum("eij,ejk,ek->ei", self._Dm[sel], B, u[dof])
        X = self.Pu[self.map[self.cells[sel]]].mean(axis=1)
        return X, sig


def moment_about_pivot(M, f):
    piv = to_uv(T_PIV)
    d = M.Pu - piv
    return float((d[:, 0] * f[1::2] - d[:, 1] * f[0::2]).sum())


def run(args):
    t, E_a, level = args
    blade, body = geometry()
    M = Block(t, E_a, level, blade, body)
    M.assemble()
    # finger force direction: perpendicular to the pivot->groove arm
    arm = FINGER - T_PIV
    fdir = np.array([-arm[1], arm[0]]) / np.linalg.norm(arm)
    res = []
    for k, (c, n_in) in enumerate(contacts()):
        tang = np.array([-n_in[1], n_in[0]])
        rows = {}
        for mu in (0.0, 0.005, -0.005):
            f = M.point_load(c, n_in + mu * tang, 1.0 / W_ROLL)
            ff = M.point_load(FINGER, fdir, 1.0, half=0.3, solid=3)
            f = f - moment_about_pivot(M, f) / moment_about_pivot(M, ff) * ff
            uu = M.solve(f)
            X, sig = M.bond(uu)
            sn = sig[:, 1]
            al = X[:, 0]
            vrow = np.unique(np.round(X[:, 1], 9))
            mid = np.isin(np.round(X[:, 1], 9), vrow[len(vrow) // 2 - 1: len(vrow) // 2 + 1])
            o = np.argsort(al[mid])
            sm, am = sn[mid][o], al[mid][o]
            far = (al - al.min() > t) & (al.max() - al > t)
            ds = np.gradient(am)
            rows[mu] = {"peel_mid_peak": float(sm.max()), "at_u": float(am[np.argmax(sm)]),
                        "peel_away": float(sn[far].max()), "comp_away": float(-sn[far].min()),
                        "shear_away": float(np.abs(sig[far, 2]).max()), "tension_len": float(ds[sm > 0].sum()),
                        "bonded_u": [float(al.min()), float(al.max())],
                        "tension_force": float((np.clip(sm, 0, None) * ds).sum())}
        res.append({"contact_B": [round(float(x), 4) for x in c], "u_on_back": round(float(to_uv(c)[0]), 3), "per_N": rows})
    return {"t": t, "E_a": E_a, "level": level, "n_nodes": int(len(M.Pu)), "rows": res}


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    if argv and argv[0] == "one":
        r = run((0.05, 3.0, int(argv[1]) if len(argv) > 1 else 1))
        print("nodes", r["n_nodes"])
        for row in r["rows"]:
            x = row["per_N"][0.0]
            print(row["contact_B"], "u", row["u_on_back"], "bonded u", [round(q, 3) for q in x["bonded_u"]],
                  "600N peel", round(x["peel_mid_peak"] * 380.4, 1), "at u", round(x["at_u"], 3),
                  "away", round(x["peel_away"] * 380.4, 1), "comp", round(x["comp_away"] * 380.4, 1), "len", round(x["tension_len"], 3), "F", round(x["tension_force"] * 380.4, 1))
        return
    jobs = [(t, E_a, 2) for t in (0.02, 0.05, 0.08) for E_a in (2.0, 3.0)] + [(0.05, 3.0, 1), (0.05, 3.0, 3)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(run, jobs))
    out = {"doc": __doc__.split("\n\n")[0], "N_st_run_max_N": N_ST, "W_roller_mm": W_ROLL, "runs": []}
    for r in res:
        rec = {k: r[k] for k in ("t", "E_a", "level", "n_nodes")}
        for F in (517, 600):
            N = N_ST[F]
            pk = max((x["peel_mid_peak"], row["contact_B"], x["at_u"]) for row in r["rows"] for x in row["per_N"].values())
            rec[f"{F}_peel_mid_peak_MPa"] = round(pk[0] * N, 1)
            rec[f"{F}_peel_at"] = {"contact_B": pk[1], "u": round(pk[2], 3)}
            rec[f"{F}_peel_away_MPa"] = round(max(x["peel_away"] for row in r["rows"] for x in row["per_N"].values()) * N, 1)
            rec[f"{F}_comp_away_MPa"] = round(max(x["comp_away"] for row in r["rows"] for x in row["per_N"].values()) * N, 1)
            rec[f"{F}_shear_away_MPa"] = round(max(x["shear_away"] for row in r["rows"] for x in row["per_N"].values()) * N, 1)
            rec[f"{F}_tension_len_mm"] = round(max(x["tension_len"] for row in r["rows"] for x in row["per_N"].values()), 3)
            rec[f"{F}_tension_force_N_per_mm_width"] = round(max(x["tension_force"] for row in r["rows"] for x in row["per_N"].values()) * N, 1)
        rec["per_contact_600_mu0"] = [{"contact_B": row["contact_B"], "u": row["u_on_back"],
                                       "peel": round(row["per_N"][0.0]["peel_mid_peak"] * 380.4, 1),
                                       "at_u": round(row["per_N"][0.0]["at_u"], 3),
                                       "tension_len": round(row["per_N"][0.0]["tension_len"], 3)} for row in r["rows"]]
        rec["bonded_u"] = [round(q, 3) for q in r["rows"][0]["per_N"][0.0]["bonded_u"]]
        out["runs"].append(rec)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for rec in out["runs"]:
        print({k: v for k, v in rec.items() if k != "per_contact_600_mu0"})


if __name__ == "__main__":
    main(sys.argv[1:])
