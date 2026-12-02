"""TRIG-12 rework (audits TRIG-12.1 F3 and TRIG-12.2 F1): every R9 figure on file restated with the forces the twin
now reports.

No solve: reads pull_model_cases.json (v3 candidate, latched pose, trigger 0) and pull_model_runmax.json (v3
candidate, whole true runs). The R9 figures on file were computed from the legacy evaluator's N_ns / N_st (string arm
8.5, nut-sear friction in the settling sense), the twin's reported forces before TRIG-12. The forces now reported are
the envelope of each held pose (sim.force_envelope): the largest over the four friction senses and over the pull
models while the simulated string seat is not the CAD's. Each figure is restated as

    figure x (force the twin now reports, on the figure's own basis) / (force the figure was computed from)

linear for forces, bearing, bond stress and bending, square root for Hertz. Bases:
- a mu value: the latched pose at that load and mu; the force used is the legacy latched force (on the code as merged
  when the figure was made; the ratio envelope / legacy is taken on today's code, so the TRIG-11 change cancels);
- "worst": the worst latched ratio over mu at that load (figures that are worst cases over mu);
- ("run", mu, N used): the figure was computed from the largest N_ns of a whole run (TRIG-03: the frames' N_ns_N
  over the latch taking the load, the latched pose and every pull pose), with the value N used. Factor = (largest
  N_ns the run now reports, today's code: pull_model_runmax.json "reported_max_N_ns_over_run") / N used. Not the
  latched ratio: the N used (956.0 / 823.8 N) is the creep transient of the flat formula, whose arm (string height
  above the nut pivot) is 8.807 mm when the latch first takes the load and 8.500 once the simulated string has slid
  down the v3 nut's sloped face. The CAD
  groove's arcs are concentric, so its arm is 9.0831 wherever the string sits; with it the creep frames read 979.0 N
  and the run's largest is the pull pose near 3 deg (983.8 N at 600 N, mu 0.30). Applying 1.0686 to 956.0 would
  count the arm twice. The latched ratio is printed beside it.

The figures themselves are hand calcs (`assumed` constants on `simulated` loads) owned by TRIG-02 / TRIG-03 / TRIG-09;
nothing is recomputed here but the load. Designs:
- "v3 merged": the trigger v3 candidate on main (docs/trigger_v2/02_profiles.md, 05_review.md);
- "TRIG-03 A2": TRIG-03's second submission, set aside by audit TRIG-03.2 (figures from that report and audit);
- "TRIG-03 A4": TRIG-03's third submission, in audit (branch task/TRIG-03, commit 3d28fca, ops/reports/TRIG-03.md).

    python docs/trigger_v3/pull_model_r9.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

V3 = "v3 merged"
A2 = "TRIG-03 A2 (set aside, audit TRIG-03.2)"
A4 = "TRIG-03 A4 (in audit, task/TRIG-03 3d28fca)"
T3R = "ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca)"
RUN600 = ("run", 0.30, 956.0)     # TRIG-03: "N_ns max 823.8 / 956.0 N (517 / 600 N, mu 0.30)", pre-TRIG-11 legacy
RUN517 = ("run", 0.30, 823.8)
# 05_review.md B2: "172 N on the spine at mu 0.30" (handcalc_review.py: the largest frame N_st_N on the trigger_pull
# frames whose sear-trigger contact is within 0.05 mm of a corner); its 600 N figure is the same N x 600/517.
SPINE517 = ("spine", 0.30, 172.0)
SPINE600 = ("spine", 0.30, 172.0 * 600.0 / 517.0)
SUT2, FAT = 1000.0, 764.0         # TRIG-03 A4's stated allowables for the hardened insert (Sut/2; Goodman R 0, 517 N)

# (design, rule, item, value on file, unit, limit, driving force, law, load N, basis, source)
FIGURES = [
    # --- v3 merged (02_profiles / 05_review) ---
    (V3, "R9a", "nose dowel on nut blade, flat land, Hertz", 1879.0, "MPa", 3000.0, "N_ns", "sqrt", 600.0, 0.30,
     "02_profiles.md R9a (designer), review agrees"),
    (V3, "R9a", "nose dowel on nut blade, axis tilt 2-5.6 mrad (upper end)", 4000.0, "MPa", 3000.0, "N_ns", "sqrt",
     600.0, "worst", "05_review.md R9a (handcalc_review.py misalignment)"),
    (V3, "R9a", "tail dowel on trigger blade, flat land, Hertz", 1363.0, "MPa", 3000.0, "N_st", "sqrt", 600.0, "worst",
     "D13 (00_constraints.md), review agrees"),
    (V3, "R9a", "tail dowel on trigger blade, axis tilt (upper end)", 3440.0, "MPa", 3000.0, "N_st", "sqrt", 600.0,
     "worst", "05_review.md R9a"),
    (V3, "R9a", "tail dowel on the R0.1 blade spine, 517 N", 3725.0, "MPa", 3000.0, "N_st", "sqrt", 517.0, SPINE517,
     "05_review.md B2 (N_st on the spine at mu 0.30)"),
    (V3, "R9a", "tail dowel on the R0.1 blade spine, 600 N", 4013.0, "MPa", 3000.0, "N_st", "sqrt", 600.0, SPINE600,
     "05_review.md B2"),
    (V3, "R9b", "7075 under the nut blade", 103.0, "MPa", 250.0, "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9b; 05_review.md R9b agrees"),
    (V3, "R9b", "nut blade pocket, square end wall, all the drag", 67.0, "MPa", 250.0, "N_ns", "lin", 600.0, 0.30,
     "02_profiles.md R9c line (277 N at mu 0.30)"),
    (V3, "R9b", "7075 under the trigger blade", 37.0, "MPa", 250.0, "N_st", "lin", 600.0, "worst", "02_profiles.md R9b"),
    (V3, "R9b", "sear cheek holes (nose dowel)", 88.0, "MPa", 250.0, "N_ns", "lin", 600.0, "worst", "02_profiles.md R9b"),
    (V3, "R9b", "tail dowel seat", 15.0, "MPa", 250.0, "N_st", "lin", 600.0, "worst", "02_profiles.md R9b"),
    (V3, "R9c", "nut blade bond alone at release, open outboard end (B3)", 13.8, "MPa", 10.0, "N_ns", "lin", 600.0,
     0.30, "05_review.md B3 (0.30 x 922.7 / 20.1 mm2)"),
    (V3, "R9c", "trigger blade bond", 4.5, "MPa", 10.0, "N_st", "lin", 600.0, "worst", "05_review.md R9c"),
    (V3, "R9d", "sear cheeks, root bending", 154.0, "MPa", 503.0 / 2.0, "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9d (review: 149)"),
    (V3, "R9d", "sear centre-plate tail, root bending", 72.0, "MPa", 503.0 / 2.0, "N_st", "lin", 600.0, "worst",
     "02_profiles.md R9d (review: 65)"),
    (V3, "R9d", "trigger hook, root bending", 44.0, "MPa", 503.0 / 2.0, "N_st", "lin", 600.0, "worst",
     "02_profiles.md R9d"),
    (V3, "R9d", "nut catch, root bending", 84.0, "MPa", 503.0 / 2.0, "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9d"),
    (V3, "R9d", "sear lock pin (hardened), shear", 215.0, "MPa", None, "N_ns", "lin", 600.0, "worst",
     "05_review.md R9d (no limit in R9d: hardened pin)"),
    (V3, "R9d", "nose cross-dowel bending (hardened)", 305.0, "MPa", None, "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9d (no limit in R9d: hardened)"),
    # --- TRIG-03 A2: second submission and audit TRIG-03.2 ---
    (A2, "R9b", "7075 under the nut blade, latched contact", 69.0, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600,
     "TRIG-03 submission 2 (task/TRIG-03: ops/reports/_archive/TRIG-03.submission2.md)"),
    (A2, "R9b", "7075 under the nut blade tip, end of the release slide", 181.3, "MPa", 250.0, "N_ns", "lin", 600.0,
     RUN600, "TRIG-03 submission 2"),
    (A2, "R9b", "shoulder flat, all the drag, h 0.33, build-spec breaks <= 0.07", 188.9, "MPa", 250.0, "N_ns", "lin",
     600.0, RUN600, "TRIG-03 submission 2"),
    (A2, "R9b", "shoulder flat, all the drag, h 0.35, brief's 0.1 breaks", 290.0, "MPa", 250.0, "N_ns", "lin", 600.0,
     RUN600, "audit TRIG-03.2 F3"),
    (A2, "R9b", "shoulder flat, all the drag, h 0.33, brief's 0.1 breaks", 334.0, "MPa", 250.0, "N_ns", "lin", 600.0,
     RUN600, "audit TRIG-03.2 F3"),
    (A2, "R9b", "shoulder flat, all the drag, h 0.30, D12 0.10 breaks", 435.0, "MPa", 250.0, "N_ns", "lin", 600.0,
     RUN600, "audit TRIG-03.2 F3"),
    (A2, "R9c", "bond alone, nominal footprint 4.645 x 6.6, 600 N", 9.35, "MPa", 10.0, "N_ns", "lin", 600.0, RUN600,
     "TRIG-03 submission 2"),
    (A2, "R9c", "bond alone, nominal footprint, 517 N", 8.06, "MPa", 10.0, "N_ns", "lin", 517.0, RUN517,
     "TRIG-03 submission 2"),
    (A2, "R9c", "bond alone, generated flat floors 4.385 x 6.6, 600 N", 9.91, "MPa", 10.0, "N_ns", "lin", 600.0,
     RUN600, "audit TRIG-03.2 F4"),
    (A2, "R9c", "bond alone, nominal length x 6.4 (brief's stoned edges), 600 N", 10.22, "MPa", 10.0, "N_ns", "lin",
     600.0, RUN600, "audit TRIG-03.2 F4"),
    (A2, "R9c", "bond with the walls, gaps 0-0.05, 600 N", 8.65, "MPa", 10.0, "N_ns", "lin", 600.0, RUN600,
     "TRIG-03 submission 2"),
    # --- TRIG-03 A4: third submission, in audit ---
    (A4, "R9c", "bond alone, generated floors 4.615 x 6.6, 600 N", 9.42, "MPa", 10.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9c", "bond alone, generated floors 4.615 x 6.5, 600 N", 9.56, "MPa", 10.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9c", "bond alone, generated floors 4.615 x 6.4, 600 N", 9.71, "MPa", 10.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9c", "bond alone, generated floors 4.615 x 6.4, 517 N", 8.37, "MPa", 10.0, "N_ns", "lin", 517.0, RUN517, T3R),
    (A4, "R9b", "shoulder flat, all the drag, h 0.31 (stacked low)", 206.9, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600,
     T3R),
    (A4, "R9b", "shoulder flat, all the drag, h 0.35", 173.8, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9b", "inboard end wall, all the drag", 57.9, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9b", "7075 under the latched contact", 103.6, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "R9b", "7075 under the tip, end of the release slide", 181.3, "MPa", 250.0, "N_ns", "lin", 600.0, RUN600, T3R),
    (A4, "insert", "tip-root peak, sharp-notch bound Kt 12.8, 600 N (static, Sut/2)", 533.0, "MPa", SUT2, "N_ns", "lin",
     600.0, RUN600, T3R + "; allowables are TRIG-03's (assumed)"),
    (A4, "insert", "tip-root peak, sharp-notch bound, 517 N (fatigue, R 0)", 459.0, "MPa", FAT, "N_ns", "lin", 517.0,
     RUN517, T3R),
    (A4, "insert", "unnotched bending, largest on the path, 600 N (static)", 751.0, "MPa", SUT2, "N_ns", "lin", 600.0,
     RUN600, T3R),
    (A4, "insert", "unnotched bending, largest on the path, 517 N (fatigue)", 647.0, "MPa", FAT, "N_ns", "lin", 517.0,
     RUN517, T3R),
]


def main() -> None:
    runs = [r for r in json.loads((HERE / "pull_model_cases.json").read_text())["runs"]
            if r["preset"] == "trigger_v3_candidate" and r["string_mode"] == "contact"]
    runmax = {(r["F_string"], r["mu"]): r for r in json.loads((HERE / "pull_model_runmax.json").read_text())["runs"]}
    forces = {}
    for r in runs:
        key = (r["F_string"], r["mu"])
        lm, env, sens = r["latched_models"], r["latched_envelope"], r["latched_senses"]
        forces[key] = {"legacy": {q: lm["legacy"][q] for q in ("N_ns", "N_st")},
                       "pull_contact": {q: lm["statics"][q] for q in ("N_ns", "N_st")},
                       "pull_cad_arm": {q: lm["statics_cad_seat"][q] for q in ("N_ns", "N_st")},
                       "rest_cad_arm": {q: sens["(-1,+1)"]["statics_cad_seat"][q] for q in ("N_ns", "N_st")},
                       "envelope": {q: env[q] for q in ("N_ns", "N_st")},
                       "envelope_from": {q: env[q + "_from"] for q in ("N_ns", "N_st")}}
    print("| load | mu | N_ns: legacy / pull, contact arm / pull, CAD arm / rest, CAD arm / **envelope** | "
          "N_st: legacy / pull contact / pull CAD / rest CAD / **envelope** | factor N_ns | factor N_st |\n|---|---|---|---|---|---|")
    for (f, mu), v in sorted(forces.items()):
        fn = v["envelope"]["N_ns"] / v["legacy"]["N_ns"]
        fs = v["envelope"]["N_st"] / v["legacy"]["N_st"]
        v["factor"] = {"N_ns": fn, "N_st": fs}
        a = " / ".join(f"{v[k]['N_ns']:.1f}" for k in ("legacy", "pull_contact", "pull_cad_arm", "rest_cad_arm"))
        b = " / ".join(f"{v[k]['N_st']:.1f}" for k in ("legacy", "pull_contact", "pull_cad_arm", "rest_cad_arm"))
        print(f"| {f:.0f} | {mu} | {a} / **{v['envelope']['N_ns']:.1f}** | {b} / **{v['envelope']['N_st']:.1f}** | "
              f"{fn:.4f} | {fs:.4f} |")
    worst = {}
    for f in (517.0, 600.0):
        for q in ("N_ns", "N_st"):
            leg = max(v["legacy"][q] for (ff, mu), v in forces.items() if ff == f)
            env = max(v["envelope"][q] for (ff, mu), v in forces.items() if ff == f)
            worst[(f, q)] = env / leg
    print("\nworst-over-mu latched factors:", {f"{k[0]:.0f} {k[1]}": round(v, 4) for k, v in worst.items()})
    frame_st_top, latched_st_leg, worst_frame_st = {}, {}, {}
    for f in (517.0, 600.0):
        frame_st_top[f] = max(r["N_st_pre_break"]["pre_break_frame_max_N_st"] for (ff, mu), r in runmax.items()
                              if ff == f)
        latched_st_leg[f] = max(v["legacy"]["N_st"] for (ff, mu), v in forces.items() if ff == f)
        worst_frame_st[f] = frame_st_top[f] / latched_st_leg[f]
    print("worst-over-mu N_st on the pre-break frame maximum:",
          {f"{f:.0f}": f"{frame_st_top[f]:.1f} / {latched_st_leg[f]:.1f} = {worst_frame_st[f]:.4f}" for f in frame_st_top})
    print("\n| load | mu | N_st latched: legacy / reported | N_st pre-break frame max (trigger deg; from; st corner mm) | "
          "frame max / latched reported | spine frames (deg) | spine max: reported / legacy | largest per-pose ratio |"
          "\n|---|---|---|---|---|---|---|---|")
    for (f, mu), r in sorted(runmax.items()):
        n = r["N_st_pre_break"]
        print(f"| {f:.0f} | {mu} | {n['latched_legacy_N_st']:.1f} / {n['latched_N_st']:.1f} | "
              f"**{n['pre_break_frame_max_N_st']:.1f}** ({n['pre_break_frame_max_at_trigger_deg']:.4f}; "
              f"{n['pre_break_frame_max_from']}; {n['pre_break_frame_max_st_corner_mm']:.3f}) | "
              f"{n['frame_max_over_latched']:.4f} | {n['spine_frames']} ({n['spine_trigger_deg'][0]:.3f}-"
              f"{n['spine_trigger_deg'][1]:.3f}) | {n['spine_max_N_st']:.1f} / {n['spine_max_legacy_N_st']:.1f} | "
              f"{n['pre_break_max_pose_ratio']:.4f} |")
    print("\n| load | mu | creep: legacy max N_ns (flat arm there) | creep: now | pull poses: legacy max | pull poses: "
          "envelope max | reported max over the run |\n|---|---|---|---|---|---|---|")
    for (f, mu), r in sorted(runmax.items()):
        c = r["creep"]
        print(f"| {f:.0f} | {mu} | {c['legacy_max_N_ns']:.1f} ({c['flat_arm_at_legacy_max_mm']:.3f}) | "
              f"{c['settling_max_N_ns']:.1f} | {r['legacy_max_N_ns']:.1f} | {r['envelope_max_N_ns']:.1f} | "
              f"**{r['reported_max_N_ns_over_run']:.1f}** |")

    rows = []
    print("\n| design | rule | item | on file | basis | factor | restated | limit | verdict | source |"
          "\n|---|---|---|---|---|---|---|---|---|---|")
    for design, rule, item, val, unit, lim, q, law, f, basis, src in FIGURES:
        if basis == "worst" and q == "N_st":
            # audit TRIG-12.3 F1: N_st grows toward the break on the easing-off sense, so a worst-case N_st figure is
            # restated on the largest N_st any held frame reports (pre-break poses, all mu), not the latched one
            k = worst_frame_st[f]
            btxt = (f"N_st {f:.0f} N, worst over mu: pre-break frame max {frame_st_top[f]:.1f} / legacy latched "
                    f"{latched_st_leg[f]:.1f} (latched-only ratio {worst[(f, q)]:.4f}, not applied)")
        elif basis == "worst":
            k, btxt = worst[(f, q)], f"{q} {f:.0f} N, worst over mu, latched"
        elif isinstance(basis, tuple) and basis[0] == "spine":
            # audit TRIG-12.3 F1: B2's figure is a pre-break figure (frames on the spine). Three readings of
            # "the force the twin now reports on those frames"; the largest is applied (nothing may get easier)
            _, mu, used = basis
            ns = runmax[(f, mu)]["N_st_pre_break"]
            cand = {"direct": ns["spine_max_N_st"] / used,
                    "ratio of maxima": ns["spine_max_N_st"] / ns["spine_max_legacy_N_st"],
                    "per-pose": ns["spine_max_pose_ratio"]}
            pick = max(cand, key=cand.get)
            k = cand[pick]
            btxt = (f"N_st {f:.0f} N mu {mu}, {ns['spine_frames']} spine frames "
                    f"{ns['spine_trigger_deg'][0]:.3f}-{ns['spine_trigger_deg'][1]:.3f} deg: direct "
                    f"{ns['spine_max_N_st']:.1f} / {used:.1f} used = {cand['direct']:.4f}; ratio of maxima "
                    f"{ns['spine_max_N_st']:.1f} / {ns['spine_max_legacy_N_st']:.1f} = {cand['ratio of maxima']:.4f}; "
                    f"largest per-pose ratio {cand['per-pose']:.4f}; applied: {pick}")
        elif isinstance(basis, tuple):
            _, mu, used = basis
            assert q == "N_ns"                  # the run figures on file are all nut-sear
            top = runmax[(f, mu)]["reported_max_N_ns_over_run"]
            k = top / used
            btxt = (f"{q} {f:.0f} N mu {mu}: run max {top:.1f} / {used:g} used (latched ratio "
                    f"{forces[(f, mu)]['factor'][q]:.4f}, not applied)")
        else:
            k, btxt = forces[(f, basis)]["factor"][q], f"{q} {f:.0f} N mu {basis}, latched"
        new = val * (math.sqrt(k) if law == "sqrt" else k)
        if law == "sqrt":
            btxt += " (sqrt)"
        if lim is None:
            verdict = "no limit in R9"
        else:
            now_ok, was_ok = new <= lim, val <= lim
            verdict = "PASS" if now_ok else "FAIL"
            if not was_ok:
                verdict += " (was FAIL)"
            elif not now_ok:
                verdict += " (FLIP: was PASS)"
        rows.append({"design": design, "rule": rule, "item": item, "on_file": val, "unit": unit, "basis": btxt,
                     "factor": round(k, 4), "restated": round(new, 3), "limit": lim, "verdict": verdict,
                     "flip": (lim is not None and (new <= lim) != (val <= lim)), "source": src})
        print(f"| {design} | {rule} | {item} | {val:g} | {btxt} | {k:.4f} | **{new:.4g}** | "
              f"{'' if lim is None else f'{lim:g}'} | {verdict} | {src} |")
    flips = [r for r in rows if r["flip"]]
    print(f"\nverdict flips: {len(flips)}")
    for r in flips:
        print(f"  {r['design']} {r['rule']} {r['item']}: {r['on_file']:g} -> {r['restated']:.3f} against {r['limit']:g}")
    out = {"provenance": "forces simulated (2D latch twin, v3 candidate: latched pose and whole true runs); figures on "
                         "file are hand calcs with assumed constants; restated = on file x force factor",
           "forces": {f"{f:.0f}_{mu}": v for (f, mu), v in forces.items()},
           "worst_over_mu_factor": {f"{k[0]:.0f}_{k[1]}": v for k, v in worst.items()},
           "run_max": {f"{f:.0f}_{mu}": {**{k: r[k] for k in ("legacy_max_N_ns", "envelope_max_N_ns",
                                                              "factor_of_maxima_N_ns", "legacy_max_N_st",
                                                              "envelope_max_N_st", "factor_of_maxima_N_st",
                                                              "reported_max_N_ns_over_run")}, "creep": r["creep"]}
                       for (f, mu), r in runmax.items()},
           "N_st_pre_break": {f"{f:.0f}_{mu}": {k: v for k, v in r["N_st_pre_break"].items() if k != "frames"}
                              for (f, mu), r in runmax.items()},
           "worst_over_mu_N_st_frame_factor": {f"{f:.0f}": worst_frame_st[f] for f in worst_frame_st},
           "rows": rows, "flips": [f"{r['design']} | {r['rule']} | {r['item']}" for r in flips]}
    (HERE / "pull_model_r9.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")  # LF


if __name__ == "__main__":
    main()
