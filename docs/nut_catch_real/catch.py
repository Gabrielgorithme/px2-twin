"""NUT-CATCH-REAL: is the squeezed string / unfinished release of TRIG-TOL-REAL's draw sh13 real, and from which catch height.

Same latch as TRIG-TOL-REAL (docs/trig_tol_real/tol_real.py: CAD outlines, px2_twin latch_contact), nothing edited there. Two tools:
  sim_row()  the latch sim's own cocking and release, with its start pose, its step sizes, its overlap tolerance and the
             string radius made variable;
  Path       exact rigid contact of the nut outline on the sear's nose dowel along the whole opening (no step, no
             tolerance), giving the "dip": the smallest angle between the contact normal and the line to the sear pivot.
             If friction's cone is wider than the dip, a slowly pushed nut cannot turn the sear (SEAR-CAD release lock).
Catch height h (mm, nut frame): + = proud, the face moved toward the dowel = nearer the bore. The nut drawing's
"bore centre to catch face 2.04 +-0.05" then reads 2.04 - h.

    python docs/nut_catch_real/catch.py sign|steps|sweep|exact|share|dyn|table
Labels: geometry from CAD exports; angles simulated / computed; friction, springs, tolerance bands assumed; dyn = estimate.
"""
import inspect
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trig_tol_real"))
import tol_real as T  # noqa: E402
import real_load as RL  # noqa: E402
import px2_twin.sims.latch_contact.sim as SIM  # noqa: E402

H = T.H
RAW = ROOT / "audit_out" / "nut_catch_real"
RP, SPRING, ARM = 1.5, 69.0, 8.83       # sear pivot radius mm; sear + trigger spring N mm (judge.py); string arm on the nut mm (dyn.py)
FACE_NOM = 2.04                         # drawing rev B, bore centre to catch face
MUS = {0.05: "mu005", 0.15: "mu015", 0.30: "mu030"}
T.COL.setdefault("mu015", dict(mu=0.15, S1=139.05, P02=41.8, mu_st=0.005))


# ------------------------------------------------------------------ the latch as the sim gets it
def split_draws():
    """TRIG-TOL-REAL's 28 draws with the nut's own terms taken apart: {name: (tol without them, catch h, nut pivot B)}.
    Those draws carry the catch term and the nut pivot on the nose dowel: nose z = seat - nut pivot + face term, so a
    positive face term lifts the dowel off the catch: it is a LOW catch (see the `sign` check). Here h = -face term."""
    import copy
    import hold_twin
    g = np.random.default_rng(1221)                     # selfhold.tols
    u = lambda a, k=2: [float(v) for v in g.uniform(-a, a, k)]
    out = {}
    for i, d in enumerate(hold_twin.mc_devs()[:12]):
        t = copy.deepcopy(T.map_sb(d))
        t["nose"] = list(map(float, d["tol_nose_dowel_B"]))
        out[f"sb{i:02d}"] = (t, -float(d["tol_ns_face_mm"]), [float(v) for v in d["_piv"]["nut"]])
    ref = H.tols()
    for i in range(16):
        ns, nz, pn = u(0.08, 1)[0], u(0.02), u(0.048)
        t = {"nose": nz, "axle": u(0.02), "blk": u(0.07), "piv": {"sear": u(0.048), "trigger": u(0.048)}}
        assert abs(nz[1] - pn[1] + ns - ref[i]["nose"][1]) < 1e-12
        out[f"sh{i:02d}"] = (t, -ns, pn)
    return out


