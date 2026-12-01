"""TRIG-14: the latch run where the nut really turns about the CAD bore (B z 16.0), against the simulator's z 17.0.

Designs (each a profile spec written to a temp file + a preset copy; nothing committed under data/):

  asbuilt16  CAD outlines (2026-12-01_asbuilt.json via asbuilt_geometry): NutV2-1 (band 1.5..3.4, the +-3.4 face),
             Sear-1 (band 0.8..5.25, the +-5.25 face), TriggerLeft-1 (band chosen by `trig_y`, default 3.0 = the y 0
             face with the spot-face notch closed). CAD pivots: nut bore B(-185.9867, 16.0), sear and trigger CAD
             pivots. Polygon contacts (the CAD parts have no generator features).
  asbuilt17  the same outlines, where the CAD has them in B; the nut turns about B(-185.9867, 17.0) (bore moved).
  legacy17   preset asbuilt_2026_12_01 as it is: the simulator's legacy polygons about z 17.0 (comparison only).
  v3a16      preset trigger_v3_candidate as committed: simulator nut base moved to z 16.0 + v3 features about 16.0.
  v3b16      v3 regenerated with nut_base "cad_nutv2" about the CAD bore B(-185.9867, 16.0).
  v3c17      v3 regenerated with nut_base "cad_nutv2" about B(-185.9867, 17.0) (bore moved; the sear layout, which
             derive() places from the nut pivot, moves with it).

Load: the string force is replaced in the draw_force output handed to latch_contact (517 = the preset's own value,
or 600 N overload). Nothing in sim.py, a check, a threshold or a preset is changed.
"""
from __future__ import annotations

import copy
import json
import math
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

CAD_BORE_16 = (-185.9867, 16.0)
BORE_17 = (-185.9867, 17.0)
KEYS = ("latch_capture", "latch_release", "latch_interference", "latch_push_angle", "latch_trigger_pull",
        "latch_self_hold", "latch_corner_contact", "latch_hold_angle", "latch_nut_sear_stress")
TMP = Path(tempfile.mkdtemp(prefix="trig14_"))
V3_SPEC = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text())


def _rel(pts, piv):
    a = np.asarray(pts, float) - np.asarray(piv, float)
    return [[round(float(x), 6), round(float(z), 6)] for x, z in a]


def asbuilt_spec(nut_pivot, trig_y=3.0, sear_y=3.0, nut_y=2.5, chord=0.002, trig_outline="outer"):
    """Profile spec of the CAD parts, outlines kept where the CAD has them in B, nut relative to nut_pivot."""
    from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
    P = load_asbuilt()
    n, s, t = P["NutV2-1"], P["Sear-1"], P["TriggerLeft-1"]
    sn, ss, st = n.section(nut_y), s.section(sear_y), t.section(trig_y)
    t_loop = st.outer if trig_outline == "outer" else st.bracket_outer
    sp, tp = tuple(s.pivot_B), tuple(t.pivot_B)
    from px2_twin.sims.latch_contact.sim import _ensure_ccw
    return {
        "note": f"TRIG-14 as-built: CAD outlines (nut y {nut_y}, sear y {sear_y}, trigger y {trig_y} {trig_outline}), chord {chord}",
        "pivots_B": {"nut": list(nut_pivot), "sear": list(sp), "trigger": list(tp)},
        "profiles_rel_B": {
            "nut": _ensure_ccw(_rel(sn.outer.points(chord), nut_pivot)).tolist(),
            "sear": _ensure_ccw(_rel(ss.outer.points(chord), sp)).tolist(),
            "trigger": _ensure_ccw(_rel(t_loop.points(chord), tp)).tolist(),
        },
        "sections": {"nut": [sn.band_key, sn.exact], "sear": [ss.band_key, ss.exact], "trigger": [st.band_key, st.exact, trig_outline]},
    }


def nutv2_outline_B():
    """CAD NutV2-1 outline, face y +3.4 (band 1.5..3.4, no slot), frame B, from the merged CAD-02 snapshot via TRIG-16's
    reader. Passed to the v3 generator as nut_base_outline_B (px2_twin modules do not import the reader)."""
    from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
    pts = load_asbuilt()["NutV2-1"].section(2.5).outer.points(0.001)
    return [[float(x), float(z)] for x, z in pts]


