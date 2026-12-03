"""TRIG-HW: latch twin reruns with the stops and springs TRIG-HW designs (nothing in px2_twin is edited).

The TRIG-NUT steel-nut spec (docs/trigger_nut/tn_latch.py steel_spec) is run through TRIG-FIX's rule set
(trigfix._worker -> trigger_chk1.run_case) with the latch config patched per run:
  sear close stop  cfg.parts.sear.max   (twin 2.0 deg; TRIG-HW pin: 2.03 deg, band from the hole tolerance)
  nut open stop    cfg.nut.thMax        (twin 46 deg assumed; TRIG-HW pin: 51.6 deg)
  trigger spring   latch.trigger_spring_torque_Nmm (twin 30, constant; TRIG-HW torsion spring 32 at rest,
                   35.75 at 3 deg: the floor case runs the rest value, the cap case the 3 deg value)
  sear spring      latch.sear_spring_torque_Nmm (twin 15; TRIG-HW 21.1 N mm closing at the latched pose)
Rows: capture, release, R1, R3, R4, R6, R7, R8 (upper twin pull / lower statics on TRIG-CHK1's groove arms),
N_ns, N_st, interference, compared with the TRIG-NUT nominal rows.

    python docs/trigger_hw/hw_twin.py run      -> audit_out/trigger_hw/twin.jsonl (4 workers)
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

# trigger rest offset (twin angle; negative = rest moved away from the pull = more engagement), per case
REST = {"rest-1.0_517_mu005": -1.0, "rest-1.0_600_mu030": -1.0, "rest-0.5_517_mu005": -0.5, "rest-1.5_517_mu005": -1.5}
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
    ("rest-1.0_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 50.0, 30.0),
    ("rest-1.0_600_mu030", 600.0, 0.30, 0.005, 2.03, 51.6, 50.0, 30.0),
    ("rest-0.5_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 50.0, 30.0),
    ("rest-1.5_517_mu005", 517.0, 0.05, 0.001, 2.03, 51.6, 50.0, 30.0),
    ("iso_trig32", 600.0, 0.30, 0.005, 2.0, 46.0, 32.0, None),
    ("iso_nut51.6", 600.0, 0.30, 0.005, 2.0, 51.6, None, None),
    ("iso_sear2.03", 600.0, 0.30, 0.005, 2.03, 46.0, None, None),
    ("iso_searspring21.1", 600.0, 0.30, 0.005, 2.0, 46.0, None, 21.1),
    ("base_600_mu030", 600.0, 0.30, 0.005, 2.0, 46.0, None, None),
    ("base_517_mu005", 517.0, 0.05, 0.001, 2.0, 46.0, None, None),
    ("hw_600_mu030_sear1.70", 600.0, 0.30, 0.005, 1.70, 51.6, 35.75, 21.1),
    ("hw_600_mu030_sear2.35", 600.0, 0.30, 0.005, 2.35, 51.6, 35.75, 21.1),
    ("hw_517_mu005_sear1.70", 517.0, 0.05, 0.001, 1.70, 51.6, 32.0, 21.1),
    ("hw_517_mu005_sear2.35", 517.0, 0.05, 0.001, 2.35, 51.6, 32.0, 21.1),
    ("hw_517_mu030_sear2.03", 517.0, 0.30, 0.005, 2.03, 51.6, 35.75, 21.1),
    ("hw_600_mu005_sear2.03", 600.0, 0.05, 0.001, 2.03, 51.6, 32.0, 21.1),
]


def _job(case):
    name, F, mu, mu_st, smax, nmax, tsp, ssp = case
    import tn_latch
    import trigfix as T
    import px2_twin.sims.latch_contact.sim as SIM
    import px2_twin.core.engine as E
    T.SPEC = tn_latch.ensure_spec()
    if not hasattr(SIM, "_hw_orig_cfg"):
        SIM._hw_orig_cfg = SIM._build_latch_cfg

    def cfg(design, cad):
        c = SIM._hw_orig_cfg(design, cad)
        c["parts"]["sear"]["max"] = float(smax)
        c["nut"]["thMax"] = float(nmax)
        if REST.get(name) is not None:
            c["parts"]["trigger"]["min"] = float(REST[name])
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


def run(prefix="", workers="4"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        rows = list(ex.map(_job, CASES))
    (RAW / "twin.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8", newline="\n")


def table():
    rows = [json.loads(l) for l in (RAW / "twin.jsonl").read_text().splitlines()]
    out = []
    for r in rows:
        keep = {k: r.get(k) for k in ("case", "F_case", "mu", "mu_st", "patch", "captured", "released", "break_deg",
                                      "hold_deg", "N_ns", "N_st", "max_interf_mm", "min_push_deg", "R1_latch_mm",
                                      "R3_mm", "R4_mm", "pull_N", "error", "rules_error")}
        rr = r.get("rules") or {}
        keep["rules"] = rr
        out.append(keep)
    OUT.write_text(json.dumps({"provenance": "simulated (2D latch twin); patched stop angles and spring torques are "
                                             "TRIG-HW design values (assumed)", "rows": out}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")
    for k in out:
        print(json.dumps(k)[:600])


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*sys.argv[2:])
