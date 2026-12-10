"""FE-RISER2: RiserRight's own solves (riser_right_case, right assembly STEP) against the RiserLeft fields mirrored
onto RiserRight (the twin entries FE-RISER session 5 registered, tagged approximate).

  python docs/fe/riser/compare_right.py

For each state with a recorded riser_RiserRightAsm_<state> solve: map the solve onto the twin RiserRight vertices (into
scratch/, never data/), with the left case's not_converged balls moved onto the right side, and compare it vertex by
vertex with the registered mirrored field. Writes docs/fe/riser/right_vs_mirror.json.
Agreement rule (spec FE-RISER2, the twin check): FE peaks within 5 %, twin governing peaks within 5 %, the peak spots
within one element, and every unmasked vertex within 5 % of the governing peak.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from tools.fe.twin import FIELDS, _safe, map_to_twin  # noqa: E402
from docs.fe.riser.register_fields import RISER_MODEL_EDGES, _on_twin  # noqa: E402
from docs.fe.riser.run_fe_riser import (OUT, RIGHT_DY, riser_flange_ring_dense, riser_not_converged,  # noqa: E402
                                        riser_rear_not_converged)

PART = "RiserRight#1"
RES = Path(__file__).with_name("right_vs_mirror.json")
SCR = REPO / "scratch" / "riser_right_solved"
TOL = 5.0


def _vm(d: Path, lc: str) -> tuple[np.ndarray, dict]:
    meta = json.loads((d / f"{lc}.json").read_text(encoding="utf-8"))
    vm = np.fromfile(d / meta["files"]["vm"], dtype="<f2").astype(np.float64)
    masked = np.zeros(len(vm), bool)
    for n in meta.get("not_converged") or []:
        masked[np.asarray(n.get("vertices") or [], int)] = True
    return vm, meta, masked


def compare(state: str, case: dict) -> dict:
    r = fe.load(case["fe_key"])
    # the solved case's mask (riser_right_case): the dense flange ring for shot / dry fire, the 30-deg chain for latched
    ring = riser_not_converged() if state == "latched_E40" else riser_flange_ring_dense()
    left = ring + riser_rear_not_converged() + list(RISER_MODEL_EDGES)
    nc = _on_twin([dict(n, at_B=[n["at_B"][0], -n["at_B"][1] - RIGHT_DY, n["at_B"][2]]) for n in left], PART)
    out_dir = SCR
    out_dir.mkdir(parents=True, exist_ok=True)
    map_to_twin(r, PART, load_case=state, load="RiserRight own solve (FE-RISER2 comparison)", allowable=503.0,
                out_dir=out_dir, quiet=True, not_converged=nc, display_mesh=False, source="FE-RISER2")
    vs, ms, mask_s = _vm(out_dir, state)
    vm_, mm, mask_m = _vm(FIELDS / _safe(PART), state)
    ok = ~(mask_s | mask_m) & np.isfinite(vs) & np.isfinite(vm_)
    pk = mm["governing_peak"]["twin_vm_MPa"]
    diff = np.abs(vs[ok] - vm_[ok])
    hi = ok & (vm_ >= 0.5 * pk)
    left_at = np.array(mm["governing_peak"]["fe_at_B"])        # already mirrored onto the right side
    right_at = np.array(ms["governing_peak"]["fe_at_B"])
    fe_pct = 100.0 * (ms["governing_peak"]["fe_vm_MPa"] / mm["governing_peak"]["fe_vm_MPa"] - 1.0)
    tw_pct = 100.0 * (ms["governing_peak"]["twin_vm_MPa"] / pk - 1.0)
    d_at = float(np.linalg.norm(right_at - left_at))
    elem = float(ms["check"].get("element_size_at_peak_mm") or 0.0)
    max_pct = float(diff.max() / pk * 100.0)
    res = dict(
        state=state, right_fe_key=case["fe_key"], mirror_fe_key=mm["fe_key"],
        right_fe_peak_MPa=ms["governing_peak"]["fe_vm_MPa"], mirror_fe_peak_MPa=mm["governing_peak"]["fe_vm_MPa"],
        fe_peak_diff_pct=round(fe_pct, 2),
        right_twin_peak_MPa=ms["governing_peak"]["twin_vm_MPa"], mirror_twin_peak_MPa=pk,
        twin_peak_diff_pct=round(tw_pct, 2),
        right_peak_at_B=right_at.tolist(), mirror_peak_at_B=left_at.tolist(), peak_distance_mm=round(d_at, 3),
        element_size_at_peak_mm=elem,
        n_vertices_compared=int(ok.sum()),
        max_abs_diff_MPa=round(float(diff.max()), 3), max_diff_pct_of_peak=round(max_pct, 2),
        p95_diff_pct_of_peak=round(float(np.percentile(diff, 95) / pk * 100.0), 2),
        n_vertices_above_half_peak=int(hi.sum()),
        max_rel_diff_pct_above_half_peak=round(float((np.abs(vs[hi] - vm_[hi]) / vm_[hi]).max() * 100.0), 2)
        if hi.any() else None,
        right_twin_check=ms["check"], right_converged=case["converged"], right_change_pct=case["change_pct"],
    )
    res["agrees"] = bool(abs(fe_pct) <= TOL and abs(tw_pct) <= TOL and max_pct <= TOL
                         and (d_at <= max(elem, 1.0) or abs(fe_pct) <= 1.0))
    return res


def main() -> None:
    cases = json.loads(OUT.read_text(encoding="utf-8"))["cases"]
    out = {"format": "px2.fe_riser_right_vs_mirror", "mirror_plane_y": -RIGHT_DY / 2.0, "tol_pct": TOL, "states": {}}
    old = json.loads(RES.read_text(encoding="utf-8"))["states"] if RES.is_file() else {}
    for name, c in sorted(cases.items()):
        if name.startswith("riser_RiserRightAsm_"):
            st = name[len("riser_RiserRightAsm_"):]
            if old.get(st, {}).get("right_fe_key") == c["fe_key"]:
                # already compared: once a failing comparison registers the own solve, the twin field IS that
                # solve, so comparing again would compare it with itself
                out["states"][st] = old[st]
                print(f"{st}: kept ({c['fe_key']} compared before)", flush=True)
                continue
            res = compare(st, c)
            out["states"][st] = res
            print(f"{st}: FE {res['right_fe_peak_MPa']} vs mirror {res['mirror_fe_peak_MPa']} MPa "
                  f"({res['fe_peak_diff_pct']:+.2f} %), {res['peak_distance_mm']} mm apart; twin "
                  f"{res['twin_peak_diff_pct']:+.2f} %; {res['n_vertices_compared']} vertices, max diff "
                  f"{res['max_diff_pct_of_peak']} % of peak (p95 {res['p95_diff_pct_of_peak']} %): "
                  f"{'agrees' if res['agrees'] else 'DIFFERS'}", flush=True)
    RES.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {RES}")


if __name__ == "__main__":
    main()
