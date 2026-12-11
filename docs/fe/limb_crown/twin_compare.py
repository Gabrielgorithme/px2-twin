"""LIMB-CROWN: draw force, stored energy and bolt speed before / after the crown change (simulated).

The twin's own build (run_build('p2_sized')) clamps the limb rigidly at B and never sees the crown, so its numbers
cannot move with a crown change by construction. The crown's effect is measured with draw_force's two-support root
option (RootOption, STR-10/STR-08: limb on the rear holder and the crown, elastic, with the CAD tip grip), run on
p2_sized with (1) today's CAD crown (R 40 + Fillet2 blends, LIMB-ROOT's sampled face) and (2) each candidate crown.
The difference is applied to the twin's numbers; bolt speed scales as sqrt(stored energy) (same efficiency, `assumed`).
Run: python docs/fe/limb_crown/twin_compare.py [geo ...]  -> docs/fe/limb_crown/twin_compare.json"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_root"))
sys.path.insert(0, str(HERE))

from px2_twin.sims.draw_force.root import RootGeometry, RootOption, TipGrip  # noqa: E402

_PROF = {}


def _profile(name):
    if name not in _PROF:
        import root2d
        _PROF[name] = root2d.root_geometry(name)
    return _PROF[name]


@dataclass(frozen=True)
class ProfileGeometry(RootGeometry):
    """RootGeometry with the crown replaced by a sampled / arc profile (root2d.root_geometry(prof))."""
    prof: str = "cad"

    def crown_n(self, s):
        p = _profile(self.prof)
        s = np.asarray(s, dtype=float)
        n, dn = p.crown_n(s)
        e0, e1 = p.crown_edge_s
        out = (s < e0) | (s > e1)
        n = np.where(out, -np.inf, n)
        dn = np.where(out, 0.0, dn)
        return n, dn

    def crown_face_s(self):
        return _profile(self.prof).crown_edge_s


def run(prof):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.twin.build import _v, build_design, cam_polylines, load_definition, string_seats
    defn = load_definition("p2_sized")
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    g = None
    if prof != "rigid":
        p = _profile(prof)
        g = ProfileGeometry(prof=prof, crown_edge_s=tuple(p.crown_edge_s))
    seats = string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}
    root = RootOption(geometry=g) if g is not None else None
    out, checks, probes, ex = SIM._solve(design, cad, probe_string_xs=[float(_v(defn, "latched_x_B"))],
                                         length_kink_y=float(_v(defn, "length_kink_y")), root=root,
                                         tip=TipGrip() if root else None, cam_polylines=cam_polylines(defn, design),
                                         **seat_kw)
    if root is None:
        pr = probes[0].model_dump() if hasattr(probes[0], "model_dump") else dict(probes[0])
        return dict(prof="rigid", peak_hook_N=out.peak_hook_N, stored_energy_J=out.stored_energy_J,
                    peak_strain_pct=out.peak_strain_pct, latched_hook_N=pr.get("hook_N"))
    full = ex["points"][-1]
    pr = probes[0].model_dump() if hasattr(probes[0], "model_dump") else dict(probes[0])
    return dict(prof=prof, peak_hook_N=out.peak_hook_N, stored_energy_J=out.stored_energy_J,
                peak_strain_pct=out.peak_strain_pct, latched_hook_N=pr.get("hook_N"),
                crown_R_N_per_limb=full.get("crown_R_N_per_limb"), rear_R_N_per_limb=full.get("rear_R_N_per_limb"),
                brace_crown_N=ex["points"][0].get("crown_R_N_per_limb") if ex.get("points") else None)


def main(profs):
    from px2_twin.twin.build import run_build
    tw = run_build("p2_sized").model_dump(mode="json")
    df, sd = tw["sims"]["draw_force"], tw["sims"]["shot_dynamics"]
    base = dict(peak_hook_N=df.get("peak_hook_N"), stored_energy_J=df.get("stored_energy_J"),
                speeds={str(r["bolt_gr"]): {k: r[k] for k in r if "speed" in k or k.startswith("v_")} for r in sd["rows"]})
    res = dict(twin_rigid_clamp=base, runs={})
    for pf in profs:
        r = run(pf)
        res["runs"][pf] = r
        print(pf, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    ref = res["runs"].get("cad")
    if ref:
        for pf, r in res["runs"].items():
            fe = r["stored_energy_J"] / ref["stored_energy_J"]
            r["d_peak_hook_pct"] = (r["peak_hook_N"] / ref["peak_hook_N"] - 1) * 100
            r["d_energy_pct"] = (fe - 1) * 100
            r["d_speed_pct"] = (math.sqrt(fe) - 1) * 100
    (HERE / "twin_compare.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:] or ["rigid", "cad", "b_R150"])
