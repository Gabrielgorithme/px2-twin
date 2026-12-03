"""TRIG-FIX: trigger redesign after the final checks (TRIG-CHK1, TRIG-CHK2) on TRIG-03's layout (route (b) v3b16,
nut bore B(-185.9867, 16.0)).

What changes against docs/trigger_v3/trigger_v3_trig03_final_spec.json (every other parameter is TRIG-03's):
  sear-trigger  tail = Ø6 hardened roller on 9 loose Ø1 needles on a Ø2 axle (tail_dowel_d_mm 6, lug R2 about the
                axle: dowel_seat_wall_mm -1); trigger blade = hardened release block 2.6 thick, 0.15 proud, with a
                rolled release arc R2.0 tangent to the face at the end of the 0.88 flat (st_release_r_mm 2.0)
  nut           (1) horn-tip trim (dry release at mu 0.30 on the string), (2) TRIG-CHK2 closing fix (b): bottom
                periphery relieved against the real midarm (CAD R4.0 eye and TRIG-22 R4.75 eye, 0.3 clearance),
                (3) heel hook: land relief stops at s 2.9 (ns_land_relief_clear_mm -1.0), the 7075 fills over a
                0.40 x 1.0 ground step on the insert heel
Friction: mu (nut-sear, string on nut, closer) 0.05 / 0.15 / 0.30; sear-trigger mu_st = the roller's equivalent
coefficient, 0.001 .. 0.005 (needle bearing 0.0025..0.008 at the 2 mm axle (assumed), times d_axle / D_roller = 1/3,
rounded out). Every run is a true run of the 2D twin at the stated string force, never scaled.

    python docs/trigger_fix/trigfix.py spec                 -> docs/trigger_fix/trigfix_spec.json
    python docs/trigger_fix/trigfix.py nominal              12 runs (517 / 600 N x mu 0.05/0.15/0.30 x mu_st 0.001/0.005)
    python docs/trigger_fix/trigfix.py closing              R12 with the real midarm eye (R4.0 and R4.75), 517/600, 3 mu
    python docs/trigger_fix/trigfix.py corners <F>          one-at-a-time D12 band ends, mu 0.05 / mu_st 0.001 and
                                                            mu 0.30 / mu_st 0.005 (the two R8 extremes)
    python docs/trigger_fix/trigfix.py mc <band> <n> <seed> <F>   Monte Carlo (same bands as TRIG-CHK1)
    python docs/trigger_fix/trigfix.py tables               -> docs/trigger_fix/trigfix_tables.json
Raw rows: audit_out/trigfix/*.jsonl (ignored by git).
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1"):
    sys.path.insert(0, str(q))

import chk1  # noqa: E402  (TRIG-CHK1 machinery: run_case, rules, R9a model)
import trigchk2_closing as K  # noqa: E402  (real midarm eye wrapped around latch_contact; VARIANT selects it)

BASE_SPEC = ROOT / "docs" / "trigger_v3" / "trigger_v3_trig03_final_spec.json"
SPEC = HERE / "trigfix_spec.json"
OUT = ROOT / "audit_out" / "trigfix"
TABLES = HERE / "trigfix_tables.json"

LOADS = (517.0, 600.0)
MUS = (0.05, 0.15, 0.30)
MU_ST = (0.001, 0.005)

CHANGES = {
    "tail_dowel_d_mm": 6.0,          # roller tire OD 6.0 (hardened ground sleeve, bore 4.0 on 9 x Ø1 needles, Ø2 axle)
    "dowel_seat_wall_mm": -1.0,      # sear lug R2.0 about the axle (roller stands 1.0 proud of it all round)
    "st_face_r_mm": 6.0,             # convex ground face: the hold unwinds along the land, the sear breaks on it
    "st_release_r_mm": 1.5,          # rolled release arc tangent to the face at the end of the 0.88 land
    "st_blade_t_mm": 2.0,
    "st_blade_pocket_depth_mm": 1.85,
    "st_roller_clear": True,
    "ns_land_relief_clear_mm": -1.0,  # land relief ends at s 2.90: 7075 hook over the insert heel step (s 2.9..3.9)
}
# horn-tip trim, nut frame (relative to the pivot, B axes, nut at rest): material above the line through P0 along
# DIR is removed; the two new corners get R_TRIM.
HORN_P0, HORN_DIR, HORN_R = (3.80, 11.05), (1.0, 0.8), 0.5
# R9a: contact lengths (assumed): nut insert 6.55 wide - 2 x 0.1 breaks -> 6.4 kept (TRIG-CHK1 value, conservative);
# roller tire 5.0 wide - 2 x 0.3 corner radii = 4.4
L_NS, L_ST = 6.4, 4.4
# tilt (line-contact misalignment about the contact tangent), handoff section 4: pins bonded into the parts in place
# (latched), running H6/h5 in line-reamed plate stacks: worst case 1.19 (ns) / 1.11 (st) mrad, + 0.1 bond-in-place
# residual -> judged at 1.3 mrad; RSS 0.84 / 0.79; 2.0 mrad reported as sensitivity
TILTS = (0.0, 0.0013, 0.002)
# finger groove: centre of pressure within +-4.5 mm of arc of the groove centre on the CAD R 26 front edge
GROOVE_S, GROOVE_HALF = -0.35, 4.5


# ---------------------------------------------------------------- geometry
def _round_near(poly, pts, r):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    rounded = poly.buffer(-r, quad_segs=16).buffer(r, quad_segs=16)
    zone = unary_union([Point(*p).buffer(3 * r, quad_segs=16) for p in pts])
    return poly.difference(zone).union(rounded.intersection(zone)).buffer(0)


def nut_post(spec: dict) -> dict:
    """Horn-tip trim and closing relief on a generated spec (nut outline only)."""
    from shapely.geometry import LineString, Polygon
    spec = copy.deepcopy(spec)
    piv = spec["pivots_B"]["nut"]
    rel = Polygon(spec["profiles_rel_B"]["nut"]).buffer(0)
    p0, d = np.array(HORN_P0), np.array(HORN_DIR) / np.linalg.norm(HORN_DIR)
    nrm = np.array([-d[1], d[0]])
    box = Polygon([p0 - 50 * d, p0 + 50 * d, p0 + 50 * d + 50 * nrm, p0 - 50 * d + 50 * nrm])
    cut = rel.difference(box)
    cut = K._largest(cut)
    ends = [q for q in LineString([p0 - 20 * d, p0 + 20 * d]).intersection(rel.boundary).geoms]
    ends = [(q.x, q.y) for q in ends if q.y > 9.0]
    cut = K._largest(_round_near(cut, ends, HORN_R))
    spec["profiles_rel_B"]["nut"] = [[round(x, 5), round(z, 5)] for x, z in cut.simplify(0.002).exterior.coords[:-1]]
    # TRIG-CHK2 fix (b): minus what the real midarm sweeps over the closing poses (CAD R4.0 eye and the TRIG-22 R4.75
    # eye), + 0.3 clearance
    from shapely.ops import unary_union
    nutB = Polygon([(piv[0] + x, piv[1] + z) for x, z in spec["profiles_rel_B"]["nut"]]).buffer(0)
    sweep = unary_union([K.midarm_swept_in_nut_frame("eye40"), K.midarm_swept_in_nut_frame("eye475")])
    new = K._largest(nutB.difference(sweep.buffer(K.CLEAR, quad_segs=16))).simplify(0.002)
    spec["profiles_rel_B"]["nut"] = [[round(x - piv[0], 5), round(z - piv[1], 5)] for x, z in new.exterior.coords[:-1]]
    spec["trigfix_nut_post"] = {"horn_trim": {"p0_rel": HORN_P0, "dir": HORN_DIR, "r_corners": HORN_R},
                                "closing_relief_area_mm2": round(nutB.area - new.area, 4)}
    return spec


def build(params: dict) -> dict:
    from px2_twin.sims.latch_contact import trigger_v3 as G
    base = json.loads(BASE_SPEC.read_text())
    spec = {"generator": base["generator"], "name": "trigfix", **G.generate(params), "parameters": params}
    return nut_post(spec)


def params0() -> dict:
    p = copy.deepcopy(json.loads(BASE_SPEC.read_text())["parameters"])
    p.update(CHANGES)
    return p


def make_spec():
    spec = build(params0())
    spec["note"] = ("TRIG-FIX: TRIG-03 final (v3b16, bore z 16.0) + Ø6 needle roller tail, R2.0 rolled release block, "
                    "nut horn-tip trim, closing relief (b), heel hook. docs/handoffs/TRIG-FIX.md")
    SPEC.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("written", SPEC, spec["trigfix_nut_post"])


# ---------------------------------------------------------------- runs (TRIG-CHK1 machinery on this spec)
def _spec_for(dev):
    params = params0()
    params.update({k: v for k, v in dev.items() if not k.startswith("_")})
    spec = json.loads(SPEC.read_text()) if not any(not k.startswith("_") for k in dev) else build(params)
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    spec = copy.deepcopy(spec)
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    nut = (spec["pivots_B"]["nut"][0] + piv["nut"][0], spec["pivots_B"]["nut"][1] + piv["nut"][1])
    return spec, params, nut


chk1._spec_for = _spec_for
chk1.L_NS, chk1.L_ST, chk1.TILTS = L_NS, L_ST, TILTS


SPRING = {"trigger_Nmm": None}      # trigger return spring torque (LatchSpec.trigger_spring_torque_Nmm); None = preset


def _patch_spring(tau):
    import px2_twin.core.engine as E
    if not hasattr(E, "_trigfix_orig_load_preset"):
        E._trigfix_orig_load_preset = E.load_preset
    orig = E._trigfix_orig_load_preset

    def lp(name, *a, **k):
        d = orig(name, *a, **k)
        if tau is not None:
            d = d.model_copy(deep=True)
            d.latch.trigger_spring_torque_Nmm = float(tau)
        return d
    E.load_preset = lp


def _worker(task):
    import time
    name, dev, mu, F, conv, eye = task
    K.VARIANT["v"] = eye
    _patch_spring(dev.get("_spring", SPRING["trigger_Nmm"]))
    t0 = time.time()
    try:
        row = chk1.run_case(name, dev, mu, F, conv)
        row["eye"] = eye
    except Exception as e:  # report, never hide
        row = {"case": name, "mu": mu, "F_case": F, "dev": dev, "error": repr(e), "eye": eye}
    row["s"] = round(time.time() - t0, 1)
    return row


def run_parallel(tasks, out, procs=4):
    import multiprocessing as mp
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            j = json.loads(l)
            done.add((j["case"], j["mu"], j["F_case"], j.get("eye")))
    todo = [t for t in tasks if (t[0], t[2], t[3], t[5]) not in done]
    print(f"{out.name}: {len(todo)} to run ({len(done)} done)", flush=True)
    with mp.get_context("spawn").Pool(procs) as pool, open(out, "a", newline="\n") as fh:
        for i, row in enumerate(pool.imap_unordered(_worker, todo)):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(f"  {i + 1}/{len(todo)} {row['case']} mu {row['mu']} F {row['F_case']} {row.get('eye')} "
                  f"{row.get('error', '')} {row.get('s')} s", flush=True)


# ---------------------------------------------------------------- rules
def finger_arms():
    import pull_model_r8 as R8
    P, c, R, _, _ = R8.edge()
    pts = [R8.point(P, c, R, GROOVE_S + GROOVE_HALF * k / 6) for k in range(-6, 7)]
    arms = [a for p in pts for a in (p["arm_normal_mm"], p["arm_along_x_mm"])]
    ctr = R8.point(P, c, R, GROOVE_S)
    return {"groove_centre_B": ctr["point_B"], "groove_s_mm": GROOVE_S, "half_mm": GROOVE_HALF,
            "arm_centre_mm": ctr["arm_along_x_mm"], "arm_min_mm": min(arms), "arm_max_mm": max(arms)}


def rules(row, arms):
    """TRIG-CHK1's rule set; R8 on the finger groove (acceptance: 15-30 N at every mu and load, never > 45 N)."""
    out = chk1.rules_of(row, chk1.r8_arms())
    models = row.get("pull_models_N") or {}
    keys = chk1._governing_keys(models, row.get("seat_is_cad"))
    vals = [models[k] for k in keys if models.get(k) is not None and math.isfinite(models[k])]
    # upper: the twin's pull (largest governing model); lower: the smallest of the three statics models. `legacy`
    # (nut-sear friction reversed, docs/trigger_v3/pull_model.md: a labelled comparison) is reported, not judged.
    stat = [models[k] for k in ("statics", "statics_cad_seat", "statics_flat") if models.get(k) is not None]
    tau_hi, tau_lo = max(vals) * 38.0, min(stat) * 38.0              # the models report the pull at r 38
    up, low = tau_hi / arms["arm_min_mm"], tau_lo / arms["arm_max_mm"]
    low_leg = min(vals) * 38.0 / arms["arm_max_mm"]
    out["R8"] = ({"upper_N": round(up, 2), "lower_N": round(low, 2), "lower_incl_legacy_N": round(low_leg, 2),
                  "r38_N": row.get("pull_N"), "tau_max_Nmm": round(tau_hi, 1), "tau_min_Nmm": round(tau_lo, 1)},
                 low >= 15.0 and up <= 30.0)
    out["R8_cap45"] = (round(up, 2), up <= 45.0)
    out.pop("R8_accept", None)
    r9 = row.get("R9a") or {}
    for th in TILTS:
        k = f"{th * 1e3:.1f}mrad"
        worst = max((v["p0_MPa"] for kk in ("ns", "st") for t, v in r9.get(kk, {}).items() if t.endswith(k)), default=None)
        out[f"R9a_{k}"] = (worst, worst is not None and worst <= chk1.R9A_ALLOW)
    out.pop("R9a", None)
    return out


