"""FE-AUTOREF proof: adaptive refinement (fe.solve(..., adapt=True)) against hand-tuned meshes.

    python -m docs.fe.autoref.run_proof [kirsch fillet sharp cam fe1212]     -> docs/fe/autoref/results.json

Textbook cases on this PC (seconds); the two real cases on Winder (one solve at a time, cached per round), rebuilt
from the hand-tuned solves' own case JSON (line 2 of their log.txt) with every hand tube removed (refine, fields,
h_peak). FE-1212 trial 13 needs FE-1212's geometry module and STEP: until FE-1212 merges they are read from branch
run2/FE-1212 into scratch/fe1212/ (git show run2/FE-1212:docs/fe/fe1212/cam1212_geom.py, and the trial 13 STEP).
"""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

import numpy as np

from tools import fe
from tools.fe import adapt_cases, cases
from tools.fe.case import settings

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("results.json")
SPOT_R = 0.15  # mm: the value "at the same place" is the largest nodal vM within this radius in each mesh


def _load_out() -> dict:
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"format": "px2.fe_autoref_proof", "cases": {}}


def _save(out: dict) -> None:
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


def _rounds(r) -> list[dict]:
    return [{k: x[k] for k in ("round", "key", "n_nodes", "peak_vm", "peak_at", "h_at_peak", "change_pct", "total_s",
                               "solve_s", "mem_GB")} for x in r["adapt"]["rounds"]]


def _adapt_summary(r) -> dict:
    a = r["adapt"]
    return dict(status=a["status"], reason=a["reason"], final_key=a["final_key"], peak_vm=r["peak_vm"],
                peak_at=r["peak_at"], h_at_peak=r["h_at_peak"], n_nodes=r["n_nodes"], total_s=a["total_s"],
                max_mem_GB=a["max_mem_GB"], not_converged=a["not_converged"], rounds=_rounds(r))


def _spot(fld: dict, at, r=SPOT_R) -> float:
    d = np.linalg.norm(fld["nodes"] - np.asarray(at, float), axis=1)
    m = d <= r
    if not m.any():
        m = d <= d.min() + 1e-9
    return float(np.nanmax(fld["vm"][m]))


def kirsch(out):
    c, cf = cases.kirsch()
    c = {k: v for k, v in c.items() if k not in ("refine", "h_peak")}
    r = fe.solve(c, where="local", adapt=True)
    f = r.fields()
    at = np.linalg.norm(f["nodes"][:, :2] - np.array(cf["at"]), axis=1) < 1e-6
    kt = float(f["stress"][at, 0].max()) / cf["sigma"]
    hand = fe.solve(cases.kirsch()[0], where="local", quiet=True)
    out["cases"]["kirsch"] = dict(adaptive=_adapt_summary(r), kt_adaptive=kt, kt_finite_width=cf["kt_finite"],
                                  kt_err_pct=100 * (kt / cf["kt_finite"] - 1),
                                  hand=dict(key=hand["key"], peak_vm=hand["peak_vm"], n_nodes=hand["n_nodes"],
                                            total_s=hand["total_s"], mem_GB=hand["mem_GB"]),
                                  label="simulated vs closed form (Heywood finite width)")


def fillet(out):
    c, cf = adapt_cases.step_fillet()
    r = fe.solve(c, where="local", adapt=True)
    kt = r["peak_vm"] / cf["sigma"]
    # hand-tuned reference: a ball at the fillet and the built-in two-density check
    ch = dict(c, name="check_step_fillet_hand", h_peak=0.06, refine=[dict(at=[63.7, 20.2, 0.5], r=2.5, h=0.25)])
    hand = fe.solve(ch, where="local")
    out["cases"]["fillet"] = dict(adaptive=_adapt_summary(r), kt_adaptive=kt, kt_peterson=cf["kt"],
                                  kt_err_pct=100 * (kt / cf["kt"] - 1),
                                  hand=dict(key=hand["key"], peak_vm=hand["peak_vm"], peak_at=hand["peak_at"],
                                            convergence=hand["convergence"], n_nodes=hand["n_nodes"],
                                            total_s=hand["total_s"], mem_GB=hand["mem_GB"]),
                                  adaptive_vs_hand_pct=100 * (r["peak_vm"] / hand["peak_vm"] - 1),
                                  label="simulated vs Peterson curve fit (chart 3.1) and vs hand-refined mesh")


