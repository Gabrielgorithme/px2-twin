"""TRIG-HW: latch twin reruns with the stops and springs TRIG-HW designs (nothing in px2_twin is edited).

The TRIG-NUT steel-nut spec (docs/trigger_nut/tn_latch.py steel_spec) is run through TRIG-FIX's rule set
(trigfix._worker -> trigger_chk1.run_case) with the latch config patched per run:
  sear close stop  cfg.parts.sear.max   (twin 2.0 deg; TRIG-HW pin: 2.03 deg, band from the hole tolerance)
  nut open stop    cfg.nut.thMax        (twin 46 deg assumed; TRIG-HW pin: 51.6 deg)
  trigger spring   latch.trigger_spring_torque_Nmm (preset 150; TRIG-HW compression spring 150.3 N mm at rest,
                   158.7 at 3 deg: the floor case runs the rest value, the cap case the 3 deg value)
  sear spring      latch.sear_spring_torque_Nmm (twin 15; TRIG-HW torsion spring 28.1 N mm closing at the latch)
  rest stop        trigger outline (and its exact contact chain) turned about the trigger pivot by the offset
Rows: capture, release, R1, R3, R4, R6, R7, R8 (upper twin pull / lower statics on TRIG-CHK1's groove arms),
N_ns, N_st, interference, compared with the TRIG-NUT nominal rows.

    python docs/trigger_hw/hw_twin.py run      -> audit_out/trigger_hw/twin.jsonl (3 workers)
    python docs/trigger_hw/hw_twin.py table    -> docs/trigger_hw/hw_twin.json
Loads, angles: simulated; springs and stop angles: TRIG-HW design values (assumed); nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_fix", ROOT / "docs" / "trigger_chk1",
          ROOT / "docs" / "trigger_chk2", ROOT / "docs" / "trigger_mfg", ROOT / "docs" / "trigger_nut", HERE):
    sys.path.insert(0, str(q))

RAW = ROOT / "audit_out" / "trigger_hw"
OUT = HERE / "hw_twin.json"

# trigger rest offset (twin angle; negative = rest moved away from the pull = more engagement), per case.
# The twin's latched frame always puts the trigger at 0 deg (cfg trigger.min is not used for the latched pose), so a
# rest-stop setting is run as the trigger outline rotated about its pivot by the offset: the twin's 0 is then the new
# rest, and break/hold/pull are measured from it, as on the bench.
REST = {"rest-1.0_517_mu005": -1.0, "rest-1.0_600_mu030": -1.0, "rest+1.0_517_mu005": 1.0, "rest+1.0_600_mu030": 1.0,
        "rest+1.5_600_mu030": 1.5, "rest-1.25_517_mu005": -1.25}
# (name, F, mu, mu_st, sear_max, nut_thmax, trigger_spring, sear_spring)
CASES = [
    ("final_600_mu030", 600.0, 0.30, 0.005, 2.03, 51.6, 158.7, 28.1),
    ("final_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 150.3, 28.1),
    ("final_517_mu030", 517.0, 0.30, 0.005, 2.03, 51.6, 158.7, 28.1),
    ("final_600_mu005", 600.0, 0.05, 0.001, 2.03, 51.6, 150.3, 28.1),
    ("final_600_mu030_sear1.50", 600.0, 0.30, 0.005, 1.50, 51.6, 158.7, 28.1),
    ("final_517_mu005_sear2.55", 517.0, 0.05, 0.001, 2.55, 51.6, 150.3, 28.1),
    ("final_517_mu005_nut51.3", 517.0, 0.05, 0.001, 2.03, 51.3, 150.3, 28.1),
    ("final_600_mu030_nut51.9", 600.0, 0.30, 0.005, 2.03, 51.9, 158.7, 28.1),
    ("rest-1.0_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 150.3, 28.1),
    ("rest-1.0_600_mu030", 600.0, 0.30, 0.005, 2.03, 51.6, 158.7, 28.1),
    ("rest+1.0_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 150.3, 28.1),
    ("rest+1.0_600_mu030", 600.0, 0.30, 0.005, 2.03, 51.6, 158.7, 28.1),
    ("rest+1.5_600_mu030", 600.0, 0.30, 0.005, 2.03, 51.6, 158.7, 28.1),
    ("rest-1.25_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 150.3, 28.1),
    ("iso_trig32", 600.0, 0.30, 0.005, 2.0, 46.0, 32.0, None),
    ("iso_nut51.6", 600.0, 0.30, 0.005, 2.0, 51.6, None, None),
    ("iso_sear2.03", 600.0, 0.30, 0.005, 2.03, 46.0, None, None),
    ("iso_searspring21.1", 600.0, 0.30, 0.005, 2.0, 46.0, None, 21.1),
    ("base_600_mu030", 600.0, 0.30, 0.005, 2.0, 46.0, None, None),
    ("base_517_mu005", 517.0, 0.05, 0.001, 2.0, 46.0, None, None),
]


def _rest_spec(spec_path, d_twin):
    """Spec with the trigger outline rotated about its pivot so that the twin's 0 deg is the rest set d_twin away.
    A twin angle d is a rotation by -d in frame B (x, z), so the outline at rest d_twin is the nominal one turned by
    -d_twin (radians, CCW in x-z)."""
    import math
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    a = math.radians(-float(d_twin))
    c, s = math.cos(a), math.sin(a)
    spec["profiles_rel_B"]["trigger"] = [[round(c * x - s * z, 6), round(s * x + c * z, 6)]
                                         for x, z in spec["profiles_rel_B"]["trigger"]]
    out = RAW / f"spec_rest{d_twin:+.2f}.json"
    RAW.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    return out


def _rotate_st_features(d_twin):
    """Turn the generator's exact sear-trigger chain (trigger-relative) with the outline, so the twin keeps the exact
    circle-on-chain contact (the nominal rows' model) instead of falling back to polygons."""
    import copy
    import math
    import px2_twin.sims.latch_contact.trigger_v3 as G
    if not hasattr(G, "_hw_orig_cf"):
        G._hw_orig_cf = G.contact_features
    a = math.radians(-float(d_twin))
    c, s = math.cos(a), math.sin(a)
    rot = lambda q: [c * q[0] - s * q[1], s * q[0] + c * q[1]]

    def cf(params):
        f = copy.deepcopy(G._hw_orig_cf(params))
        st = (f or {}).get("sear_trigger")
        if st:
            for prim in st["blade"]["chain_rel_trigger_B"]:
                for k in ("p0", "p1", "c"):
                    if k in prim:
                        prim[k] = rot(prim[k])
        return f
    G.contact_features = cf


def _job(case):
    name, F, mu, mu_st, smax, nmax, tsp, ssp = case
    import tn_latch
    import trigfix as T
    import px2_twin.sims.latch_contact.sim as SIM
    import px2_twin.core.engine as E
    T.SPEC = tn_latch.ensure_spec()
    if REST.get(name) is not None:
        T.SPEC = _rest_spec(T.SPEC, REST[name])
        _rotate_st_features(REST[name])
    if not hasattr(SIM, "_hw_orig_cfg"):
        SIM._hw_orig_cfg = SIM._build_latch_cfg

    def cfg(design, cad):
        c = SIM._hw_orig_cfg(design, cad)
        c["parts"]["sear"]["max"] = float(smax)
        c["nut"]["thMax"] = float(nmax)
        return c
    SIM._build_latch_cfg = cfg
    # sear spring: wrap the true load_preset, then let trigfix._patch_spring wrap ours (it builds on
    # E._trigfix_orig_load_preset)
    if not hasattr(E, "_hw_true_load_preset"):
        E._hw_true_load_preset = getattr(E, "_trigfix_orig_load_preset", E.load_preset)
    true_lp = E._hw_true_load_preset

    def lp(n, *a, **k):
        d = true_lp(n, *a, **k)
        if ssp is not None:
            d = d.model_copy(deep=True)
            d.latch.sear_spring_torque_Nmm = float(ssp)
        return d
    E._trigfix_orig_load_preset = lp
    T._patch_spring(tsp)
    dev = {"_mu_st": mu_st}
    if tsp is not None:
        dev["_spring"] = tsp
    row = T._worker((name, dev, mu, F, False, "eye40"))
    row["patch"] = {"sear_max": smax, "nut_thMax": nmax, "trigger_spring": tsp, "sear_spring": ssp}
    arms = T.finger_arms()
    try:
        row["rules"] = T.rules(row, arms)
    except Exception as e:  # report, never hide
        row["rules_error"] = repr(e)
    return json.loads(json.dumps(row, default=str))


def run(names="", workers="3"):
    """Run every case, or only the comma-separated case names given (merged into the existing twin.jsonl)."""
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    want = [n for n in names.split(",") if n]
    cases = [c for c in CASES if not want or c[0] in want]
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        new = {r["case"]: r for r in ex.map(_job, cases)}
    path = RAW / "twin.jsonl"
    old = [json.loads(l) for l in path.read_text().splitlines()] if (want and path.exists()) else []
    rows = [new.pop(r["case"], r) for r in old] + list(new.values())
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8", newline="\n")


def table():
    rows = [json.loads(l) for l in (RAW / "twin.jsonl").read_text().splitlines()]
    out = []
    for r in rows:
        keep = {k: r.get(k) for k in ("case", "F_case", "mu", "mu_st", "patch", "captured", "released", "break_deg",
                                      "hold_deg", "N_ns", "N_st", "max_interf_mm", "min_push_deg", "R1_latch_mm",
                                      "R3_mm", "R4_mm", "pull_N", "st_model", "latched_frame", "error", "rules_error")}
        rr = r.get("rules") or {}
        keep["rules"] = rr
        out.append(keep)
    OUT.write_text(json.dumps({"provenance": "simulated (2D latch twin); patched stop angles and spring torques are "
                                             "TRIG-HW design values (assumed)", "rows": out}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")
    for k in out:
        print(json.dumps(k)[:600])


def md():
    """Markdown table of docs/trigger_hw/hw_twin.json for the handoff (R8 judged on the 15-45 N window)."""
    rows = json.loads(OUT.read_text(encoding="utf-8"))["rows"]
    print("| Case | F N | mu | rest deg | sear stop | nut stop | trig spring N mm | sear spring N mm | capture / release "
          "| R1 mm | R3 mm | R4 mm | R6 hold deg | R7 break deg | R8 groove N (low-high) | R12 push deg | FAIL (TRIG-FIX rules) |")
    print("|" + "---|" * 17)
    for r in rows:
        rr, pt = r.get("rules") or {}, r["patch"]
        if not rr:
            lf = r.get("latched_frame") or {}
            why = r.get("error") or (f"no rules ({r.get('rules_error')}): latched sear-trigger contact at "
                                     f"B{lf.get('contact_st_B')}, normal {lf.get('fn_st_B')}, contact model "
                                     f"{r.get('st_model')}, break {r.get('break_deg')}")
            print(f"| {r['case']} | {r['F_case']:.0f} | {r['mu']} | {REST.get(r['case'], 0.0):+.2f} | {why} |")
            continue
        v = lambda k: rr[k][0]
        r8 = v("R8")
        fails = [k for k, x in rr.items() if x[-1] is False and k not in ("R8",)]
        if not (r8["lower_N"] >= 15.0 and r8["upper_N"] <= 45.0):
            fails.append("R8 15-45")
        rest = REST.get(r["case"], 0.0)
        print(f"| {r['case']} | {r['F_case']:.0f} | {r['mu']} | {rest:+.2f} | {pt['sear_max']} | {pt['nut_thMax']} | "
              f"{pt['trigger_spring'] if pt['trigger_spring'] is not None else '150 (preset)'} | "
              f"{pt['sear_spring'] if pt['sear_spring'] is not None else '15 (preset)'} | "
              f"{'yes' if r['captured'] else 'NO'} / {'yes' if r['released'] else 'NO'} | {v('R1'):.3f} | {v('R3'):.3f} | "
              f"{v('R4'):.3f} | {v('R6'):.2f} | {v('R7'):.2f} | {r8['lower_N']:.2f}-{r8['upper_N']:.2f} | "
              f"{v('R12_push'):.1f} | {', '.join(fails) or 'none'} |")


if __name__ == "__main__":
    {"run": run, "table": table, "md": md}[sys.argv[1]](*sys.argv[2:])
