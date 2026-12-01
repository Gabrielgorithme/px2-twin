"""STR-10: markdown tables from docs/strings/root_model_results.json (written by root_study).

    python -m px2_twin.sims.string_opt.root_tables [results.json] > tables.md
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

NOM = 517.0
OVER = 600.0
STRAIN = 1.0


def _f(x, nd=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{x:.{nd}f}"


def _row(cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def tables(doc: dict) -> str:
    R = doc["results"]
    out = []
    ok = {k: v for k, v in R.items() if "error" not in v}
    bad = {k: v["error"] for k, v in R.items() if "error" in v}

    def g(cid):
        return ok.get(cid)

    # 1. main comparison
    out.append("### 1. Rigid clamp against the two-support root, full draw (string x of the CAD Load pose)\n")
    hdr = ["quantity"] + [f"{m} E{e}" for e in (30, 35, 40) for m in ("rigid", "root", "tip", "root+tip")]
    out.append(_row(hdr))
    out.append(_row(["---"] * len(hdr)))
    cols = [g(f"{m}_E{e}") for e in (30, 35, 40) for m in ("rigid", "root", "tip", "root+tip")]

    def line(label, fn, nd=1):
        out.append(_row([label] + [_f(fn(c), nd) if c else "fail" for c in cols]))

    line("peak force at the nut, N", lambda c: c["peak_hook_N"])
    line("stored energy, J", lambda c: c["stored_energy_J"], 2)
    line("fill factor U/(F_peak·stroke)", lambda c: c["fill_factor"], 4)
    line("stroke, mm", lambda c: c["stroke_mm"], 2)
    line("peak strain, bending, %", lambda c: c["peak_strain_bending_pct"], 3)
    line("peak strain, bending + membrane, %", lambda c: c["peak_strain_total_pct"], 3)
    line("peak-strain section s, mm", lambda c: c["full"]["peak_strain_s"], 2)
    line("strain inside the holder (s ≤ crown contact), %", lambda c: c["full"].get("strain_holder_pct"), 3)
    line("rear holder reaction, N per limb", lambda c: c["full"].get("rear_R_N_per_limb"))
    line("retainer reaction, N per limb", lambda c: c["full"].get("crown_R_N_per_limb"))
    line("retainer line load, N/mm (20 mm limb)", lambda c: c["full"].get("crown_line_load_N_per_mm"))
    line("retainer contact s, mm", lambda c: c["full"].get("crown_s"), 2)
    line("rear contact s, mm", lambda c: c["full"].get("rear_s"), 2)
    line("root rotation at the retainer contact, deg", lambda c: c["full"].get("root_rotation_deg"), 2)
    line("limb lift toward +n under the M3 head (max over s 9.18–14.68), mm", lambda c: c["full"].get("lift_off_screw_zone_mm"), 3)
    line("gap to the M3 head as drawn, mm (− = would overlap)", lambda c: c["full"].get("gap_to_screw_head_mm"), 3)
    line("brace Tp, N", lambda c: c["brace"]["Tp_N"])
    line("brace Ts, N", lambda c: c["brace"]["Ts_N"])
    line("cam rotation brace→full, deg", lambda c: c["cam_rotation_deg"], 2)
    line("W_hook − ΔU, mJ", lambda c: 1000 * c["work_minus_dU_J"], 2)
    out.append("")

    out.append("### 2. Same, at the rear-stop string position (STR-09 over-travel, string on the hooks)\n")
    out.append(_row(hdr))
    out.append(_row(["---"] * len(hdr)))

    def rline(label, fn, nd=1):
        out.append(_row([label] + [_f(fn(c["rear_stop"]), nd) if c and c.get("rear_stop") else "–" for c in cols]))

    rline("string x, mm", lambda p: p["string_x_B"], 3)
    rline("force at the nut (string on the hooks), N", lambda p: p["hook_N"])
    rline("strain, bending, %", lambda p: p["strain_bending_pct"], 3)
    rline("strain, bending + membrane, %", lambda p: p["strain_total_pct"], 3)
    rline("peak-strain section s, mm", lambda p: p.get("peak_strain_s"), 2)
    rline("strain inside the holder, %", lambda p: p.get("strain_holder_pct"), 3)
    rline("rear reaction, N per limb", lambda p: p.get("rear_R_N_per_limb"))
    rline("retainer reaction, N per limb", lambda p: p.get("crown_R_N_per_limb"))
    rline("retainer line load, N/mm", lambda p: p.get("crown_line_load_N_per_mm"))
    rline("retainer contact s, mm", lambda p: p.get("crown_s"), 2)
    rline("root rotation, deg", lambda p: p.get("root_rotation_deg"), 2)
    rline("lift under the M3 head, mm", lambda p: p.get("lift_off_screw_zone_mm"), 3)
    rline("gap to the M3 head as drawn, mm", lambda p: p.get("gap_to_screw_head_mm"), 3)
    out.append("")

    # 3. contact track
    for cid in ("root+tip_E35", "root_E35"):
        c = g(cid)
        if not c or "track" not in c:
            continue
        out.append(f"### 3. Contact position against root rotation, {cid} (positions are E-free)\n")
        out.append(_row(["draw, mm", "force at nut, N", "root rotation, deg", "retainer contact s", "on the R1 blend",
                         "rear contact s", "retainer N/limb", "rear N/limb", "lift under M3 head, mm"]))
        out.append(_row(["---"] * 9))
        tr = c["track"]
        last = None
        for i, p in enumerate(tr):
            d = p["draw_mm"]
            keep = i == 0 or i == len(tr) - 1 or last is None or d - last >= 9.9 or (i + 1 < len(tr) and tr[i + 1]["draw_mm"] < d)
            if not keep:
                continue
            last = d
            out.append(_row([_f(d), _f(p["hook_N"]), _f(p["root_rotation_deg"], 2), _f(p["crown_s"], 3),
                             "yes" if p["crown_on_blend"] else "no", _f(p["rear_s"], 2), _f(p["crown_R_N_per_limb"]),
                             _f(p["rear_R_N_per_limb"]), _f(p["lift_off_screw_zone_mm"], 3)]))
        out.append("")
        break

    # 4. sides
    out.append("### 4. Left and right clamp points (CAD-09: y +72.7404 / −72.8404; right run as |y| 72.8404, all else mirrored)\n")
    out.append(_row(["case", "peak N", "U J", "strain %", "strain + membrane %", "rear-stop N", "rear-stop strain %"]))
    out.append(_row(["---"] * 7))
    for e in (30, 35, 40):
        for cid in (f"rigid_E{e}", f"rigid_right_E{e}", f"root+tip_E{e}", f"root+tip_right_E{e}"):
            c = g(cid)
            if c:
                rs = c.get("rear_stop") or {}
                out.append(_row([cid, _f(c["peak_hook_N"]), _f(c["stored_energy_J"], 2), _f(c["peak_strain_bending_pct"], 3),
                                 _f(c["peak_strain_total_pct"], 3), _f(rs.get("hook_N")), _f(rs.get("strain_bending_pct"), 3)]))
    out.append("")

    # 5. cushion, screw
    out.append("### 5. Cushion with a stiffness (squeeze 0.50 mm as preload) and the M3 head as a stop (root+tip)\n")
    out.append(_row(["case", "peak N", "U J", "fill", "strain %", "cushion N/limb full", "retainer contact s", "root rot deg",
                     "lift under head mm", "M3 head N/limb", "rear-stop N", "rear-stop strain %", "W−ΔU mJ"]))
    out.append(_row(["---"] * 13))
    for cid, c in ok.items():
        if c["case"]["group"] in ("tpu", "screw") or cid in ("root+tip_E35", "root+tip_E40"):
            f_ = c["full"]
            rs = c.get("rear_stop") or {}
            out.append(_row([cid, _f(c["peak_hook_N"]), _f(c["stored_energy_J"], 2), _f(c["fill_factor"], 4),
                             _f(c["peak_strain_bending_pct"], 3), _f(f_.get("cushion_R_N_per_limb")), _f(f_.get("crown_s"), 2),
                             _f(f_.get("root_rotation_deg"), 2), _f(f_.get("lift_off_screw_zone_mm"), 3),
                             _f(f_.get("screw_R_N_per_limb")), _f(rs.get("hook_N")), _f(rs.get("strain_bending_pct"), 3),
                             _f(1000 * c["work_minus_dU_J"], 2)]))
    out.append("")

    # 6. geometry sensitivity
    nom = g("root+tip_E35")
    out.append("### 6. Geometry sensitivity (root+tip, E 35; change from the nominal)\n")
    out.append(_row(["case", "peak N", "Δ peak N", "U J", "strain %", "Δ strain %", "retainer contact s full", "on blend",
                     "root rot deg", "lift under head mm", "rear-stop N", "rear-stop strain %"]))
    out.append(_row(["---"] * 12))
    for cid, c in ok.items():
        if c["case"]["group"] == "geometry" or cid == "root+tip_E35":
            f_ = c["full"]
            rs = c.get("rear_stop") or {}
            out.append(_row([cid, _f(c["peak_hook_N"]), _f(c["peak_hook_N"] - nom["peak_hook_N"], 2) if nom else "–",
                             _f(c["stored_energy_J"], 2), _f(c["peak_strain_bending_pct"], 3),
                             _f(c["peak_strain_bending_pct"] - nom["peak_strain_bending_pct"], 4) if nom else "–",
                             _f(f_.get("crown_s"), 2), "yes" if f_.get("crown_on_blend") else "no",
                             _f(f_.get("root_rotation_deg"), 2), _f(f_.get("lift_off_screw_zone_mm"), 3),
                             _f(rs.get("hook_N")), _f(rs.get("strain_bending_pct"), 3)]))
    out.append("")

    # 7. convergence
    out.append("### 7. Convergence (root+tip, E 35 unless named)\n")
    out.append(_row(["case", "root elements", "peak N", "U J", "strain %", "retainer s full", "root rot deg", "lift mm",
                     "rear-stop N", "W−ΔU mJ"]))
    out.append(_row(["---"] * 10))
    for cid, c in ok.items():
        if c["case"]["group"] == "convergence" or cid in ("root+tip_E35", "root_E35"):
            f_ = c["full"]
            rs = c.get("rear_stop") or {}
            out.append(_row([cid, c.get("n_root_elements", "–"), _f(c["peak_hook_N"], 2), _f(c["stored_energy_J"], 3),
                             _f(c["peak_strain_bending_pct"], 4), _f(f_.get("crown_s"), 3), _f(f_.get("root_rotation_deg"), 3),
                             _f(f_.get("lift_off_screw_zone_mm"), 4), _f(rs.get("hook_N"), 2), _f(1000 * c["work_minus_dU_J"], 2)]))
    out.append("")

    # 8. tip asymmetry
    out.append("### 8. Tip grip: bound for a 0.09 mm one-sided gap (tip rotated ±0.26° in the slot), root+tip E 35\n")
    out.append(_row(["case", "peak N", "U J", "strain %", "rear-stop N", "rear-stop strain %"]))
    out.append(_row(["---"] * 6))
    for cid, c in ok.items():
        if c["case"]["group"] == "tip_asym" or cid == "root+tip_E35":
            rs = c.get("rear_stop") or {}
            out.append(_row([cid, _f(c["peak_hook_N"], 2), _f(c["stored_energy_J"], 3), _f(c["peak_strain_bending_pct"], 4),
                             _f(rs.get("hook_N"), 2), _f(rs.get("strain_bending_pct"), 4)]))
    out.append("")

    # 9. limits
    out.append("### 9. Every value above a limit (517 N nominal, 600 N overload at the nut, 1.0 % strain)\n")
    out.append(_row(["case", "where", "value", "limit"]))
    out.append(_row(["---"] * 4))
    for cid, c in ok.items():
        items = [("full draw, peak force", c["peak_hook_N"], "N"), ("full draw, strain bending", c["peak_strain_bending_pct"], "%"),
                 ("full draw, strain + membrane", c["peak_strain_total_pct"], "%")]
        rs = c.get("rear_stop")
        if rs:
            items += [("rear stop, force", rs["hook_N"], "N"), ("rear stop, strain bending", rs["strain_bending_pct"], "%"),
                      ("rear stop, strain + membrane", rs["strain_total_pct"], "%")]
        for where, v, u in items:
            if u == "N" and v > NOM:
                out.append(_row([cid, where, _f(v), "600 N overload: EXCEEDED" if v > OVER else "517 N nominal: exceeded"]))
            if u == "%" and v > STRAIN:
                out.append(_row([cid, where, _f(v, 3), "1.0 %: exceeded"]))
    out.append("")
    if bad:
        out.append("### Failed cases\n")
        for k, v in bad.items():
            out.append(f"- {k}: {v}")
    return "\n".join(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    p = Path(argv[0] if argv else "docs/strings/root_model_results.json")
    print(tables(json.loads(p.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    main()