def cfg_of(F, mu, tol=None, h=0.0, nut_piv=(0.0, 0.0), rest=-1.00):
    """(sim cfg, design) for one build; h and the nut pivot move the nut itself."""
    o = T.case("ncr", F, MUS[mu], rest, tol=tol)
    b = pickle.loads(RL._base_pickle().read_bytes())
    d = b["design"].model_copy(deep=True)
    d.latch.mu, d.latch.mu_st = o["mu"], o["mu_st"]
    d.latch.trigger_spring_torque_Nmm, d.latch.sear_spring_torque_Nmm = o["S1"], o["P02"]
    d.latch.profile_spec_file = H.make_spec(o)
    c = SIM._build_latch_cfg(d, b["cad"])
    c["parts"]["sear"]["max"], c["nut"]["thMax"] = H.CADMAX["sear_max"], H.CADMAX["nut_max"]
    p = np.asarray(c["nut"]["poly"], float)             # N frame: x = -B x
    e = np.array([0.0437, 0.99904])                     # outward normal of the catch face in N (face at 2.5 deg in B)
    on = (p[:, 0] > 4.15) & (p[:, 1] > -3.0) & (p[:, 1] < -2.2)          # catch face, its rounded edge, end of the nose
    assert 8 <= on.sum() <= 14, on.sum()
    flat = p[on & (np.abs(p @ e + FACE_NOM) < 0.003)]
    assert len(flat) == 2 and abs(float(np.mean(flat @ e)) + 2.0395) < 0.002, flat @ e
    p[on] += h * e
    c["nut"]["poly"] = p.tolist()
    c["nut"]["pivot"] = [c["nut"]["pivot"][0] - nut_piv[0], c["nut"]["pivot"][1] + nut_piv[1]]
    return c, d


def sim_class(k=1.0):
    """The latch sim with its relax string step (0.08 mm) times k; k = 1 is the sim itself."""
    if k == 1.0:
        return SIM._LatchSim
    src = inspect.getsource(SIM._LatchSim)
    assert src.count("self.sx -= 0.08") == 1
    ns = dict(SIM.__dict__)
    exec(src.replace("self.sx -= 0.08", f"self.sx -= {0.08 * k}"), ns)
    return ns["_LatchSim"]


def feel(res, curve):
    """Hold at latch and at half travel (deg), pull at r 38 mm (N), read as selfhold.job does."""
    b = res["sear_break_deg"]
    q = sorted({round(s.trigger_deg, 6): s.neutral_deg for s in curve if s.sear_held and s.neutral_deg is not None}.items())
    if not b or len(q) < 2:
        return {}
    st = [v for k, v in res["peak_models"].items() if k in ("statics", "statics_cad_seat", "statics_flat")]
    return {"hold_latch_deg": float(res["latched_fi"]["neutral_deg"]), "hold_half_deg": float(np.interp(0.5 * b, *zip(*q))), "pull_r38_N": min(st)}


def sim_row(o):
    """o: F, mu, tol, h, nut_piv, start ('sim' = its own; 'open' = nut really at its open stop), k (travel, trigger and
    string steps), overlap (TOL mm), rs (string radius change mm)."""
    try:
        T._cache_cad()
        c, d = cfg_of(o["F"], o["mu"], o.get("tol"), o.get("h", 0.0), o.get("nut_piv", (0.0, 0.0)), o.get("rest", -1.00))
        k = o.get("k", 1.0)
        if o.get("mu_k"):                               # another friction with the springs of the nearest set
            c["mu"] = d.latch.mu = o["mu_k"]
        c["string"] = {**c["string"], "r": c["string"]["r"] + o.get("rs", 0.0)}
        tol0 = SIM.TOL
        try:
            SIM.TOL = o.get("overlap", tol0)
            C = sim_class(o.get("ks", k))
            C.reset.__globals__["TOL"] = SIM.TOL
            s = C(c)
            if o.get("start_deg") is not None:          # nut left part closed by hand before the string comes back
                c["nut"]["start"], c["nut"]["startAngle"] = "hand", o["start_deg"]
            if o.get("start") == "open":                # the opening of the nut is a set-up, not a test: no friction in it
                orig, mp = s.reset, s.minPush

                def reset():
                    s.minPush = 0.5
                    orig()
                    s.minPush = mp
                s.reset = reset
            s.reset()
            th0 = s.nut.deg
            res, fr, curve = s.auto_test(travel_step=d.solver.latch_travel_step_mm * k, f_string=o["F"], lt_spec=d.latch,
                                     trigger_step_deg=d.solver.latch_trigger_step_deg * k)
        finally:
            SIM.TOL = tol0
        last = fr[-1]
        r = {"nut_start_deg": th0, "squeeze_mm": res["maxInterf"], "at_travel_mm": res["interfAt"], "captured": bool(res["captured"]),
             "released": res["released"], "nut_latched_deg": res["thLatched"], "nut_rear_deg": res["thRear"],
             "latch_travel_mm": res["latchT"], **feel(res, curve), "break_deg": res["sear_break_deg"], "nut_end_deg": last.nut_deg, "sear_end_deg": last.sear_deg}
    except Exception as e:  # noqa: BLE001  reported as a row
        import traceback
        r = {"error": repr(e), "tb": traceback.format_exc()[-800:]}
    return {"name": o["name"], "opt": {a: b for a, b in o.items() if a not in ("name", "tol")}, **r}


