"""TRIG-12 rework (audit TRIG-12.2 F1): N_ns and N_st over a whole true run, legacy against what the run reports.

Some R9 figures on file were computed from the largest N_ns of a run (TRIG-03: the frames' N_ns_N, latched pose and
every pull pose up to the break), not from the latched value. This script runs the v3 candidate (auto_test: latch,
pull on the 1/8 deg grid to the break, release) at 517 and 600 N and mu 0.05 / 0.15 / 0.30 and records, at the
latched pose and at every recorded pull pose, the legacy evaluator's forces and the force envelope the run reports
(sim.force_envelope, the value written to the frames and samples). It also records the frames of the latch taking
the load (pull_away phase, sim._settling_forces): the legacy N_ns there, the flat arm (string height above the nut
pivot) the legacy formula used, and the N_ns the frame now carries. Writes pull_model_runmax.json (LF).

    python docs/trigger_v3/pull_model_runmax.py          # 3 workers, about 1 min on Winder
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.latch_contact import sim as S  # noqa: E402

PRESET = "trigger_v3_candidate"
LOADS = (517.0, 600.0)
MUS = (0.05, 0.15, 0.30)


def _corner_geom(d) -> dict:
    """The corner geometry the sim's own corner check reads (sim.py, evaluate: _resolve_latch_geometry + _corner_geometry)."""
    sp, tp, nut, sear, trig = S._resolve_latch_geometry(d, load_snapshot())
    geom = {"nut_pivot_B": d.latch.nut_pivot_B, "nut_poly": nut, "sear_pivot_B": sp, "sear_poly": sear,
            "trigger_pivot_B": tp, "trigger_poly": trig, "sear_vs_nut": S._resolve_sear_vs_nut(d)}
    return S._corner_geometry(d, geom)[0]