def sharp(out):
    c, _ = adapt_cases.step_sharp()
    r = fe.solve(c, where="local", adapt=True)
    out["cases"]["sharp"] = dict(adaptive=_adapt_summary(r), label="simulated: re-entrant corner, singular")


def _case_from_log(key: str) -> dict:
    lines = (settings()["cache"] / key / "log.txt").read_text(encoding="utf-8").split("\n")
    return json.loads(lines[1])


def _real(out, slot, ref_key, geometry=None, extra_spots=(), adapt_extra=None):
    c = _case_from_log(ref_key)
    # hand tubes: every refine ball, h_peak and every MathEval field whose finest size is under 0.5 mm (the tubes
    # aimed at hot spots). The ~1 mm load-zone sizing balls stay (Decision 3): the loads' and supports' selectors were
    # written against them (a support patch of FE-CAM's matches a face only on a coarse mesh, 1.5 mm off the part).
    fields = list(c.get("fields") or [])
    kept = [f for f in fields if float(f.split("+", 1)[0]) >= 0.5]
    hand_tubes = dict(refine=c.get("refine") or [], fields_removed=[f for f in fields if f not in kept],
                      fields_kept=kept, h_peak=c.get("h_peak"))
    c = {k: v for k, v in c.items() if k not in ("refine", "fields", "h_peak", "converge", "tol_pct")}
    if kept:
        c["fields"] = kept
    c["name"] = c["name"][:48] + "_adapt"
    if geometry:
        c["geometry"] = geometry
    # Winder by default; PX2_PROOF_WHERE=local on this PC with the node cap that keeps ccx near 3 GB (CLAUDE.md)
    where = os.environ.get("PX2_PROOF_WHERE", "winder")
    # PX2_PROOF_MAX_NODES: the node cap (140 000 on Winder too reproduces this PC's rounds, FE-AUTOREF rework 12-13)
    mx = int(os.environ.get("PX2_PROOF_MAX_NODES", 420_000 if where == "winder" else 140_000))
    r = fe.solve(c, where=where, adapt=dict(dict(max_nodes=mx), **(adapt_extra or {})))
    ref = fe.load(ref_key)
    fa, fr = r.fields(), ref.fields()
    spots = [("hand peak", ref["peak_at"]), ("adaptive peak", r["peak_at"])] + list(extra_spots)
    sp = []
    for name, at in spots:
        va, vr = _spot(fa, at), _spot(fr, at)
        sp.append(dict(where=name, at_B=[round(float(v), 4) for v in at], adaptive_MPa=va, hand_MPa=vr,
                       diff_pct=100 * (va / vr - 1)))
    del fa, fr
    gc.collect()
    out["cases"][slot] = dict(adaptive=_adapt_summary(r), hand=dict(key=ref_key, peak_vm=ref["peak_vm"],
                              peak_at=ref["peak_at"], convergence=ref["convergence"], n_nodes=ref["n_nodes"],
                              where=ref["where"], total_s=ref["total_s"], solve_s=ref["solve_s"], mem_GB=ref["mem_GB"],
                              hand_tubes=hand_tubes),
                              peak_diff_pct=100 * (r["peak_vm"] / ref["peak_vm"] - 1),
                              peak_moved_mm=float(np.linalg.norm(np.subtract(r["peak_at"], ref["peak_at"]))),
                              spots=sp, spot_radius_mm=SPOT_R, label="simulated")


def cam(out):
    _real(out, "fe_cam_shot_154gr_E35_p2_sized", "13c2067c4c68972d")


def fe1212(out):
    step = str((REPO / "scratch" / "fe1212" / "LeftCam_2026-12-12_trial13.step").resolve())
    _real(out, "fe1212_trial13_shot", "7d722f28235479d0",
          geometry={"py": "scratch.fe1212.cam1212_geom:build_leftcam1212_B", "args": {"step": step}},
          # 9 rounds: the sharp 270 deg edge at part (-1.45, 16.46, 0) (STEP edge 211) takes rounds 3-5 to be
          # recognised as singular, then the H1 root needs two more rounds of its own (Decision 16)
          adapt_extra=dict(max_rounds=9))


def main(argv) -> None:
    todo = argv or ["kirsch", "fillet", "sharp", "cam", "fe1212"]
    for name in todo:
        out = _load_out()
        print(f"=== {name}", flush=True)
        globals()[name](out)
        _save(out)
        gc.collect()


if __name__ == "__main__":
    main(sys.argv[1:])