# ------------------------------------------------------------------ exact release path
def rot(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s], [s, c]])


class Path_:
    """Nut outline on the nose dowel along the opening (SEAR-CAD fast.py's construction, on this latch)."""

    def __init__(self, c):
        p = np.asarray(c["nut"]["poly"], float)
        self.ring, self.poly = shapely.LinearRing(p), shapely.Polygon(p)
        shapely.prepare(self.ring), shapely.prepare(self.poly)
        rings = [np.asarray(r, float) for r in c["parts"]["sear"]["poly_vs_nut"]]
        q = min(rings, key=lambda r: abs(np.ptp(r[:, 0]) - 3.0) + abs(np.ptp(r[:, 1]) - 3.0))
        q = np.unique(q.round(9), axis=0)
        self.dc = 0.5 * (q.min(0) + q.max(0))
        self.r = float(np.hypot(*(q - self.dc).T).mean())
        self.S, self.N = np.array(c["parts"]["sear"]["pivot"], float), np.array(c["nut"]["pivot"], float)

    def touch(self, D):
        d = D - self.N

        def f(th):
            a = np.radians(np.atleast_1d(th))
            x, y = np.cos(a) * d[0] + np.sin(a) * d[1], -np.sin(a) * d[0] + np.cos(a) * d[1]
            P = shapely.points(np.c_[x, y])
            e = shapely.distance(self.ring, P)
            return np.where(shapely.contains(self.poly, P), -e, e) - self.r, np.c_[x, y]
        th = np.arange(-8.0, 30.0, 0.1)
        g = f(th)[0]
        i = int(np.argmax(g <= 0))
        if g[0] <= 0 or g[i] > 0:
            return None
        lo, hi = th[i - 1], th[i]
        for _ in range(30):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if f(m)[0][0] > 0 else (lo, m)
        q = f(lo)[1][0]
        cl = np.array(self.ring.interpolate(self.ring.project(shapely.Point(q))).coords[0])
        return lo, rot(lo) @ cl + self.N

    def state(self, al):
        D = rot(al) @ self.dc + self.S
        t = self.touch(D)
        if t is None:
            return None
        th, C = t
        n = (D - C) / np.linalg.norm(D - C)
        rs, rn = C - self.S, C - self.N
        cr = lambda a, b: float(a[0] * b[1] - a[1] * b[0])
        return {"sear": al, "nut": th, "R": float(np.hypot(*rs)), "push": math.degrees(math.atan2(abs(cr(rs, n)), abs(float(rs @ n)))),
                "nut_arm": abs(cr(rn, n)), "sg": cr(rs, n)}

    def path(self, a0=3.0, a1=-24.0, da=0.5):
        s = [x for x in (self.state(a) for a in np.arange(a0, a1, -da)) if x]
        m = min(s, key=lambda x: x["push"])
        f = [x for x in (self.state(a) for a in np.arange(m["sear"] + 0.6, m["sear"] - 0.6, -0.02)) if x]
        return s, min(f, key=lambda x: x["push"])

    def dip(self):
        return self.path()[1]


def lock(d, mu_c, mu_p, F, spring=SPRING):
    """Angle the dip must beat (deg): contact cone + sear pivot friction + springs (JUDGEMENT.md item 4, hand)."""
    P = F * ARM / d["nut_arm"]
    return math.degrees(math.atan(mu_c) + math.asin(RP * math.sin(math.atan(mu_p)) / d["R"]) + math.asin(spring / (P * d["R"])))


def mu_limit(d, F, mu_p=None):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if d["push"] > lock(d, m, m if mu_p is None else mu_p, F) else (lo, m)
    return lo


def dip_of(F=331.0, tol=None, h=0.0, nut_piv=(0.0, 0.0)):
    return Path_(cfg_of(F, 0.30, tol, h, nut_piv)[0]).dip()


