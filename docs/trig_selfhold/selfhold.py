"""TRIG-SELFHOLD: the least self-hold (ledger #3, part 2) of the trigger, from like-for-like runs of one solver.

One solver (px2_twin latch_contact, _LatchSim.auto_test at the p2_sized build's steps, nothing edited), several latch
geometries fed to it as spec files:

  twin   the build's spec as committed (data/twin/builds/p2_pick_latch_spec.json): CAD release block and roller, the
         sear turned by the part map's fitted angle (0.29 deg; that fit is flagged by the part map itself: 0.73 mm off)
  cad    the same, with the sear (roller included) turned so that its nose dowel is where the CAD has it (fitted here on
         the CAD export: the nose dowel 3x10 Dowel#5 and the roller, both about the sear pivot)
  searcad  SEAR-CAD's own spec (docs/sear_cad/latch_cad.py, l2cad_v-0.52_c2.8_s-14.0): generated block and sear

Every input can be set per case: rest (bench deg), S1 (trigger spring), P02 (sear spring), mu, mu_st, the sear's elastic
deflection, the sear close stop, the block chain (shape variants). R6 = the string's hold on the trigger ("neutral"
angle: the angle at the contact between the normal force and the line to the trigger pivot, negative = pushes back)
at 50 % of the break, interpolated on the held curve, as TRIG-REAL-LOAD reads it.

    python docs/trig_selfhold/selfhold.py run <set> [workers]  -> audit_out/trig_selfhold/rows.jsonl
    python docs/trig_selfhold/selfhold.py show [set]
    python docs/trig_selfhold/selfhold.py table                -> docs/trig_selfhold/selfhold.json
Labels: geometry measured on the CAD export; forces and angles simulated (2D); springs, friction assumed.
"""
import copy
import hashlib
import json
import math
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trig_real_load"))
RAW = ROOT / "audit_out" / "trig_selfhold"
BENCH0 = -0.80                      # bench rest at the CAD pose (first contact with the stop bolt -0.805, SEAR-BUSH)
SPR = {0.05: (0.001, 134.4, 43.1), 0.15: (0.005, 139.05, 41.8), 0.30: (0.005, 143.7, 40.5)}   # TRIG-REAL-LOAD's
ARM_FAR, R38 = 34.2375, 38.0


def rot(p, deg):
    a = math.radians(deg)
    return [math.cos(a) * p[0] - math.sin(a) * p[1], math.sin(a) * p[0] + math.cos(a) * p[1]]


def ang(p):
    return math.degrees(math.atan2(p[1], p[0]))


def cad_sear_ref():
    """Sear pose of the CAD export against the sim's sear frame, from the nose dowel (its axis is fixed in the frame of
    the nut-side rings, generator contact_features) -> dict with the twist (deg, + = CCW in frame B x,z) to add."""
    f = RAW / "sear_ref.json"
    if f.exists():
        return json.loads(f.read_text())
    import numpy as np
    from px2_twin.sims.latch_contact import cad_contact as CC
    import px2_twin.sims.latch_contact.trigger_v3 as G
    sc = CC._scene(CC.MESH_SET)
    spec = json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    S = spec["pivots_B"]["sear"]
    V = np.unique(np.round(CC._mesh(sc, "3x10 Dowel#5").vertices[:, [0, 2]], 6), axis=0)
    c0 = (V.min(0) + V.max(0)) / 2
    P = V[np.abs(np.hypot(*(V - c0).T) - 1.5) < 0.02]
    c, res = CC._fit_centre(P, 1.5)
    nose = [float(c[0] - S[0]), float(c[1] - S[1])]
    gen = G.contact_features(spec["parameters"])["nut_sear"]["dowel"]["c_rel_sear_B"]
    rol = spec["cad_contact"]["readback"]["roller"]["c_B"]
    rol = [rol[0] - S[0], rol[1] - S[1]]
    now = spec["cad_contact"]["sear_trigger"]["dowel"]["c_rel_sear_B"]
    to_sim = ang(gen) - ang(nose)                      # CAD pose -> sim angle 0
    out = {"nose_cad_rel_B": nose, "nose_fit_residual_mm": res, "nose_radius_mm": math.hypot(*nose),
           "nose_sim_rel_B": list(map(float, gen)), "roller_cad_rel_B": rol, "roller_radius_mm": math.hypot(*rol),
           "included_angle_cad_deg": (ang(nose) - ang(rol)) % 360, "included_angle_twin_deg": (ang(gen) - ang(now)) % 360,
           "cad_to_sim0_deg": to_sim, "twin_used_deg": ang(now) - ang(rol), "add_deg": to_sim - (ang(now) - ang(rol))}
    RAW.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, indent=1))
    return out