def v3_spec(variant, dev=None):
    """v3 spec for one variant ('a16', 'b16', 'c17') and one as-built deviation dict (gate3 format)."""
    from px2_twin.sims.latch_contact import trigger_v3 as G
    params = dict(V3_SPEC["parameters"])
    if variant == "b16":
        params.update(nut_base="cad_nutv2", nut_base_outline_B=nutv2_outline_B(), nut_pivot_B=list(CAD_BORE_16))
    elif variant == "c17":
        params.update(nut_base="cad_nutv2", nut_base_outline_B=nutv2_outline_B(), nut_pivot_B=list(BORE_17))
    elif variant != "a16":
        raise ValueError(variant)
    dev = dev or {}
    params.update({k: v for k, v in dev.items() if not k.startswith("_")})
    if variant == "a16" and not dev:
        spec = copy.deepcopy(V3_SPEC)
    else:
        spec = {"generator": V3_SPEC["generator"], "note": V3_SPEC["note"], **G.generate(params), "parameters": params}
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    nut_piv = (params.get("nut_pivot_B", [-185.99, 16.0])[0] + piv["nut"][0],
               params.get("nut_pivot_B", [-185.99, 16.0])[1] + piv["nut"][1])
    return spec, nut_piv


def design_for(name, mu, spec=None, nut_pivot=None, step_div=1.0):
    from px2_twin.core.engine import load_preset
    base = load_preset("asbuilt_2026_12_01" if name.startswith(("asbuilt", "legacy")) else "trigger_v3_candidate")
    d = base.model_copy(deep=True)
    if spec is not None:
        p = TMP / f"{name}_{abs(hash(json.dumps(spec, sort_keys=True)))}.json"
        p.write_text(json.dumps(spec))
        d.latch.profile_spec_file = str(p)
        d.latch.nut_pivot_B = tuple(nut_pivot)
    d.latch.mu = mu
    d.solver.latch_convergence_check = False
    d.solver.latch_travel_step_mm = d.solver.latch_travel_step_mm / step_div
    d.solver.latch_trigger_step_deg = d.solver.latch_trigger_step_deg / step_div
    return d


_ENG = None


def run_design(d, force_N=None):
    """Run latch_contact on design d; force_N replaces the string force handed down by draw_force."""
    global _ENG
    from px2_twin.core.engine import TwinEngine
    from px2_twin.sims.latch_contact import sim as LS
    if _ENG is None:
        _ENG = TwinEngine()
    orig = LS.LatchContactSim.run
    seen = {}

    def run(self, design, cad, upstream, **kw):
        df = upstream["draw_force"]
        seen["F_draw"] = float(df.points[-1].hook_N) if df.points else float(df.peak_hook_N)
        if force_N is not None:
            df = df.model_copy(deep=True)
            if df.points:
                df.points[-1].hook_N = float(force_N)
            df.peak_hook_N = float(force_N)
        return orig(self, design, cad, {**upstream, "draw_force": df}, **kw)

    LS.LatchContactSim.run = run
    try:
        _ENG.clear_cache()
        r = _ENG.run(d, targets=["latch_contact"])
    finally:
        LS.LatchContactSim.run = orig
    return r, seen