# ------------------------------------------------------------------ bands, one build's dip from every term
# old = TRIG-TOL-REAL's; the catch face's 0.08 is chk1's D12 band from the insert days. new = the nut's own drawing, rev B
BAND = {"catch": 0.05, "nut_x": 0.048, "nut_z": 0.048, "nose_x": 0.02, "nose_z": 0.02, "sear_x": 0.048, "sear_z": 0.048}
CATCH_OLD = 0.08


def build(x, F=331.0):
    g = lambda k: float(x.get(k, 0.0))
    tol = {**T.ZERO, "nose": [g("nose_x"), g("nose_z")], "piv": {"sear": [g("sear_x"), g("sear_z")], "trigger": [0.0, 0.0]}}
    return dict(F=F, tol=tol, h=g("catch"), nut_piv=(g("nut_x"), g("nut_z")))


def dip_build(x, F=331.0):
    return dip_of(**build(x, F))


def sens(F=331.0):
    return {k: (dip_build({k: b}, F)["push"] - dip_build({k: -b}, F)["push"]) / (2 * b) for k, b in BAND.items()}


def worst(s, catch=None):
    return {k: -math.copysign(catch if catch and k == "catch" else b, s[k]) for k, b in BAND.items()}


def mc_dip(d0, s, catch, n=400000, seed=1222):
    """Dip over random builds, uniform bands on the one-at-a-time slopes; the pivots are hole + hole + play as in chk1."""
    g = np.random.default_rng(seed)
    u = lambda a: g.uniform(-a, a, n)
    x = {k: (u(0.02) + u(0.02) + u(0.008)) if k[:3] in ("nut", "sea") else u(catch if k == "catch" else BAND[k]) for k in BAND}
    p = {k: s[k] * x[k] for k in x}
    d = d0 + sum(p.values())
    v = {k: float(a.var()) for k, a in p.items()}
    t = sum(v.values())
    grp = {"nut catch face": ("catch",), "nut pivot holes and play": ("nut_x", "nut_z"), "sear pivot holes and play": ("sear_x", "sear_z"),
           "nose dowel seat in the sear": ("nose_x", "nose_z")}
    return d, {k: round(sum(v[i] for i in q) / t, 3) for k, q in grp.items()}


def edge_r(c, r):
    """The catch edge rounded to radius r (deburr allowance R0.2; CAD R0.1): opening of the nut outline near the edge only."""
    from shapely.geometry import Point, Polygon
    p = Polygon(c["nut"]["poly"])
    z = Point(7.45, -2.45).buffer(0.6)
    q = p.difference(z).union(p.buffer(-r).buffer(r).intersection(z)).buffer(0)
    c["nut"]["poly"] = [list(v) for v in max(getattr(q, "geoms", [q]), key=lambda a: a.area).exterior.coords[:-1]]
    return c