def run(f: float, mu: float) -> dict:
    d = load_preset(PRESET)
    d.latch.mu = mu
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    rec: list[dict] = []
    envelope = sim.force_envelope

    def logged(info, models, sinfo=None):           # the run's own call, recorded (no change to what it returns)
        e = envelope(info, models, sinfo)
        rec.append({"trigger_deg": float(sim.trigB.deg), "legacy_N_ns": float(models["legacy"]["N_ns"]),
                    "legacy_N_st": float(models["legacy"]["N_st"]), "envelope_N_ns": float(e["N_ns"]),
                    "envelope_N_st": float(e["N_st"]), "N_ns_from": e["N_ns_from"], "N_st_from": e["N_st_from"]})
        return e

    sim.force_envelope = logged
    creep: list[dict] = []
    settling = sim._settling_forces

    def logged_settling(fs, m, lt):                  # frames of the latch taking the load (pull_away phase)
        e = settling(fs, m, lt)
        leg = S._eval_trigger_forces(sim, fs, m, lt)
        creep.append({"t_mm": float(sim.t), "legacy_N_ns": float(leg["N_ns"]), "settling_N_ns": float(e["N_ns"]),
                      "flat_arm_mm": float(sim.sy - sim.nut.py), "nut_deg": float(sim.nut.deg), "model": e.get("model")})
        return e

    sim._settling_forces = logged_settling
    res, frames, curve = sim.auto_test(travel_step=float(d.solver.latch_travel_step_mm), f_string=f, lt_spec=d.latch,
                                       trigger_step_deg=0.125)
    held = [fr for fr in frames if fr.phase in ("pull_away", "trigger_pull")]
    # audit TRIG-12.3 F1/F2: N_st on the pre-break poses, frame by frame, with the review's spine metric (B2,
    # handcalc_review.py: trigger_pull frames whose sear-trigger contact is within 0.05 mm of a convex corner)
    geom = _corner_geom(d)
    def legacy_at(deg):                              # frames store the pose rounded; take the nearest solved pose
        r = min(rec, key=lambda r: abs(r["trigger_deg"] - deg))
        return r if abs(r["trigger_deg"] - deg) < 1e-3 else None
    pulls = []
    for fr in frames:
        if fr.phase != "trigger_pull" or fr.contact_st_B is None:
            continue
        cd = S.contact_corner_distances(fr, geom).get("st", {})
        lg = legacy_at(float(fr.trigger_deg))
        pulls.append({"trigger_deg": float(fr.trigger_deg), "N_st_N": float(fr.N_st_N),
                      "st_corner_mm": min(cd.values()) if cd else None,
                      "legacy_N_st": None if lg is None else lg["legacy_N_st"],
                      "N_st_from": None if lg is None else lg["N_st_from"]})
    spine = [p for p in pulls if p["st_corner_mm"] is not None and p["st_corner_mm"] < 0.05]
    top = max(pulls, key=lambda p: p["N_st_N"])
    ratios = [p["N_st_N"] / p["legacy_N_st"] for p in pulls if p["legacy_N_st"]]
    sratios = [p["N_st_N"] / p["legacy_N_st"] for p in spine if p["legacy_N_st"]]
    nst = {"latched_N_st": float(rec[0]["envelope_N_st"]), "latched_legacy_N_st": float(rec[0]["legacy_N_st"]),
           "pre_break_frame_max_N_st": top["N_st_N"], "pre_break_frame_max_at_trigger_deg": top["trigger_deg"],
           "pre_break_frame_max_from": top["N_st_from"], "pre_break_frame_max_st_corner_mm": top["st_corner_mm"],
           "pre_break_max_pose_ratio": max(ratios) if ratios else None,
           "frame_max_over_latched": top["N_st_N"] / float(rec[0]["envelope_N_st"]),
           "spine_frames": len(spine),
           "spine_trigger_deg": [spine[0]["trigger_deg"], spine[-1]["trigger_deg"]] if spine else None,
           "spine_max_N_st": max((p["N_st_N"] for p in spine), default=None),
           "spine_max_legacy_N_st": max((p["legacy_N_st"] or 0.0 for p in spine), default=None),
           "spine_max_pose_ratio": max(sratios) if sratios else None,
           "frames": pulls}
    out = {"F_string": f, "mu": mu, "captured": res["captured"], "released": res["released"],
           "break_deg": res["sear_break_deg"], "poses": len(rec),
           "frames_max_N_ns_N": max(fr.N_ns_N for fr in held), "frames_max_N_st_N": max(fr.N_st_N for fr in held)}
    for q in ("N_ns", "N_st"):
        for k in ("legacy", "envelope"):
            top = max(rec, key=lambda r: r[f"{k}_{q}"])
            out[f"{k}_max_{q}"] = top[f"{k}_{q}"]
            out[f"{k}_max_{q}_at_trigger_deg"] = top["trigger_deg"]
        out[f"factor_of_maxima_{q}"] = out[f"envelope_max_{q}"] / out[f"legacy_max_{q}"]
        ratios = [r[f"envelope_{q}"] / r[f"legacy_{q}"] for r in rec if r[f"legacy_{q}"] > 1.0]
        out[f"pose_ratio_{q}_min_max"] = [min(ratios), max(ratios)]
        out[f"{q}_from"] = sorted({r[f"{q}_from"] for r in rec})
    out["latched"] = rec[0]
    out["N_st_pre_break"] = nst
    lc = [c for c in creep if c["legacy_N_ns"] > 0.0]
    if lc:
        top = max(lc, key=lambda c: c["legacy_N_ns"])
        out["creep"] = {"frames": len(lc), "legacy_max_N_ns": top["legacy_N_ns"], "flat_arm_at_legacy_max_mm": top["flat_arm_mm"],
                        "flat_arm_range_mm": [min(c["flat_arm_mm"] for c in lc), max(c["flat_arm_mm"] for c in lc)],
                        "settling_max_N_ns": max(c["settling_N_ns"] for c in lc),
                        "nut_deg_range": [min(c["nut_deg"] for c in lc), max(c["nut_deg"] for c in lc)],
                        "models": sorted({str(c["model"]) for c in lc})}
    allmax = max(out["frames_max_N_ns_N"], out.get("creep", {}).get("settling_max_N_ns", 0.0))
    out["reported_max_N_ns_over_run"] = allmax
    return out


