"""STR-14: today's cam and the proposed cams, sized to 0.77 % at full draw, 25 and 30 mm limbs, plus geometry.

Run through ``python -m px2_twin.sims.string_opt.cam_variants report``. Writes
docs/strings/cam_proposal_metrics.json (numbers) and docs/strings/cam_proposal_geometry.json (lines and arcs).
"""

from __future__ import annotations

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.sections import limb_second_moment
from px2_twin.sims.string_opt import cam_variants as cv

# The variants of the proposal (cam_variants.cable_chain lever law; s_p scales CAD-11's primary). dLs is the
# cable change used with them, from the search (docs/strings/cam_proposal_search.json).
CASES = {
    "today": dict(spec=dict(kind="today"), dLs=0.0),
    "A": dict(spec=dict(kind="variant", s_p=1.0, h_s=17.0, h_e=17.0), dLs=0.0),
    "B": dict(spec=dict(kind="variant", s_p=1.3, h_s=13.0, h_e=13.0), dLs=0.0),
}
WIDTHS = ((25.0, "stadium"), (30.0, "stadium"))


def _job(args):
    name, case, width, mode = args
    cad = load_snapshot()
    base = load_preset(cv.PRESET)
    t = time.time()
    r = cv.size_strain(case["spec"], base, cad, width, mode, case["dLs"], hand=True)
    r["runtime_s"] = time.time() - t
    r["valid"], r["reject"] = cv.valid(r) if r.get("ok") else (False, r.get("error"))
    r["case"] = name
    return r


def _build_job(_):
    """Today's build as it stands (20 mm ripped, scaled_25mm, +20 / 0, 1.0 %), the reference row."""
    cad = load_snapshot()
    base = load_preset(cv.PRESET)
    r = cv.solve(dict(kind="today"), base, cad, 20.0, "scaled_25mm", 20.0, 0.0, hand=True)
    r["case"] = "today_build_1pct"
    r["valid"], r["reject"] = cv.valid(r)
    return r


def width_for(peak_n: float, width: float, target: float = cv.PEAK_NOMINAL_N) -> float:
    """Stadium width whose I gives `target` N where `width` gives `peak_n` (forces scale with E*I)."""
    i_need = limb_second_moment(width, 5.0, "stadium") * target / peak_n
    lo, hi = 5.0, 200.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if limb_second_moment(mid, 5.0, "stadium") < i_need:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def geometry(name: str, case: dict, r: dict, cad) -> dict:
    """Machinable 2D geometry: segments in the cam frame, trimmed to fixed point and groove end."""
    spec = case["spec"]
    if spec["kind"] == "today":
        return dict(note="today's LeftCam: CAD-11 read (unaudited), not repeated here")
    prim = cv.primary_segments(spec["s_p"])
    cab = cv.cable_chain(spec["h_s"], spec["h_e"])
    pts, s_cum, _ = cv._chain_to_polyline(cab)
    s_lo, s_hi = r["cab_s"]
    s_fix = max(0.0, s_lo - 12.0)  # cable anchored >= 12 mm of wrap behind its brace leaving point
    s_end = min(float(s_cum[-1]), s_hi + 6.0)  # groove runs 6 mm past the last leaving point (rear stop)

    def at(s):
        i = int(np.searchsorted(s_cum, s))
        i = min(max(i, 1), len(s_cum) - 1)
        f = (s - s_cum[i - 1]) / (s_cum[i] - s_cum[i - 1])
        return [float(pts[i - 1][0] + f * (pts[i][0] - pts[i - 1][0])), float(pts[i - 1][1] + f * (pts[i][1] - pts[i - 1][1]))]

    # trim the chain to [s_fix, s_end]: walk the arcs and cut their angular range
    out, s0 = [], 0.0
    for seg in cab:
        L = math.radians(seg["a1"] - seg["a0"]) * seg["r"]
        a_lo, a_hi = seg["a0"], seg["a1"]
        if s0 + L < s_fix or s0 > s_end:
            s0 += L
            continue
        if s_fix > s0:
            a_lo = seg["a0"] + math.degrees((s_fix - s0) / seg["r"])
        if s_end < s0 + L:
            a_hi = seg["a0"] + math.degrees((s_end - s0) / seg["r"])
        c = seg["c"]
        out.append(dict(type="arc", centre=[round(c[0], 4), round(c[1], 4)], r=round(seg["r"], 4),
                        a0_deg=round(a_lo, 3), a1_deg=round(a_hi, 3), direction="CCW",
                        start=[round(v, 4) for v in cv._arc_end(c, seg["r"], a_lo)],
                        end=[round(v, 4) for v in cv._arc_end(c, seg["r"], a_hi)],
                        length=round(math.radians(a_hi - a_lo) * seg["r"], 4)))
        s0 += L
    merged = []  # consecutive arcs on one circle (a constant lever law) are one arc
    for seg in out:
        if merged and merged[-1]["centre"] == seg["centre"] and merged[-1]["r"] == seg["r"]:
            m = merged[-1]
            m["a1_deg"], m["end"], m["length"] = seg["a1_deg"], seg["end"], round(m["length"] + seg["length"], 4)
        else:
            merged.append(dict(seg))
    out = merged
    radii = [math.hypot(*p) for p in pts[(s_cum >= s_fix) & (s_cum <= s_end)]]
    prim_out = []
    for seg in prim:
        if seg["type"] == "arc":
            prim_out.append(dict(type="arc", centre=[round(seg["c"][0], 4), round(seg["c"][1], 4)], r=round(seg["r"], 4),
                                 a0_deg=seg["a0"], a1_deg=seg["a1"], direction="CW"))
        else:
            prim_out.append(dict(type="line", p0=[round(v, 4) for v in seg["p0"]], p1=[round(v, 4) for v in seg["p1"]]))

    def to_b(p, axle, phi):
        a = math.radians(phi)
        return [round(axle[0] + p[0] * math.cos(a) - p[1] * math.sin(a), 3),
                round(axle[1] + p[0] * math.sin(a) + p[1] * math.cos(a), 3)]

    return dict(
        frame="cam frame = LeftCam part x-y of the snapshot (origin on the axle, as the twin); pitch curves "
              "(cord centre on the outline, CAD-11 groove 3.0 wide x 1.5 deep, bottom Fillet R1.49)",
        axle_bore="unchanged: cam-frame origin, the axle of today's LeftCam",
        to_frame_B="B = axle_B + Rot(phi) . p_cam; z unchanged (primary layer 25.51, cable layer 21.29)",
        primary=dict(segments=prim_out, fixed_point=[round(v, 4) for v in (cv.CAD11_PRIMARY["fixed"][0] * spec["s_p"],
                                                                             cv.CAD11_PRIMARY["fixed"][1] * spec["s_p"])],
                     note=("today's primary track as CAD-11 reads it, unchanged" if spec["s_p"] == 1.0 else
                           f"CAD-11's primary scaled by {spec['s_p']} about the axle"),
                     string_leaves_between_mm_from_fixed_point=[round(v, 2) for v in r["prim_s"]]),
        cable=dict(segments=out, fixed_point=[round(v, 4) for v in at(s_fix)], groove_end=[round(v, 4) for v in at(s_end)],
                   guided_length_mm=round(s_end - s_fix, 3), lever_law=dict(h_s=spec["h_s"], h_e=spec["h_e"],
                   a_s_deg=-40.0, a_e_deg=15.0), cable_leaves_between_mm_from_fixed_point=[round(s_lo - s_fix, 2), round(s_hi - s_fix, 2)],
                   cable_normal_deg_range=[round(v, 2) for v in r["cab_normal_deg"]],
                   radius_from_axle_min_max=[round(min(radii), 3), round(max(radii), 3)],
                   cable_length_from_fixed_point_mm=round(r["Ls"] - s_fix, 3)),
        at_full_draw_B=dict(axle_B=[round(v, 3) for v in r["full_axle"]], phi_deg=round(r["full_phi"], 3),
                            cable_fixed_point_B=to_b(at(s_fix), r["full_axle"], r["full_phi"]),
                            cable_groove_end_B=to_b(at(s_end), r["full_axle"], r["full_phi"])),
        at_brace_B=dict(axle_B=[round(v, 3) for v in r["brace_axle"]], phi_deg=round(r["brace_phi"], 3)),
    )