# ------------------------------------------------------------------ shot (estimate)
def shot(c, F, mu, mu_p, m_eff=0.04, trig=1.0, dt=2e-7, al0=2.8, tmax=8e-3):
    """Two bodies after the break: nut driven by the string (F x 8.83 mm, string mass m_eff kg on that arm), sear with roller and
    trigger riding on it. SEAR-CAD's fable/dyn.py model (penalty contact, kinetic Coulomb friction, pivot friction). Estimate.
    trig scales the trigger inertia that rides on the sear. True = the nut turns past the sear."""
    P = Path_(c)

    def pol(poly):
        g = shapely.Polygon(poly).buffer(0)
        x0, y0, x1, y1 = g.bounds
        X, Y = np.meshgrid(np.linspace(x0, x1, 300), np.linspace(y0, y1, 300))
        return g.area, float(((X ** 2 + Y ** 2) * shapely.contains_xy(g, X, Y)).sum() * (x1 - x0) * (y1 - y0) / 299 ** 2)
    _, Jn = pol(c["nut"]["poly"])
    As, Js = pol(c["parts"]["sear"]["poly"])
    _, Jt = pol(c["parts"]["trigger"]["poly"])
    I_n = 7.7e-12 * 6.625 * Jn + m_eff * (ARM * 1e-3) ** 2
    I_s = 2.81e-12 * (3399.0 / As) * Js + 1.5e-3 * 14.5e-3 ** 2 + trig * 2.81e-12 * 7.0 * Jt
    al, wn, ws, t, still = al0, 0.0, 0.0, 0.0, 0.0
    th = P.state(al)["nut"]
    Tn = F * ARM
    while t < tmax:
        D = rot(al) @ P.dc + P.S
        pt = shapely.Point(rot(-th) @ (D - P.N))
        ins = P.poly.contains(pt)
        g = (-1 if ins else 1) * P.ring.distance(pt) - P.r
        tn, ts = Tn, SPRING
        if g < 0:
            q = P.ring.interpolate(P.ring.project(pt))
            C = rot(th) @ np.array([q.x, q.y]) + P.N
            n = (D - C) / (np.hypot(*(D - C)) or 1.0) * (-1 if ins else 1)
            rn, rs = C - P.N, C - P.S
            v = np.array([-rn[1], rn[0]]) * wn - np.array([-rs[1], rs[0]]) * ws
            tg = np.array([-n[1], n[0]])
            N = max(0.0, -2e5 * g + 30.0 * float(v @ n))
            f = N * n + mu * N * math.tanh(float(v @ tg) / 20.0) * tg
            m = float(np.hypot(*f))
            ts += rs[0] * f[1] - rs[1] * f[0] - mu_p * RP * m * math.tanh(ws / 5.0)
            tn -= rn[0] * f[1] - rn[1] * f[0] + mu_p * 1.51 * m * math.tanh(wn / 5.0)
        wn += tn * 1e-3 / I_n * dt
        ws += ts * 1e-3 / I_s * dt
        th += math.degrees(wn * dt)
        al += math.degrees(ws * dt)
        t += dt
        if al > al0:
            al, ws = al0, min(ws, 0.0)
        if th > 20 or al < -26:
            return True
        still = still + dt if (t > 1e-3 and abs(wn) < 0.5 and abs(ws) < 0.5 and g < 0) else 0.0
        if still > 3e-4:
            return False
    return None


def shot_job(a):
    name, x, F, mu, mu_p, kw = a
    T._cache_cad()
    b = build(x, F)
    c = cfg_of(F, 0.30, b["tol"], b["h"], b["nut_piv"])[0]
    return {"name": name, "F": F, "mu": mu, "mu_pivot": mu_p, **kw, "fires": shot(c, F, mu, mu_p, **kw)}


# ------------------------------------------------------------------ runs
def run(jobs, tag, workers=4):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / f"{tag}.jsonl"
    done = {} if not f.exists() else {r["name"]: r for r in map(json.loads, f.read_text(encoding="utf-8").splitlines()) if "error" not in r}
    T._cache_cad()
    todo = [o for o in jobs if o["name"] not in done]
    for o in todo:
        cfg_of(o["F"], o["mu"], o.get("tol"), rest=o.get("rest", -1.00))      # writes the spec file once
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as ex:
        for r in ex.map(sim_row, todo):
            done[r["name"]] = r
            with f.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(r, default=float) + "\n")
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("opt",)}, flush=True)
    return done


VAR = {"asis": {}, "open": dict(start="open"), "open_k0.5": dict(start="open", k=0.5), "asis_k0.5": dict(k=0.5),
       "open_ks0.25": dict(start="open", ks=0.25), "open_ov0.002": dict(start="open", overlap=0.002),
       "open_ov0.008": dict(start="open", overlap=0.008), "open_rs-0.2": dict(start="open", rs=-0.2)}


def step_jobs():
    J = [dict(name=f"{k}_{F:.0f}_{v}", F=F, mu=0.30, tol=t, **o) for k, t in cases().items() for F in (331.0, 408.0)
         for v, o in VAR.items() if k != "nom" or v in ("asis", "open", "open_k0.5")]
    J += [dict(name=f"{k}_408_open_mu{m}", F=408.0, mu=0.30, mu_k=m, tol=cases()[k], start="open")
          for k, M in (("nom", (0.32, 0.33, 0.34, 0.35)), ("sh13", (0.28, 0.29, 0.31))) for m in M]
    return J + [dict(name=f"{k}_408_open_mu015", F=408.0, mu=0.15, tol=cases()[k], start="open") for k in cases()]


HS = (-0.15, -0.125, -0.10, -0.075, -0.05, -0.025, 0.0, 0.05, 0.10, 0.15)