def row_of(r, d, name, extra=None):
    from px2_twin.sims.latch_contact.sim import contact_corner_distances, _resolve_latch_geometry, _resolve_sear_vs_nut
    from px2_twin.core.cad_import import load_snapshot
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump(mode="json")
    ch = {c.id: {"status": c.status, "value": c.value} for c in r.checks if c.id in KEYS}
    sp, tp, nr, sr, tr = _resolve_latch_geometry(d, load_snapshot())
    geom = {"nut_pivot_B": d.latch.nut_pivot_B, "nut_poly": nr, "sear_pivot_B": sp, "sear_poly": sr,
            "trigger_pivot_B": tp, "trigger_poly": tr, "sear_vs_nut": _resolve_sear_vs_nut(d)}
    latched = [f for f in lc["frames"] if f["phase"] == "pull_away" and f["contact_ns_B"] is not None]
    at_latch = contact_corner_distances(SimpleNamespace(**latched[-1]), geom) if latched else {}
    lf = latched[-1] if latched else None
    arm = (lf["string_B"][1] - d.latch.nut_pivot_B[1]) if lf and lf.get("string_B") else None
    return {"case": name, "mu": d.latch.mu, "F_N": lc["F_string_N"], "nut_pivot_B": list(d.latch.nut_pivot_B),
            "captured": lc["captured"], "released": lc["released"], "break_deg": lc["sear_break_deg"],
            "hold_deg": lc["trigger_neutral_angle_deg"], "pull_N": lc["peak_trigger_pull_N"],
            "N_ns": lc["latched_N_ns_N"], "N_st": lc["latched_N_st_N"], "max_interf_mm": lc["max_interf_mm"],
            "interf_what": lc["interf_what"], "min_push_deg": lc["min_push_deg"], "th_latched": lc["th_latched_deg"],
            "latch_t_mm": lc["latch_t_mm"], "R1_latch_mm": lc.get("corner_R1_latch_mm"),
            "R3_mm": lc.get("corner_R3_latch_mm"), "R4_mm": lc.get("corner_R4_mm"),
            "R1_window_mm": lc.get("corner_R1_window_mm"), "string_arm_mm": arm,
            "st_model": lc.get("st_contact_model"), "ns_model": lc.get("ns_contact_model"),
            "st_fallback": lc.get("st_fallback_poses"), "ns_fallback": lc.get("ns_fallback_poses"),
            "latched_frame": ({k: lf.get(k) for k in ("nut_deg", "sear_deg", "trigger_deg", "string_B", "contact_ns_B",
                                                      "fn_ns_B", "contact_st_B", "fn_st_B")} if lf else None),
            "at_latch": at_latch, "checks": ch,
            "solver": {"travel_mm": d.solver.latch_travel_step_mm, "trigger_deg": d.solver.latch_trigger_step_deg},
            **(extra or {})}


def build(design, dev=None, mu=0.15, step_div=1.0, **kw):
    """(design object, label) for a design name and an optional v3 deviation."""
    if design == "legacy17":
        return design_for("legacy17", mu, step_div=step_div)
    if design in ("asbuilt16", "asbuilt17"):
        piv = CAD_BORE_16 if design == "asbuilt16" else BORE_17
        kw = dict(kw)
        sh = kw.pop("nut_shift", None)      # whole nut (outline and bore) moved by the screw clearance: [dx, dz]
        spec = asbuilt_spec(piv, **kw)
        if sh:
            piv = (piv[0] + sh[0], piv[1] + sh[1])
            spec["pivots_B"]["nut"] = list(piv)
        return design_for(design, mu, spec, piv, step_div)
    variant = design[2:]
    spec, piv = v3_spec(variant, dev)
    return design_for(design, mu, spec, piv, step_div)


def run_job(job):
    """job = (design, case, dev, mu, force_N, step_div, kw)."""
    design, case, dev, mu, F, step_div, kw = job
    t = time.time()
    kw = dict(kw or {})
    lattice = kw.pop("_lattice", None)          # hold-test lattice 2^-lattice deg (TRIG-01 lattice mode); None = sim's
    d = build(design, dev, mu, step_div, **kw)
    from px2_twin.sims.latch_contact.sim import _LatchSim
    h0 = _LatchSim.HOLD_SCAN_DEG
    if lattice is not None:
        _LatchSim.HOLD_SCAN_DEG = 2.0 ** -lattice
    try:
        r, seen = run_design(d, F)
    finally:
        _LatchSim.HOLD_SCAN_DEG = h0
    kw = {**kw, **({"_lattice": lattice} if lattice is not None else {})}
    row = row_of(r, d, case, {"design": design, "F_draw_N": seen.get("F_draw"), "step_div": step_div, "kw": kw})
    row["s"] = round(time.time() - t, 1)
    return row


def devs_and_worst():
    import convergence_study as CS
    return CS._devs()


if __name__ == "__main__":
    # quick single run: python docs/trigger_v3/nut_pivot_cases.py <design> <mu> [F]
    a = sys.argv[1:]
    row = run_job((a[0], "nominal", None, float(a[1]), float(a[2]) if len(a) > 2 else None, 1.0, None))
    print(json.dumps({k: v for k, v in row.items()}, indent=1, default=str))