def run(procs: int):
    t = time.time()
    jobs = [(n, c, w, m) for n, c in CASES.items() for (w, m) in WIDTHS]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        rows = list(ex.map(_job, jobs)) + list(ex.map(_build_job, [0]))
    cad = load_snapshot()
    res = dict(note="STR-14. Every force, energy and strain is simulated (draw_force 1.3.0, whole system at every "
                    "position); E assumed 35 GPa, forces and energies scale with E (x 30/35, x 40/35). Strings sized "
                    "so that the full-draw strain, bending + membrane, is 0.77 %. Hand force: carriage_statics, "
                    "preset asbuilt_2026_12_01 (grip R 216.77 on the ArmSpacer, assumed), simulated.",
               cases={k: v["spec"] | dict(dLs=v["dLs"]) for k, v in CASES.items()}, rows=[], geometry={})
    for r in rows:
        if r.get("ok"):
            r["E_scaled"] = {str(e): dict(peak_N=r["peak_N"] * e / 35, dU_J=r["dU_J"] * e / 35,
                                          latched_N=(r["latched_N"] or 0) * e / 35, hand_N=r.get("hand_N", float("nan")) * e / 35)
                             for e in cv.E_RANGE}
            if r["case"] != "today_build_1pct":
                w517 = width_for(r["peak_N"], r["width"])
                r["width_for_517N_E35"] = w517
                r["dU_at_517N_E35_J"] = r["dU_J"] * cv.PEAK_NOMINAL_N / r["peak_N"]
        res["rows"].append(r)
    for n, c in CASES.items():
        r30 = next((r for r in rows if r.get("case") == n and r.get("width") == 30.0 and r.get("ok")), None)
        if r30:
            res["geometry"][n] = geometry(n, c, r30, cad)
    (cv.OUT_DIR / "cam_proposal_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"report: {len(rows)} rows, {time.time() - t:.0f} s")
    for r in rows:
        if r.get("ok"):
            print(r["case"], r["width"], round(r["peak_N"], 1), round(r["dU_J"], 2), round(r["fill"], 4),
                  round(r["strain_total_full"], 4), round(r.get("hand_N", float("nan")), 1), r["valid"], r["reject"])
        else:
            print(r.get("case"), r.get("width"), "FAIL", r.get("error"))