def sweep_jobs():
    J = [dict(name=f"h{h:+.3f}_{F:.0f}_mu{m}", F=F, mu=m, h=h, start="open") for h in HS for m in MUS for F in (331.0, 408.0)
         if F == 408.0 or m == 0.30 or h in (-0.15, 0.0, 0.15)]
    J += [dict(name=f"far{h:+.2f}_408_mu{m}", F=408.0, mu=m, h=h, start="open") for m in (0.05, 0.30) for h in (-0.20, -0.30, -0.45, 0.2, 0.25, 0.3, 0.4)]
    J += [dict(name="hand_nominal_start6.3", F=331.0, mu=0.30, start_deg=6.3), dict(name="hand_nominal_start6.3_mu0.05", F=331.0, mu=0.05, start_deg=6.3)]
    for m in (0.05, 0.30):                              # the remedy: nose dowel holes follow the measured catch
        J.append(dict(name=f"fix_low0.10_331_mu{m}", F=331.0, mu=m, h=-0.10, start="open", tol={**T.ZERO, "nose": [0.0, -0.10]}))
        J.append(dict(name=f"low0.10_331_mu{m}", F=331.0, mu=m, h=-0.10, start="open"))
    J += [dict(name=f"fine{h:+.2f}_408_mu0.3_{v}", F=408.0, mu=0.30, h=h, start="open", **o) for h in (-0.20, -0.30)
          for v, o in (("ks0.25", dict(ks=0.25)), ("ks0.1", dict(ks=0.1)), ("ov0.001", dict(overlap=0.001)))]
    return J


def shot_jobs():
    s = sens()
    B = {"nominal": {}, "low0.05": {"catch": -0.05}, "low0.10": {"catch": -0.10}, "worst_drawing": worst(s), "worst_old_band": worst(s, CATCH_OLD)}
    J = [(f"{b}_{F:.0f}_{m}_{q}", x, F, m, q, {}) for b, x in B.items() for F in (331.0, 408.0)
         for m, q in ((0.15, 0.15), (0.30, 0.15), (0.30, 0.30), (0.35, 0.30), (0.40, 0.30), (0.45, 0.30), (0.50, 0.30), (0.60, 0.30))]
    V = {"mass20g": dict(m_eff=0.02), "mass80g": dict(m_eff=0.08), "no_trigger": dict(trig=0.0), "half_dt": dict(dt=1e-7)}
    return J + [(f"worst_drawing_331_{m}_0.3_{v}", B["worst_drawing"], 331.0, m, 0.30, k) for v, k in V.items() for m in (0.30, 0.35, 0.40, 0.45, 0.50)]


def pool(fn, jobs, workers=4):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as ex:
        for r in ex.map(fn, jobs):
            print(r, flush=True)
            yield r


def draw_job(a):
    n, F, tol, h, piv = a
    T._cache_cad()
    d = dip_of(F, tol, h, piv)
    return {"name": n, "F": F, "catch_mm": h, "dip_deg": d["push"], "mu_limit": mu_limit(d, F), "margin_mu015": d["push"] - lock(d, .15, .15, F)}