def sc_spec(F):
    sys.path.insert(0, str(ROOT / "docs" / "sear_cad"))
    import latch_cad as LC
    B = LC.patch("nom")
    p = B.spec_path(LC.DESIGN, F)
    s = json.loads(Path(p).read_text())
    import px2_twin.sims.latch_contact.trigger_v3 as G
    s["cad_contact"] = {"sear_trigger": json.loads(json.dumps(G.contact_features(s["parameters"])["sear_trigger"], default=float))}
    return s


def make_spec(o):
    """Spec file of case options o; returns its path."""
    key = hashlib.sha1(json.dumps({k: o.get(k) for k in ("geo", "rest", "sear", "nose", "block", "F_geo", "axle", "blk", "piv", "v")},
                                  sort_keys=True).encode()).hexdigest()[:12]
    out = RAW / "spec" / f"{key}.json"
    if out.exists():
        return str(out)
    base = json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    if o["geo"] == "searcad":
        spec = sc_spec(o["F_geo"])
        zero = 0.0                                     # its outline at 0 is bench rest 0
    else:
        spec, zero = base, BENCH0
    if o["geo"] == "cad" or o.get("sear") == "cad":
        a = cad_sear_ref()["add_deg"]
        spec["profiles_rel_B"]["sear"] = [rot(p, a) for p in base["profiles_rel_B"]["sear"]]
        spec["cad_contact"]["sear_trigger"]["dowel"]["c_rel_sear_B"] = rot(
            base["cad_contact"]["sear_trigger"]["dowel"]["c_rel_sear_B"], a)
    if o.get("sear") == "searcad":                     # SEAR-CAD's sear (generated, deflected) under the CAD block
        s2 = sc_spec(o["F_geo"])
        for k in ("sear", "sear_vs_nut"):
            spec["profiles_rel_B"][k] = s2["profiles_rel_B"][k]
        spec["cad_contact"]["sear_trigger"]["dowel"] = s2["cad_contact"]["sear_trigger"]["dowel"]
        spec["parameters"] = s2["parameters"]
    if o.get("nose"):                                  # shift of the nose dowel ring (elastic deflection, mm B)
        r = spec["profiles_rel_B"]["sear_vs_nut"]
        import numpy as np
        i = min(range(len(r)), key=lambda k: abs(np.ptp(np.asarray(r[k])[:, 0]) - 3.0) + abs(np.ptp(np.asarray(r[k])[:, 1]) - 3.0))
        r[i] = [[p[0] + o["nose"][0], p[1] + o["nose"][1]] for p in r[i]]
    if o.get("axle"):
        import numpy as np
        d = spec["cad_contact"]["sear_trigger"]["dowel"]
        c0 = np.asarray(d["c_rel_sear_B"], float)
        d["c_rel_sear_B"] = [c0[0] + o["axle"][0], c0[1] + o["axle"][1]]
        P = np.asarray(spec["profiles_rel_B"]["sear"], float)
        on = np.abs(np.hypot(*(P - c0).T) - d["r"]) < 0.01
        P[on] += np.asarray(o["axle"])
        spec["profiles_rel_B"]["sear"] = P.tolist()
    if o.get("block") == "copy":                       # the block as SolidWorks exports it (cad_shape.py)
        import cad_shape
        cad_shape.apply(spec)
    if o.get("blk"):                                   # block off its place in the trigger (mm B): outline and chain
        b = o["blk"]
        spec["profiles_rel_B"]["trigger"] = [[p[0] + b[0], p[1] + b[1]] for p in spec["profiles_rel_B"]["trigger"]]
        for prim in spec["cad_contact"]["sear_trigger"]["blade"]["chain_rel_trigger_B"]:
            for k in ("p0", "p1", "c"):
                if k in prim:
                    prim[k] = [prim[k][0] + b[0], prim[k][1] + b[1]]
    for k, v in (o.get("piv") or {}).items():          # pivot off its place (mm B)
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + v[0], spec["pivots_B"][k][1] + v[1]]
    if o.get("block") and o["block"] != "copy":
        import shapes
        shapes.apply(spec, o["block"])
    dr = float(o["rest"]) - zero
    if abs(dr) > 1e-9:                                 # rest: trigger outline and contact chain turned by -dr
        spec["profiles_rel_B"]["trigger"] = [rot(q, -dr) for q in spec["profiles_rel_B"]["trigger"]]
        for prim in spec["cad_contact"]["sear_trigger"]["blade"]["chain_rel_trigger_B"]:
            for k in ("p0", "p1", "c"):
                if k in prim:
                    prim[k] = rot(prim[k], -dr)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".{id(o)}.tmp")
    tmp.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(out)
    return str(out)