def job(a):
    return run(*a)


def main() -> None:
    from multiprocessing import Pool
    jobs = [(f, mu) for f in LOADS for mu in MUS]
    with Pool(3) as pool:          # Winder: at most 4 workers (SUP 2026-12-01 01:50)
        runs = pool.map(job, jobs)
    print("| load | mu | break | pull: legacy max N_ns (at trig) | pull: envelope max N_ns (at trig) | factor | "
          "per-pose ratio | legacy max N_st | envelope max N_st | factor | creep: legacy max N_ns (flat arm there) | "
          "creep: now | reported max N_ns over the run |\n" + "|---" * 13 + "|")
    for r in runs:
        c = r["creep"]
        print(f"| {r['F_string']:.0f} | {r['mu']} | {r['break_deg']:.4f} | {r['legacy_max_N_ns']:.1f} "
              f"({r['legacy_max_N_ns_at_trigger_deg']:.3f}) | {r['envelope_max_N_ns']:.1f} "
              f"({r['envelope_max_N_ns_at_trigger_deg']:.3f}) | {r['factor_of_maxima_N_ns']:.4f} | "
              f"{r['pose_ratio_N_ns_min_max'][0]:.4f}-{r['pose_ratio_N_ns_min_max'][1]:.4f} | "
              f"{r['legacy_max_N_st']:.1f} | {r['envelope_max_N_st']:.1f} | {r['factor_of_maxima_N_st']:.4f} | "
              f"{c['legacy_max_N_ns']:.1f} ({c['flat_arm_at_legacy_max_mm']:.3f}; range {c['flat_arm_range_mm'][0]:.3f}"
              f"-{c['flat_arm_range_mm'][1]:.3f}) | {c['settling_max_N_ns']:.1f} | {r['reported_max_N_ns_over_run']:.1f} |")
    print("\n| load | mu | break | N_st latched: legacy / reported | N_st pre-break frame max (trigger deg, from, "
          "st corner mm) | frame max / latched | largest per-pose ratio | spine frames (deg) | spine max N_st | "
          "spine max per-pose ratio |\n" + "|---" * 10 + "|")
    for r in runs:
        n = r["N_st_pre_break"]
        sp = "none" if not n["spine_frames"] else \
            f"{n['spine_frames']} ({n['spine_trigger_deg'][0]:.3f}-{n['spine_trigger_deg'][1]:.3f})"
        smx = "" if n["spine_max_N_st"] is None else f"{n['spine_max_N_st']:.1f}"
        srt = "" if n["spine_max_pose_ratio"] is None else f"{n['spine_max_pose_ratio']:.4f}"
        print(f"| {r['F_string']:.0f} | {r['mu']} | {r['break_deg']:.4f} | {n['latched_legacy_N_st']:.1f} / "
              f"{n['latched_N_st']:.1f} | {n['pre_break_frame_max_N_st']:.1f} "
              f"({n['pre_break_frame_max_at_trigger_deg']:.4f}, {n['pre_break_frame_max_from']}, "
              f"{n['pre_break_frame_max_st_corner_mm']:.3f}) | {n['frame_max_over_latched']:.4f} | "
              f"{n['pre_break_max_pose_ratio']:.4f} | {sp} | {smx} | {srt} |")
    out = {"provenance": "simulated (2D latch twin, v3 candidate, true runs); friction and springs assumed",
           "preset": PRESET, "runs": runs}
    (Path(__file__).with_name("pull_model_runmax.json")).write_text(json.dumps(out, indent=1), encoding="utf-8",
                                                                    newline="\n")


if __name__ == "__main__":
    main()