def share():
    s, d0 = sens(), dip_of(331.0)
    D = split_draws()
    J = [(k, F, t, h, p) for k, (t, h, p) in D.items() for F in (331.0, 408.0)]
    for t in [t for t, _, _ in D.values()] + [None]:
        for F in (331.0, 408.0):
            cfg_of(F, 0.30, t)
    lat = lambda x: float(Path_(cfg_of(408.0, 0.30, **{k: v for k, v in build(x).items() if k != "F"})[0]).state(2.8)["nut"])
    ls = {k: (lat({k: b}) - lat({k: -b})) / (2 * b) for k, b in BAND.items()}       # nut angle at the latch, deg per mm
    st = sum(abs(ls[k]) * b for k, b in BAND.items() if k != "catch")
    out = {"nut_latched_deg_per_mm": ls, "nut_latched_nominal_deg": lat({}), "proud_limit_alone_mm": (lat({}) + 4.58) / -ls["catch"],
           "proud_limit_all_else_worst_mm": (lat({}) + 4.58 - st) / -ls["catch"],
           "nominal_dip_deg": d0["push"], "deg_per_mm": s, "draws": list(pool(draw_job, J))}
    cone = math.degrees(math.atan(0.30))
    for lab, c in (("old_band_0.08", CATCH_OLD), ("drawing_0.05", 0.05)):
        d, sh = mc_dip(d0["push"], s, c)
        L = {m: lock(d0, m, m, 331.0) for m in (0.05, 0.15, 0.20)}
        w = dip_build(worst(s, c))
        out[lab] = {"dip_p0.1_p50_deg": [float(v) for v in np.quantile(d, (.001, .5))], "variance_share": sh, "all_worst_dip_deg": w["push"],
                    "all_worst_mu_limit": mu_limit(w, 331.0), "chance_dip_inside_mu0.30_cone": float((d < cone).mean()),
                    "chance_slow_lock_all_friction": {str(m): float((d < v).mean()) for m, v in L.items()}}
    (RAW / "share.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "draws"}, indent=1, default=float))


def fail_height(mu, F, others=None, lo=-0.6):
    """Low catch height (mm, negative) at which a slow push locks with this friction everywhere. The outline edit
    holds to 0.6 mm low (beyond it other nut features meet the dowel), so nothing is claimed past that."""
    x = dict(others or {})
    m = lambda h: (lambda d: d["push"] - lock(d, mu, mu, F))(dip_build({**x, "catch": h}, F))
    if m(0.0) < 0:
        return "locks at the drawn height"
    hs = np.arange(0.0, lo - 1e-9, -0.1)
    a = next((h for h in hs if m(h) < 0), None)
    if a is None:
        return "none down to 0.6 low"
    b = a + 0.1
    for _ in range(12):
        c = 0.5 * (a + b)
        a, b = (c, b) if m(c) < 0 else (a, c)
    return float(b)


def gauge(k):
    """The feeler check: hex key of k mm across flats on the catch face against the nut wall, straight edge on its top, pin in the
    bore. Returns the gap edge-pin (mm) at the drawn height and whether the key clears the nut (N frame, outline as drawn)."""
    from shapely import affinity
    from shapely.geometry import Polygon
    c = cfg_of(331.0, 0.30)[0]
    nut = Polygon(c["nut"]["poly"]).buffer(0)
    e, t = np.array([0.0437, 0.99904]), np.array([0.99904, -0.0437])       # face normal into the metal is -e in N
    R = k / math.sqrt(3.0)
    out = None
    for s_ in np.arange(4.0, 7.5, 0.02):                                    # key pushed out from the wall until it clears
        o = -2.0395 * e + s_ * t + e * (k / 2 + 0.005)
        hx = Polygon([o + R * (math.cos(a) * t + math.sin(a) * e) for a in np.radians(np.arange(0, 360, 60))])
        if hx.intersection(nut).area < 1e-4:
            out = float(s_)
            break
    return {"key_mm": k, "gap_nominal_mm": k - FACE_NOM - 1.5, "key_centre_along_face_mm": out,
            "flat_spans_mm": [out - R / 2, out + R / 2], "face_flat_mm": [4.16, 7.43]}


def table():
    rd = lambda v: round(v, 3) if isinstance(v, float) else {k: rd(x) for k, x in v.items()} if isinstance(v, dict) else [rd(x) for x in v] if isinstance(v, list) else v
    L = lambda n: [json.loads(q) for q in (RAW / n).read_text(encoding="utf-8").splitlines()]
    s = sens()
    oth = {k: v for k, v in worst(s).items() if k != "catch"}
    out = {"labels": "simulated (latch_contact) for the rows; computed exact contact + hand friction cone for dips; shot = estimate; friction, springs, bands assumed",
           "sign": "catch_mm + = proud (nearer the bore), bore centre to catch face = 2.04 - catch_mm",
           "step_and_stiffness_rows": {r["name"]: {k: v for k, v in r.items() if k not in ("name", "opt")} for r in L("steps.jsonl")},
           "height_rows": {r["name"]: {k: v for k, v in r.items() if k not in ("name", "opt")} for r in L("sweep.jsonl")},
           "release_fail_height_mm": {f"{F:.0f}_mu{m}": {"alone": fail_height(m, F), "all_else_worst": fail_height(m, F, oth)}
                                      for F in (331.0, 408.0) for m in (0.05, 0.15, 0.20, 0.30)},
           "dip_deg_by_height_331N": {f"{h:+.3f}": dip_build({"catch": h})["push"] for h in HS},
           "all_worst_margin_mu015_deg": (lambda d: d["push"] - lock(d, .15, .15, 331.0))(dip_build(worst(s))),
           "remedies_dip_deg": {"as drawn": dip_build({})["push"], "catch 0.10 low": dip_build({"catch": -0.10})["push"],
                                "catch 0.10 low, nose dowel 0.10 lower": dip_build({"catch": -0.10, "nose_z": -0.10})["push"],
                                "nose dowel 0.10 lower": dip_build({"nose_z": -0.10})["push"]},
           "gauge": [gauge(k) for k in (3.93, 4.00)],
           "edge_radius_dip_deg": {str(r): Path_(edge_r(cfg_of(331.0, 0.30)[0], r)).dip()["push"] for r in (0.1, 0.2)},
           "share": json.loads((RAW / "share.json").read_text(encoding="utf-8")),
           "shot_estimate": json.loads((RAW / "dyn.json").read_text(encoding="utf-8"))}
    (HERE / "nut_catch.json").write_text(json.dumps(rd(out), indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for k in ("release_fail_height_mm", "all_worst_margin_mu015_deg", "remedies_dip_deg", "gauge", "edge_radius_dip_deg"):
        print(k, rd(json.loads(json.dumps(out[k], default=float))))


def cases():
    D = T.draws()
    return {"nom": None, "sh13": D["sh13"], "c_latch": T.vec(T.corner("latch"))}


if __name__ == "__main__":
    T._cache_cad()
    w = sys.argv[1]
    if w == "sign":
        for h in (-0.1, 0.0, 0.1):
            c, _ = cfg_of(331.0, 0.30, h=h)
            P = Path_(c)
            print("catch", h, {k: round(v, 3) for k, v in P.state(2.8).items()}, "dip", {k: round(v, 3) for k, v in P.dip().items()})
        for z in (-0.1, 0.1):
            P = Path_(cfg_of(331.0, 0.30, tol={**T.ZERO, "nose": [0.0, z]})[0])
            print("nose z", z, {k: round(v, 3) for k, v in P.state(2.8).items()}, "dip", {k: round(v, 3) for k, v in P.dip().items()})
        for k, t in cases().items():
            for F in (331.0, 408.0):
                d = dip_of(F, t)
                print(k, F, {a: round(b, 3) for a, b in d.items()}, "mu limit both", round(mu_limit(d, F), 3))
        print("sh13 parts:", split_draws()["sh13"])
    elif w == "steps":
        run(step_jobs(), "steps")
    elif w == "table":
        table()
    elif w == "share":
        share()
    elif w == "dyn":
        J = shot_jobs()
        for F in (331.0, 408.0):
            for a in J:
                if a[2] == F:
                    cfg_of(F, 0.30, build(a[1], F)["tol"])
        (RAW / "dyn.json").write_text(json.dumps(list(pool(shot_job, J)), indent=1, default=float), encoding="utf-8")
    elif w == "sweep":
        run(sweep_jobs(), "sweep")
    elif w == "exact":
        s = sens()
        print("deg per mm:", {k: round(v, 2) for k, v in s.items()})
        for F in (331.0, 408.0):
            print(F, "slopes", {k: round(v, 2) for k, v in sens(F).items()})
            for h in (*HS, -0.3, -0.45, -0.6, 0.3, 0.4):
                d = dip_build({"catch": h}, F)
                print(F, h, round(d["push"], 2), "latched nut", round(Path_(cfg_of(F, .3, h=h)[0]).state(2.8)["nut"], 2), "margins", {f"{a}/{b}": round(d["push"] - lock(d, a, b, F), 2) for a, b in ((.05, .05), (.15, .15), (.30, .05), (.30, .15), (.30, .30))},
                      "sim cone .30", round(d["push"] - 16.699, 2), "mu limit", round(mu_limit(d, F), 3))
            for ca in (0.05, 0.08):
                d = dip_build(worst(s, ca), F)
                print(F, "all worst", ca, round(d["push"], 2), "mu limit both", round(mu_limit(d, F), 3))
        for r in (0.1, 0.15, 0.2):
            print("edge R", r, round(Path_(edge_r(cfg_of(331.0, 0.30)[0], r)).dip()["push"], 2))