def load_rows(name):
    p = OUT / name
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def tables():
    arms = finger_arms()
    res = {"provenance": "simulated (2D latch twin, true runs at 517 / 600 N, never scaled); roller friction, R9a Hertz "
                         "and tilt model, finger groove band assumed",
           "finger_groove": arms, "mu_st_band": MU_ST, "L_ns_mm": L_NS, "L_st_mm": L_ST}
    for name in ("nominal", "closing", "corners_517", "corners_600", "mc_d12_517", "mc_d12_600", "mc_wide_517",
                 "mc_wide_600"):
        rows = load_rows(f"{name}.jsonl")
        if not rows:
            continue
        tab = []
        for r in sorted(rows, key=lambda r: (r["case"], r["F_case"], r["mu"], str(r.get("eye")))):
            if "error" in r:
                tab.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "error": r["error"]})
                continue
            ru = rules(r, arms)
            tab.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "mu_st": r.get("mu_st"), "eye": r.get("eye"),
                        "rules": {k: [v, ok] for k, (v, ok) in ru.items()}, "N_ns": r["N_ns"], "N_st": r["N_st"],
                        "R9a": r["R9a"], "R14": r.get("R14"), "interf_what": r.get("interf_what"),
                        "min_push_deg": r.get("min_push_deg"), "th_rear_deg": r.get("th_rear_deg")})
        res[name] = tab
        agg = {}
        for t in tab:
            if "rules" not in t:
                continue
            for k, (v, ok) in t["rules"].items():
                a = agg.setdefault(k, {"n": 0, "pass": 0, "fails": []})
                a["n"] += 1
                a["pass"] += int(bool(ok))
                if not ok and len(a["fails"]) < 6:
                    a["fails"].append(f"{t['case']}@{t['F']}/{t['mu']}")
        res[name + "_yield"] = agg
    # run-maximum forces on the loaded path (for the insert / R9b-d restatements)
    nom = [r for r in load_rows("nominal.jsonl") if "error" not in r]
    res["run_max"] = {int(F): {"N_ns": max(v["N"] for r in nom if r["F_case"] == F for v in r["R9a"]["ns"].values()),
                               "N_st": max(v["N"] for r in nom if r["F_case"] == F for v in r["R9a"]["st"].values())}
                      for F in LOADS}
    TABLES.write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    import multiprocessing as mp
    mp.freeze_support()
    mode = sys.argv[1]
    if mode == "spec":
        make_spec()
    elif mode == "nominal":
        tasks = [(f"nominal_st{ms:.3f}", {"_mu_st": ms}, mu, F, True, "eye40") for F in LOADS for mu in MUS for ms in MU_ST]
        run_parallel(tasks, OUT / "nominal.jsonl")
    elif mode == "closing":
        tasks = [(f"closing_{e}", {"_mu_st": 0.005}, mu, F, False, e) for e in ("eye475", "twin") for F in LOADS
                 for mu in MUS]
        run_parallel(tasks, OUT / "closing.jsonl")
    elif mode == "corners":
        F = float(sys.argv[2])
        tasks = [(n, {**dev, "_mu_st": ms}, mu, F, False, "eye40") for n, dev in chk1.corner_cases(chk1.BANDS["d12"])
                 for mu, ms in ((0.05, 0.001), (0.30, 0.005))]
        run_parallel(tasks, OUT / f"corners_{int(F)}.jsonl")
    elif mode == "mc":
        band, n, seed, F = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        rng = np.random.default_rng(seed)
        devs = [chk1.sample(rng, chk1.BANDS[band]) for _ in range(n)]
        tasks = [(f"mc{band}{seed}_{i}", {**dev, "_mu_st": ms}, mu, F, False, "eye40") for i, dev in enumerate(devs)
                 for mu, ms in ((0.05, 0.001), (0.30, 0.005))]
        run_parallel(tasks, OUT / f"mc_{band}_{int(F)}.jsonl")
    elif mode == "sweep":
        # design sweep on the R7 / R4 / R8 / R9a extremes: name=param:value;param:value ... (keys of CHANGES or
        # generator parameters; _spring = trigger return spring torque N.mm)
        designs = {}
        for arg in sys.argv[2:]:
            nm, kv = arg.split("=", 1)
            designs[nm] = {k: (float(v) if k != "st_roller_clear" else v == "True")
                           for k, v in (x.split(":") for x in kv.split(";"))}
        tasks = [(f"sw_{nm}", {**dv, "_mu_st": ms}, mu, F, False, "eye40") for nm, dv in designs.items()
                 for (mu, ms, F) in ((0.30, 0.005, 517.0), (0.05, 0.001, 517.0), (0.30, 0.005, 600.0))]
        run_parallel(tasks, OUT / "sweep.jsonl")
    elif mode == "tables":
        r = tables()
        print(json.dumps({k: v for k, v in r.items() if k.endswith("_yield") or k in ("finger_groove", "run_max")},
                         indent=1, default=str))