def job(o):
    t0 = time.time()
    try:
        import real_load as R
        import px2_twin.sims.latch_contact.sim as SIM
        base = pickle.loads(R._base_pickle().read_bytes())
        d = base["design"].model_copy(deep=True)
        mu = o["mu"]
        mst, s1, p2 = SPR[mu]
        d.latch.mu, d.latch.mu_st = mu, o.get("mu_st", mst)
        d.latch.trigger_spring_torque_Nmm, d.latch.sear_spring_torque_Nmm = o.get("S1", s1), o.get("P02", p2)
        d.latch.profile_spec_file = make_spec(o)
        orig = SIM._build_latch_cfg

        def cfg(design, cad):
            c = orig(design, cad)
            if o.get("sear_max") is not None:
                c["parts"]["sear"]["max"] = float(o["sear_max"])
            if o.get("nut_max") is not None:
                c["nut"]["thMax"] = float(o["nut_max"])
            return c
        SIM._build_latch_cfg = cfg
        tr, ts = float(d.solver.latch_travel_step_mm), float(d.solver.latch_trigger_step_deg)
        k = float(o.get("step", 1.0))
        sim = SIM._LatchSim(cfg(d, base["cad"]))
        res, frames, curve = sim.auto_test(travel_step=tr * k, f_string=o["F"], lt_spec=d.latch, trigger_step_deg=ts * k)
        if o["geo"] != "searcad" and (not res["st_exact_poses"] or res["st_fallback_poses"]):
            raise RuntimeError(f"exact contact dropped: {res['st_exact_poses']} exact, {res['st_fallback_poses']} polygon poses")
        brk = res["sear_break_deg"]
        pts = sorted({round(s.trigger_deg, 6): (s.neutral_deg, s.F_trigger_N, s.N_st_N, s.sear_deg, s.nut_deg) for s in curve
                      if s.sear_held and s.neutral_deg is not None}.items())

        def at(x, j):
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if x0 <= x <= x1 and x1 > x0:
                    return y0[j] + (y1[j] - y0[j]) * (x - x0) / (x1 - x0)
        r = {"captured": bool(res["captured"]), "released": res["released"], "break_deg": brk}
        if brk and len(pts) > 1:
            held = [y[0] for x, y in pts if x <= 0.5 * brk + 1e-9]
            zero = None
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if y0[0] < 0 <= y1[0]:
                    zero = x0 + (x1 - x0) * (-y0[0]) / (y1[0] - y0[0])
                    break
            stat = [v for kk, v in res["peak_models"].items() if kk in ("statics", "statics_cad_seat", "statics_flat")]
            tau = min(stat) * R38
            r.update({"hold_latch_deg": float(res["latched_fi"]["neutral_deg"]), "R6_deg": at(0.5 * brk, 0),
                      "R6_window_max_deg": max(held + [at(0.5 * brk, 0)]),
                      "zero_at_deg": zero, "zero_at_frac": zero / brk if zero else None,
                      "pull_r38_N": tau / R38, "pull_far_N": tau / ARM_FAR, "pull_governing_N": float(res["peak_trigger_pull"]),
                      "N_st_latch_N": float(res["latched_fi"]["N_st"]), "N_ns_latch_N": float(res["latched_fi"]["N_ns"]),
                      "sear_deg_latch": pts[0][1][3], "nut_deg_latch": pts[0][1][4], "th_latched": res["thLatched"],
                      "st_exact": int(res["st_exact_poses"]), "st_fallback": int(res["st_fallback_poses"]),
                      "maxInterf_mm": res["maxInterf"], "minPush_deg": res["minPush"],
                      "curve": [[x, *[round(float(v), 4) for v in y]] for x, y in pts[:: max(1, len(pts) // 24)]]})
    except Exception as e:  # noqa: BLE001  reported as a row
        import traceback
        r = {"error": repr(e), "tb": traceback.format_exc()[-1500:]}
    return {"name": o["name"], "opt": {k: v for k, v in o.items() if k != "name"}, **r, "s": round(time.time() - t0, 1)}


CADMAX = {"sear_max": 5.31, "nut_max": 51.6}            # SEAR-CAD's stops: latch 2.8 + the 0.25 pad's 2.51; nut stop
DEFL_N = (-0.03988, 0.0371)                              # sear deflection at 331 N, SEAR-CAD spec (nose dowel, mm B)


SCREEN = ("t0.7_r5", "t1.0_r6", "t1.0_r4.5", "t1.5_r4")
RESTS = (-0.70, -0.80, -0.90)


def cadcase(name, F, mu, rest, tol=None, **kw):
    """The CAD model at force F: sear angle from the CAD nose dowel, sear deflection scaled with F, CAD stops."""
    n = [DEFL_N[0] * F / 331.0, DEFL_N[1] * F / 331.0]
    a = [-0.0133 * F / 331.0, -0.0022 * F / 331.0]
    o = dict(name=name, geo="cad", F=F, mu=mu, rest=rest, **CADMAX, **kw)
    if tol:
        n, a = [n[0] + tol["nose"][0], n[1] + tol["nose"][1]], [a[0] + tol["axle"][0], a[1] + tol["axle"][1]]
        o["blk"], o["piv"] = tol["blk"], tol["piv"]
    return dict(o, nose=n, axle=a)


def ver(shape):
    """Spec cache tag: for the SolidWorks copy, its STEP and the outline code."""
    if shape != "copy":
        return 2
    import cad_shape
    return hashlib.sha1(cad_shape.STEP.read_bytes() + Path(cad_shape.__file__).read_bytes()).hexdigest()[:10]


def tols(n=16, seed=1221):
    """Part tolerances, D12 (chk1.BANDS): pivot holes +-0.04 and 0.008 play (sear, trigger; the nut's pivot and catch
    face +-0.08 are put on the nose dowel, same relative place), dowel and axle seats +-0.02, block +-0.05 along and
    across its pocket (TRIG-INSERT section 4) and +-0.02 outline offset. Uniform, seeded. The rest is set on the bench."""
    import numpy as np
    g = np.random.default_rng(seed)
    u = lambda a, k=2: [float(v) for v in g.uniform(-a, a, k)]
    out = []
    for _ in range(n):
        ns = u(0.08, 1)[0]
        nz, pn = u(0.02), u(0.048)
        out.append({"nose": [nz[0] - pn[0], nz[1] - pn[1] + ns], "axle": u(0.02), "blk": u(0.07),
                    "piv": {"sear": u(0.048), "trigger": u(0.048)}})
    return out


def sets(which):
    T = {"F": 331.0, "mu": 0.30, "rest": -0.80}
    if which == "gap":                                   # twin -> SEAR-CAD, one input after the other, 331 N mu 0.30
        return [dict(T, name="gap0_twin", geo="twin"),
                dict(T, name="gap1_twin_stops", geo="twin", **CADMAX),
                dict(T, name="gap2_cad_sear_angle", geo="cad", **CADMAX),
                dict(T, name="gap3_cad_sear_deflected", geo="cad", nose=DEFL_N, axle=(-0.0133, -0.0022), **CADMAX),
                dict(T, name="gap4_sc_sear", geo="twin", sear="searcad", F_geo=331.0, **CADMAX),
                dict(T, name="gap5_sc_all_geo", geo="searcad", F_geo=331.0, **CADMAX),
                dict(T, name="gap6_sc_springs", geo="searcad", F_geo=331.0, P02=22.5, **CADMAX),
                dict(T, name="gap7_sc_rest", geo="searcad", F_geo=331.0, P02=22.5, **CADMAX, ) | {"rest": -0.95}]
    if which.startswith("grid:") or which.startswith("pull:") or which.startswith("tol:"):
        kind, shape = which.split(":")
        b = {} if shape == "today" else {"block": shape, "v": ver(shape)}
        if kind == "grid":                               # least hold: the spring ends and roller friction that open most
            return [cadcase(f"grid_{shape}_{F:.0f}_mu{int(mu * 100):03d}_rest{r:+.2f}", F, mu, r, S1=143.7, P02=43.1,
                            mu_st=0.005, **b) for F in (331.0, 408.0) for mu in (0.05, 0.15, 0.30) for r in RESTS]
        if kind == "pull":                               # lightest pull and shortest break: soft S1, oiled
            return [cadcase(f"pull_{shape}_{F:.0f}_mu005_rest{r:+.2f}", F, 0.05, r, **b) for F in (331.0, 408.0) for r in RESTS]
        return [cadcase(f"tol_{shape}_{i:02d}", 331.0, 0.30, -0.80, S1=143.7, P02=43.1, tol=t, **b) for i, t in enumerate(tols())]
    if which == "screen":                                # step 5: shapes at the cells that govern
        out = [cadcase(f"scrS1_{v:.0f}_{c}", 331.0, mu, -0.80, S1=v, P02=43.1, mu_st=st) for v in (115.0,)
               for c, mu, st in (("mu030", 0.30, 0.005), ("mu005", 0.05, 0.001))]
        for sh in SCREEN:
            out += [cadcase(f"scr_{sh}_331_mu030", 331.0, 0.30, -0.80, S1=143.7, P02=43.1, mu_st=0.005, block=sh, v=2),
                    cadcase(f"scr_{sh}_331_mu005", 331.0, 0.05, -0.80, block=sh, v=2)]
        return out
    if which.startswith("cap:"):                         # strength case 600 N: heaviest pull, block load
        sh = which.split(":")[1]
        b = {} if sh == "today" else {"block": sh, "v": ver(sh)}
        return [cadcase(f"cap_{sh}_600_mu030", 600.0, 0.30, -0.80, S1=143.7, P02=40.5, mu_st=0.005, **b)]
    if which == "half":
        return [dict(o, name=o["name"] + "_half", step=0.5) for o in sets("gap") if o["name"][:4] in ("gap2", "gap5")]
    raise SystemExit(which)


def run(which, workers="4"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    import real_load as R
    RAW.mkdir(parents=True, exist_ok=True)
    R._base_pickle()
    cad_sear_ref()
    rows = load()
    todo = [o for w in which.split("+") for o in sets(w) if o["name"] not in rows or "error" in rows[o["name"]]]
    print(len(todo), "to run", flush=True)
    sys.path.insert(0, str(HERE))
    for o in todo:
        make_spec(o)                                    # once, before the workers start (Windows: no two writers)
    sys.path.insert(0, str(HERE))
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn")) as ex:
        for r in ex.map(job, todo):
            with (RAW / "rows.jsonl").open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=float) + "\n")
            line(r)


def load():
    p = RAW / "rows.jsonl"
    return {} if not p.exists() else {r["name"]: r for r in map(json.loads, p.read_text(encoding="utf-8").splitlines())}


def line(r):
    if "error" in r:
        print(r["name"], r["error"], r["tb"][-300:], flush=True)
        return
    f = lambda k, n=2: "-" if r.get(k) is None else f"{r[k]:.{n}f}"
    print(f"{r['name']:34s} R6 {f('R6_deg',3)} hold {f('hold_latch_deg')} brk {f('break_deg',3)} zero@ {f('zero_at_deg')} "
          f"({f('zero_at_frac')}) pull38 {f('pull_r38_N')} far {f('pull_far_N')} Nst {f('N_st_latch_N',1)} "
          f"sear {f('sear_deg_latch')} nut {f('nut_deg_latch')} cap {r['captured']} rel {r['released']} int {f('maxInterf_mm',4)} {r['s']}s", flush=True)


PICK = "copy"                                           # the pick as SolidWorks exports it (cad_shape.py)
PICK_SHAPE = "t1.5_r4"                                  # its name in shapes.py (step 5, computed outline)


def table():
    """docs/trig_selfhold/selfhold.json: the gap split, the target, today's part and the pick, the CAD edit table."""
    import numpy as np
    import shapes
    R = {k: v for k, v in load().items() if "error" not in v}
    keep = ("R6_deg", "hold_latch_deg", "break_deg", "pull_r38_N", "pull_far_N", "pull_governing_N", "N_st_latch_N",
            "sear_deg_latch", "nut_deg_latch", "captured", "released", "maxInterf_mm")
    rd = lambda r: {k: (round(r[k], 3) if isinstance(r.get(k), float) else r.get(k)) for k in keep}
    steps = ["gap0_twin", "gap1_twin_stops", "gap2_cad_sear_angle", "gap3_cad_sear_deflected", "gap4_sc_sear", "gap5_sc_all_geo",
             "gap6_sc_springs", "gap7_sc_rest"]
    gap = [{"case": n, **rd(R[n]), "R6_change_deg": round(R[n]["R6_deg"] - R[steps[max(0, i - 1)]]["R6_deg"], 3)}
           for i, n in enumerate(steps)]
    tol = {}
    for sh in ("today", PICK):
        v = np.array([R[f"tol_{sh}_{i:02d}"]["R6_deg"] for i in range(16)])
        nom = R[f"grid_{sh}_331_mu030_rest-0.80"]["R6_deg"]
        tol[sh] = {"nominal_deg": round(nom, 3), "worst_of_16_deg": round(float(v.max()), 3), "mean_deg": round(float(v.mean()), 3),
                   "sd_deg": round(float(v.std(ddof=1)), 3), "worst_shift_deg": round(float(v.max() - nom), 3),
                   "worst_with_rest_0.1_light_deg": round(float(v.max()) + R[f"grid_{sh}_331_mu030_rest-0.70"]["R6_deg"] - nom, 3),
                   "break_range_deg": [round(min(R[f"tol_{sh}_{i:02d}"]["break_deg"] for i in range(16)), 2),
                                       round(max(R[f"tol_{sh}_{i:02d}"]["break_deg"] for i in range(16)), 2)],
                   "pull_r38_min_N": round(min(R[f"tol_{sh}_{i:02d}"]["pull_r38_N"] for i in range(16)), 2),
                   "captured_released": all(R[f"tol_{sh}_{i:02d}"]["captured"] and R[f"tol_{sh}_{i:02d}"]["released"] for i in range(16))}
    roll = math.degrees(math.atan(0.005))
    terms = {"roller_friction_deg": round(roll, 3), "bench_reading_deg": 0.10, "part_tolerances_deg": tol["today"]["worst_shift_deg"],
             "block_seating_lean_deg": 0.10, "model_scatter_deg": 0.05}
    T = roll + math.sqrt(sum(v ** 2 for k, v in terms.items() if k != "roller_friction_deg"))
    ref = cad_sear_ref()
    spec = json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    st = spec["cad_contact"]["sear_trigger"]
    ch, S, P = st["blade"]["chain_rel_trigger_B"], spec["pivots_B"]["sear"], spec["pivots_B"]["trigger"]
    ro = rot(st["dowel"]["c_rel_sear_B"], ref["add_deg"])
    g = shapes.design(ch, ro, S, P, PICK_SHAPE)
    B = lambda q: [round(float(q[0]) + P[0], 4), round(float(q[1]) + P[1], 4)]
    # Hertz line contact on the block (TRIG-NOBLOCK's E*, 7075 at 460 MPa: shakedown 4k = 2.31 Sy), roller 6.0 - 2 x 0.3
    def hertz(sh, r):
        N = R[f"cap_{sh}_600_mu030"]["N_st_latch_N"]
        p0 = math.sqrt(N * 59660.0 / (math.pi * 5.4 * (r * 3.5 / (r + 3.5))))
        return {"N_st_600_N": round(N, 1), "p0_MPa": round(p0), "u_vs_1063_MPa": round(p0 / (2.31 * 460), 2)}
    out = {"labels": "simulated (2D latch_contact); geometry measured on the CAD export px2_2026-12-21; springs, friction, "
                     "tolerance bands assumed; Hertz row hand",
           "sear_ref": ref, "gap_331N_mu030": gap, "gap_reading_deg": {"SEAR-CAD_quoted": -0.77, "interpolated_at_50pct": gap[-1]["R6_deg"]},
           "target": {"terms_deg": terms, "rule": "friction + root sum of squares of the rest", "least_hold_target_deg": -round(T, 2),
                      "judged_at": "331 N, mu 0.30, rest -0.80, springs at the end that opens most, nominal parts"},
           "grid": {sh: {n[len(f"grid_{sh}_"):]: rd(r) for n, r in R.items() if n.startswith(f"grid_{sh}_")} for sh in ("today", PICK)},
           "pull_floor": {sh: {n[len(f"pull_{sh}_"):]: rd(r) for n, r in R.items() if n.startswith(f"pull_{sh}_")} for sh in ("today", PICK)},
           "strength_600N": {sh: {**rd(R[f"cap_{sh}_600_mu030"]), **hertz(sh, r)} for sh, r in (("today", 6.0), (PICK, shapes.parse(PICK_SHAPE)[1]))},
           "tolerances_331N_mu030": tol,
           "shapes_screened": {n[4:]: rd(r) for n, r in R.items() if n.startswith("scr")},
           "convergence_half_step": {n: rd(R[n]) for n in R if n.endswith("_half")},
           "computed_outline_before_the_copy": {n: rd(r) for n, r in R.items() if f"_{PICK_SHAPE}_" in n and not n.startswith("scr")},
           "pick": {"name": PICK, "shape": PICK_SHAPE, "outline": "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_copy.step, equal to _saved.step", "part": "TriggerReleaseBlock, roller face only",
                    "face_radius_mm": [ch[0]["r"], g["r"]], "face_centre_B": [B(ch[0]["c"]), B(g["c"])],
                    "face_release_junction_B": [B(ch[0]["p1"]), B(g["p1"])],
                    "release_arc_centre_B_unchanged": B(ch[1]["c"]), "release_arc_r_mm_unchanged": ch[1]["r"],
                    "face_centre_to_release_centre_mm": [round(ch[0]["r"] - 1.5, 3), round(g["r"] - 1.5, 3)]},
           "build_spec_vs_cad_not_applied": {
               "cad_contact.sear_ref_deg": [spec["cad_contact"]["sear_ref_deg"], round(-ref["cad_to_sim0_deg"], 4)],
               "cad_contact.sear_trigger.dowel.c_rel_sear_B": [[round(v, 4) for v in st["dowel"]["c_rel_sear_B"]], [round(v, 4) for v in ro]],
               "profiles_rel_B.sear": ["as committed", f"turned {ref['add_deg']:.4f} deg CCW (B x,z) about the sear pivot"],
               "partmap parts.sear.cad_pose.angle_deg": [0.2902, round(-ref["cad_to_sim0_deg"], 4)],
               "sear close stop (sim parts.sear.max, deg)": [2.0, CADMAX["sear_max"]], "nut open stop (deg)": [46.0, CADMAX["nut_max"]]}}
    (HERE / "selfhold.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("target", "tolerances_331N_mu030", "strength_600N", "pick", "build_spec_vs_cad_not_applied", "pull_floor")}, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    elif sys.argv[1] == "run":
        run(*sys.argv[2:])
    elif sys.argv[1] == "show":
        for r in load().values():
            if len(sys.argv) < 3 or sys.argv[2] in r["name"]:
                line(r)
