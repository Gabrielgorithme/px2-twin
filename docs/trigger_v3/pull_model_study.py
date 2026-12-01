"""TRIG-12: settle the trigger-pull model. Writes docs/trigger_v3/pull_model_tables.json and prints the tables of
docs/trigger_v3/pull_model.md.

    python docs/trigger_v3/pull_model_study.py [preset] [loads]      (defaults: trigger_v3_candidate 517,600)

Models compared at each trigger angle (all simulated, same solved pose):
  legacy        _eval_trigger_forces: the old chain evaluator (string torque F x (sy - pivot), fixed friction senses)
  statics_flat  contact-constrained statics (_finger_torque), string torque F x (sy - pivot)   = TRIG-01 as merged
  statics       contact-constrained statics, string torque from the solved string contact      = settled (TRIG-12)
  statics_cad   contact-constrained statics, string torque F x 9.0831 mm (CAD NutV2 groove arm about the bore)
Third derivation (work): over [a, a + d] of trigger, finger work = string work (F x string travel, read from the
pose solve, not from any torque) + spring work + friction work mu N |slip| at both contacts.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.latch_contact import sim as S  # noqa: E402

MUS = (0.0, 0.05, 0.15, 0.30)
R_RULE = 38.0          # R8 text: pull force at r_finger 38 mm


def latched(preset: str, mu: float, f: float):
    d = load_preset(preset)
    d.latch.mu = mu
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    sim.reset()
    sim.move_to(0.0, "approach", None, travel_step=0.05, f_string=f, lt_spec=d.latch)
    sim.relax(60)
    sim.move_to(sim.tMax, "pull_away", None, travel_step=0.05, f_string=f, lt_spec=d.latch)
    sim.relax(60)
    assert sim.captured()
    ref = sim._pose_ref()
    assert sim._pull_pose(0.0, ref)
    sim.t = min(sim.kin.tAvail, 120.0)
    sim.set_pose()
    sim.fired = True
    return sim, d


def torque(sim, deg, f, mu, lt, **kw):
    tau, i = sim._finger_torque(deg, f, mu, lt, **kw)
    return (None if tau is None else tau * i["tg"]), i


def legacy(sim, f, mu, lt, mode="flat"):
    sim.holder = "nut"
    old = sim.string_torque_mode
    return S._eval_trigger_forces(sim, f, mu, lt)


def at_zero(preset: str, f: float) -> dict:
    out = {}
    for mu in MUS:
        sim, d = latched(preset, mu, f)
        lt = d.latch
        row = {}
        for m in ("flat", "contact", "cad_seat"):
            tau, i = torque(sim, 0.0, f, mu, lt, string_mode=m)
            row[m] = {"tau_finger_Nmm": tau, "F38_N": tau / R_RULE, "N_ns": i["N_ns"], "N_st": i["N_st"],
                      "tau_str_Nmm": i["tau_str"]}
        si = i["string"]
        row["string"] = {"arm_flat_mm": si["tau_flat"] / f, "arm_contact_mm": si.get("arm_contact"),
                         "arm_cad_mm": S.CAD_STRING_SEAT_ARM_MM, "normal_N": si["n_str"], "floor_on": si["floor_on"],
                         "N_string_nut": si.get("N_string_nut"), "R_floor": si.get("R_floor"),
                         "string_B": [S.DEFAULT_NUT_ORIGIN_B[0] - sim.sx, S.DEFAULT_NUT_ORIGIN_B[1] + sim.sy]}
        row["kin"] = {"dn": i["dn"], "ds": i["ds"], "dt": i["dt"], "slip_ns": i["slip_ns"], "slip_st": i["slip_st"]}
        lg = legacy(sim, f, mu, lt)
        row["legacy"] = {"F38_N": lg["F_trig"] * lt.trigger_finger_radius_mm / R_RULE, "N_ns": lg["N_ns"], "N_st": lg["N_st"]}
        # friction-sense decomposition of the statics (flat string arm, as the legacy evaluator)
        dec = {}
        for gns in (1.0, -1.0):
            for gst in (1.0, -1.0):
                tau, i2 = torque(sim, 0.0, f, mu, lt, string_mode="flat", fric=(gns, gst))
                dec[f"{gns:+.0f},{gst:+.0f}"] = None if tau is None else tau / R_RULE
        row["fric_senses_flat"] = dec
        row["slip_senses"] = [(i["slip_ns"] > 0) - (i["slip_ns"] < 0), (i["slip_st"] > 0) - (i["slip_st"] < 0)]
        # springs at 0 and 2x
        row["springs"] = {}
        for k in (0.0, 1.0, 2.0):
            for m in ("contact", "cad_seat"):
                tau, _ = torque(sim, 0.0, f, mu, lt, string_mode=m, spring_scale=(k, k))
                row["springs"][f"{m} x{k:g}"] = tau / R_RULE
        out[mu] = row
    return out


def work_balance(preset: str, f: float, mu: float, a: float, b: float, h: float = 1.0 / 64) -> dict:
    sim, d = latched(preset, mu, f)
    lt = d.latch
    ref = sim._pose_ref()
    rows = []
    n = int(round(b / h))
    for j in range(n + 1):
        deg = j * h
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
        if deg < a - 1e-12:
            continue
        r = {"deg": deg, "sx": sim.sx, "nut": sim.nut.deg, "sear": sim.searB.deg, "trig": sim.trigB.deg}
        for m in ("contact", "flat", "cad_seat"):
            tau, i = torque(sim, deg, f, mu, lt, string_mode=m)
            r[m] = (tau, i)
        lg = legacy(sim, f, mu, lt)
        r["legacy_tau"] = lg["F_trig"] * lt.trigger_finger_radius_mm
        rows.append(r)
    rad = lambda x: math.radians(x)
    trap = lambda key: sum(0.5 * (key(p) + key(q)) * rad(q["deg"] - p["deg"]) for p, q in zip(rows, rows[1:]))
    p, q = rows[0], rows[-1]
    i0 = p["contact"][1]
    # string: the nut is driven closed (string pushed back): work done on the string = F x |travel|
    w_string = f * (q["sx"] - p["sx"]) * (1.0 if q["nut"] < p["nut"] else -1.0)
    w_string = f * abs(q["sx"] - p["sx"]) if q["nut"] < p["nut"] else -f * abs(q["sx"] - p["sx"])
    w_spr = -(i0["tau_spr"] * rad(q["sear"] - p["sear"]) + i0["tau_ret"] * rad(q["trig"] - p["trig"]))
    res = {"range_deg": [a, b], "string_travel_mm": q["sx"] - p["sx"], "nut_rot_deg": q["nut"] - p["nut"],
           "W_string_Nmm": w_string, "W_springs_Nmm": w_spr, "dtrig_rad": rad(q["trig"] - p["trig"])}
    for m in ("contact", "flat", "cad_seat"):
        wf = trap(lambda r: r[m][0])
        diss = sum(mu * 0.5 * sum(x[m][1]["N_ns"] * abs(x[m][1]["slip_ns"]) + x[m][1]["N_st"] * abs(x[m][1]["slip_st"])
                                  for x in (u, v)) * rad(abs(v["trig"] - u["trig"])) for u, v in zip(rows, rows[1:]))
        res[m] = {"W_finger_Nmm": wf, "W_friction_Nmm": diss, "residual_Nmm": wf - (w_string + w_spr + diss),
                  "residual_pct": 100.0 * (wf - (w_string + w_spr + diss)) / max(abs(wf), 1e-9),
                  "F38_energy_N": (w_string + w_spr + diss) / rad(q["deg"] - p["deg"]) / R_RULE,
                  "F38_model_mean_N": wf / rad(q["deg"] - p["deg"]) / R_RULE}
    res["legacy"] = {"W_finger_Nmm": trap(lambda r: r["legacy_tau"]),
                     "implied_friction_Nmm": trap(lambda r: r["legacy_tau"]) - w_string - w_spr}
    return res


def main() -> None:
    preset = sys.argv[1] if len(sys.argv) > 1 else "trigger_v3_candidate"
    loads = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "517,600").split(",")]
    out = {"preset": preset, "provenance": "simulated (2D latch twin, rigid, Coulomb, quasi-static); springs and "
           "friction assumed; CAD seat arm from CAD", "loads": {}}
    for f in loads:
        z = at_zero(preset, f)
        wb = {mu: [work_balance(preset, f, mu, 0.0, 0.25), work_balance(preset, f, mu, 0.0, 3.0)] for mu in MUS}
        out["loads"][str(f)] = {"at_zero": {str(k): v for k, v in z.items()}, "work": {str(k): v for k, v in wb.items()}}
        print(f"\n== {preset} {f:g} N, trigger 0 deg, F at r {R_RULE:g} (N) ==")
        print("mu | legacy | statics flat (TRIG-01) | statics contact | statics CAD seat | arms flat/contact/CAD mm")
        for mu, r in z.items():
            s = r["string"]
            print(f"{mu} | {r['legacy']['F38_N']:.2f} | {r['flat']['F38_N']:.2f} | {r['contact']['F38_N']:.2f} | "
                  f"{r['cad_seat']['F38_N']:.2f} | {s['arm_flat_mm']:.3f}/{s['arm_contact_mm']:.3f}/{s['arm_cad_mm']:.4f}")
        print("mu | slip senses | statics flat by friction senses (ns, st): ++ +- -+ --")
        for mu, r in z.items():
            dd = r["fric_senses_flat"]
            print(f"{mu} | {r['slip_senses']} | " + " ".join(f"{k}:{'free' if v is None else f'{v:.2f}'}" for k, v in dd.items()))
        print("work balance [a,b] | model | W_finger | W_string(travel) + W_spr + W_fric | residual %")
        for mu, ws in wb.items():
            for w in ws:
                for m in ("contact", "flat", "cad_seat"):
                    x = w[m]
                    print(f"mu {mu} {w['range_deg']} | {m} | {x['W_finger_Nmm']:.3f} | {w['W_string_Nmm']:.3f} + "
                          f"{w['W_springs_Nmm']:.3f} + {x['W_friction_Nmm']:.3f} | {x['residual_pct']:+.2f} | "
                          f"F_energy {x['F38_energy_N']:.2f} vs model mean {x['F38_model_mean_N']:.2f}")
                print(f"mu {mu} {w['range_deg']} | legacy | W_finger {w['legacy']['W_finger_Nmm']:.3f} implied friction "
                      f"{w['legacy']['implied_friction_Nmm']:.3f}")
    dst = Path(__file__).with_name("pull_model_tables.json" if preset == "trigger_v3_candidate" else f"pull_model_tables_{preset}.json")
    dst.write_text(json.dumps(out, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)),
                   encoding="utf-8", newline="\n")  # LF on every PC
    print("wrote", dst)


if __name__ == "__main__":
    main()
