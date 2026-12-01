"""STR-13: tables, top views and the data behind docs/strings/buildable.md, from audit_out/str13.

Reads search_results.json, points_results.json, details.json, roots.csv and solves.csv (written by buildable.py and
buildable_report.py). Writes docs/strings/buildable_tables.md, buildable_summary.json and one top view per carrier
(docs/strings/buildable_<carrier>.png). No solve here.

Usage: python -m px2_twin.sims.string_opt.buildable_tables
"""

from __future__ import annotations

import json
import math

from px2_twin.sims.string_opt.buildable import (
    CAP_P1, CAP_P2, KEEP_OUT, OUT, R6_END_CAD11, ROOT, T, edge_distance, envelope, evaluate, k_section,
    post_numbers, read_rows, regions,
)
from px2_twin.sims.string_opt.buildable_report import BOLT_EFF, PARTS_WIDE, TARGET_STORED_J, root_moment
from px2_twin.sims.string_opt.sweep import I_single, width_for_peak

DOCS = ROOT / "docs" / "strings"
HAND_TARGET_N = 100.0  # North Star design target at the grip
CARRIER_LABEL = {
    "slot": "Tensioner knob slot as drawn",
    "ear": "new Tensioner ear",
    "body": "bracket on the body plates",
    "between": "bracket between the limbs",
}
PARTS = {
    "slot": "strings only (Load and Preload strings re-cut; knob moved along its slot)",
    "ear": "Tensioner (new part: ear redrawn, new M6 hole)",
    "body": "2 new brackets on OutPlateV2 (+Y, -Y), seat z 20.0-23.0 or 9.0-14.0 (CAD-10), CableKnob moved",
    "between": "2 new brackets from RiserLeft/RiserRight (front edge x -235.64), CableKnob moved",
}
N_PART_TYPES = {"slot": 0, "ear": 1, "body": 1, "between": 1}


def _j(p):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _fmt(v, n=1):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "n/a"
    return f"{v:.{n}f}"


def section_line(w: float) -> str:
    """CORE-15 line: stock, section and I for limbs wider than 22.5 mm (rectangular kept as the bound)."""
    if w <= 22.5 + 1e-9:
        return f"25 mm strip ripped to {w:.2f}"
    stock = "30 mm strip" if w > 25.0 + 1e-6 else "25 mm strip"
    full = abs(w - 25.0) < 1e-6 or abs(w - 30.0) < 1e-6
    return (f"{stock}{' full width (factory edges)' if full else ' ripped'}; scaled_25mm I {I_single(w, T):.0f} mm^4; "
            f"rectangular I {I_single(w, T, 'rectangular'):.0f} mm^4 (bound)")


def carrier_of(name: str, car: str) -> str:
    if car in CARRIER_LABEL:
        return car
    if "roomy" in name:
        return "body"
    if "B(-115,45)" in name:
        return "none"
    return "between"


def row_of(d: dict, today: dict | None) -> dict:
    j = d["job"]
    car = carrier_of(j["name"], j["carrier"])
    reg = regions()
    w = j["width"]
    pk = d["peak_N"]
    parts = PARTS.get(car, "no carrier drawn (CAD-10)")
    if w > 25.0 + 1e-6:
        parts += "; wider stack: " + PARTS_WIDE
    flange_R = post_numbers()["flange_R"]
    edge = edge_distance(reg[car], j["x"], j["y"]) if car in reg else None
    cop = d["cable_on_post"]
    rm = root_moment(car, (j["x"], j["y"]), dict(Fx=cop["full"]["Fx"], Fy=cop["full"]["Fy"], Ts_N=cop["peak_Ts_N"])) \
        if car in ("body", "between", "ear") else None
    flags = []
    if d.get("flat_at_brace"):
        flags.append(f"flat at brace: wrap {d['pri_leave_brace_deg']:.1f} < {R6_END_CAD11:.3f} deg (not reachable until STR-15)")
    if d.get("head_under_primary"):
        flags.append(f"post head under the primary ({d['post_to_primary_min_mm']:.1f} mm in plan)")
    if j["name"].startswith("roomy") or (car == "body" and j["x"] < -164.0):
        flags.append("rear of x -164 near the body: taken from CAD-10 only")
    if min(d["min_Tp_N"], d["min_Ts_N"]) < 5.0:
        flags.append(f"edge of slack: brace tension {min(d['min_Tp_N'], d['min_Ts_N']):.1f} N")
    out = dict(
        name=j["name"], carrier=car, family=j["fam"], x=j["x"], y=j["y"], Lp_half_mm=d["Lp_mm"], Ls_mm=d["Ls_mm"],
        width=w, section=section_line(w), stored_J=d["stored_J"], stored_J_E30=d["stored_J"] * 30 / 35,
        stored_J_E40=d["stored_J"] * 40 / 35, fill=d["fill"], stroke_mm=d["stroke_mm"], peak_E35=pk,
        peak_E30=pk * 30 / 35, peak_E40=pk * 40 / 35, strain_bend=d["strain_bend_pct"],
        strain_total=d["strain_total_pct"], strain_str09=d.get("strain_total_str09_pct"), brace_x=d["brace_x"],
        catch_margin=d["catch_margin_mm"], min_Tp=d["min_Tp_N"], min_Ts=d["min_Ts_N"], cam_rot=d["cam_rot_deg"],
        wrap_brace=d["pri_leave_brace_deg"], wrap_full=d["pri_leave_full_deg"], flat=d["flat_at_brace"],
        hand_asbuilt=d["hand_asbuilt_N"], hand_frozen=d["hand_frozen_lever_N"],
        post_axle_min=d["post_axle_min_mm"], keep_out_margin=d["post_axle_min_mm"] - KEEP_OUT,
        flange_to_cam_pitch=d["flange_to_cam_pitch_mm"], region_edge_mm=edge,
        post_to_primary=d["post_to_primary_min_mm"], rear_stop=d["rear_stop"], cable_on_post=dict(
            peak_Ts_N=cop["peak_Ts_N"], at_draw_mm=cop["at_draw_mm"], dir_deg=cop["dir_deg_at_peak"],
            brace=cop["brace"], full=cop["full"]), root_moment=rm, parts=parts, flags=flags,
        work_err_mJ=d["work_err_mJ"], flange_R=flange_R,
    )
    if today:
        out["gain_J"] = out["stored_J"] - today["stored_J"]
        out["gain_bolt_J"] = BOLT_EFF * out["gain_J"]
    return out


def bound_by(r: dict) -> str:
    """Which constraint holds the pick (within the last search step)."""
    b = []
    if r["region_edge_mm"] is not None and r["region_edge_mm"] < 0.7:
        b.append("CAD-10 region edge")
    if r["keep_out_margin"] < 0.7:
        b.append("STR-02 cam keep-out")
    if min(r["min_Tp"], r["min_Ts"]) < 5.0:
        b.append("slack at brace")
    if r["flat"]:
        b.append("R6 groove end (CAD-11)")
    if r["catch_margin"] < 0.5:
        b.append("catch")
    cap = CAP_P1 if r["family"].startswith("P1") else CAP_P2
    if r["strain_total"] > cap - 0.01:
        b.append(f"strain {cap} %")
    return ", ".join(b) or "interior"


def slack_sensitivity(fam: str = "P2", floors=(0.0, 5.0, 10.0, 20.0, 40.0)) -> dict:
    """Best stored energy among every solve of the search (not refined) with the brace tension above a floor.
    The floor is not a rule of the twin (only > 0 is); it shows how much of the optimum sits on the slack edge."""
    rows = read_rows(OUT / "solves.csv")
    reg = regions()
    out = {}
    for car in ("between", "body", "slot", "ear"):
        res = {}
        for fl in floors:
            best = None
            for r in rows:
                if r.get("status") != "ok" or r.get("track") != "mesh" or r.get("min_Ts_N") is None:
                    continue
                if not (in_reg(reg[car], r["post_x"], r["post_y"])):
                    continue
                e = evaluate(r, fam)
                if not e["ok"] or e["flat"]:
                    continue
                k = e["E_J"] / r["stored_J"]
                if min(r["min_Ts_N"], r["min_Tp_N"]) * k < fl:
                    continue
                if best is None or e["E_J"] > best["E_J"]:
                    best = dict(E_J=e["E_J"], x=r["post_x"], y=r["post_y"], Ls=r["Ls_abs_req_mm"], dLp=r["dLp_mm"],
                                width=e["width"], brace_min_N=min(r["min_Ts_N"], r["min_Tp_N"]) * k,
                                strain=e["eps"])
            res[str(fl)] = best
        out[car] = res
    return out


def in_reg(reg, x, y):
    from px2_twin.sims.string_opt.buildable import in_region
    return in_region(reg, x, y)


def hand_at_today(today_hand_frozen: float) -> list[dict]:
    """Best build per carrier and family among the solved roots with the hand force (frozen lever, at the build
    width) at or under today's. Best among solved points, not refined."""
    rows = read_rows(OUT / "roots.csv")
    reg = regions()
    out = []
    for car in ("slot", "ear", "body", "between"):
        for fam in ("P1_w30", "P1_w25", "P2", "P2_w25"):
            cap = CAP_P1 if fam.startswith("P1") else CAP_P2
            best = None
            for r in rows:
                if abs(r["cap"] - cap) > 1e-9 or r.get("hand_N") is None or not in_reg(reg[car], r["post_x"], r["post_y"]):
                    continue
                e = evaluate(r, fam)
                if not e["ok"] or e["flat"]:
                    continue
                k = k_section(e["width"])
                hand = r["hand_N"] * k
                if hand > today_hand_frozen + 1e-9:
                    continue
                if best is None or e["E_J"] > best["E_J"]:
                    best = dict(carrier=car, family=fam, x=r["post_x"], y=r["post_y"], Ls=r["Ls_abs_req_mm"],
                                Lp=r["Lp_mm"], width=e["width"], E_J=e["E_J"], fill=r["fill"], hand_frozen_N=hand,
                                peak_N=r["peak_N"] * k, strain=e["eps"])
            out.append(best or dict(carrier=car, family=fam, none=True))
    return out


def convergence(res: dict) -> dict:
    """Best energy at the end of each step level of a pattern search (history)."""
    lev = {}
    for h in res.get("history", []):
        lev[str(h["step"])] = h["E"]
    return lev


def top_views(rows: list[dict], details: list[dict]):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from shapely.geometry import LineString

    reg = regions()
    env = envelope()
    roots = read_rows(OUT / "roots.csv")
    dets = {d["job"]["name"]: d for d in details}
    for car in ("slot", "ear", "body", "between"):
        fig, ax = plt.subplots(figsize=(8.5, 6.5))
        g = reg[car]
        geoms = [g] if not hasattr(g, "geoms") else list(g.geoms)
        for gg in geoms:
            if isinstance(gg, LineString):
                xs, ys = gg.xy
                ax.plot(xs, ys, color="#1f5fbf", lw=3, label="post centre locus (slot as drawn)")
            elif gg.geom_type == "Polygon":
                xs, ys = gg.exterior.xy
                ax.fill(xs, ys, color="#1f5fbf", alpha=0.15, lw=0)
                ax.plot(xs, ys, color="#1f5fbf", lw=1)
        if car == "body":
            pk = reg["body_latch_pocket"]
            for gg in ([pk] if pk.geom_type == "Polygon" else list(getattr(pk, "geoms", []))):
                if gg.geom_type == "Polygon":
                    xs, ys = gg.exterior.xy
                    ax.fill(xs, ys, color="#c03030", alpha=0.25, lw=0, label="latch-zone pocket (out, TRIG-10)")
        # solved roots in this carrier
        for r in roots:
            from px2_twin.sims.string_opt.buildable import in_region
            if not in_region(g, r["post_x"], r["post_y"]):
                continue
            fam = "P1_w30" if r["cap"] > 0.9 else "P2"
            e = evaluate(r, fam)
            c = "#2a9d4b" if (e["ok"] and not e["flat"]) else ("#e0a020" if e["ok"] else "#999999")
            ax.plot(r["post_x"], r["post_y"], "o", ms=3, color=c, alpha=0.6)
        # the picks of this carrier, with the cam axle path and the limb at brace and full draw
        for r in rows:
            if r["carrier"] != car:
                continue
            d = dets[r["name"]]
            ge = d["geometry"]
            ax_ = [p[0] for p in ge["axle"]]
            ay_ = [p[1] for p in ge["axle"]]
            ax.plot(ax_, ay_, color="k", lw=1)
            for key, ls in (("limb_brace", ":"), ("limb_full", "-")):
                lx = [p[0] for p in ge[key]]
                ly = [p[1] for p in ge[key]]
                ax.plot(lx, ly, ls, color="#555555", lw=1.2)
            for (tx, ty), (sx, sy) in ((ge["sec_tan_brace"], ge["axle"][0]), (ge["sec_tan_full"], ge["axle"][-1])):
                ax.plot([r["x"], tx], [r["y"], ty], color="#b04090", lw=1)
            circ = plt.Circle((r["x"], r["y"]), r["flange_R"], fill=False, color="#b04090", lw=1)
            ax.add_patch(circ)
            ax.plot(r["x"], r["y"], "*", ms=14, color="#b04090",
                    label=f"{r['name']} ({r['family']}): {r['stored_J']:.2f} J at {r['width']:.1f} mm")
        today = env["carriers"]["Tensioner_ear_+Y"]["today_post"]
        ax.plot(today[0], today[1], "s", color="k", ms=6, label="today's knob B(-188.19, 27.68)")
        ax.set_aspect("equal")
        ax.set_xlabel("x_B (mm)")
        ax.set_ylabel("y_B (mm), +Y cam (the -Y anchor is the mirror)")
        ax.set_title(f"STR-13 top view, {CARRIER_LABEL[car]}: region (CAD-10 r4, symmetric pair), "
                     "solved roots, pick\ngreen reachable, amber flat at brace, grey invalid; simulated, E 35 assumed",
                     fontsize=9)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7, loc="best")
        fig.tight_layout()
        fig.savefig(DOCS / f"buildable_{car}.png", dpi=110)
        plt.close(fig)


def main():
    details = _j(OUT / "details.json")
    sr, pr = _j(OUT / "search_results.json"), _j(OUT / "points_results.json")
    today_d = next(d for d in details if d["job"]["name"] == "today")
    today = row_of(today_d, None)
    rows = [row_of(d, today) for d in details if d["job"]["name"] != "today"]
    for r in rows:
        r["bound_by"] = bound_by(r)
    today["bound_by"] = "today's build"
    conv = {k: convergence(v) for k, v in {**sr, **pr}.items()}
    not_found = {k: dict(E=v["E"], x=v["x"], y=v["y"], ls=v["ls"], why=v.get("why_last"), flat=v.get("flat_last"))
                 for k, v in {**sr, **pr}.items() if v.get("E", -1) <= 0}
    summ = dict(today=today, rows=rows, convergence=conv, no_reachable_build=not_found,
                hand_at_today=hand_at_today(today["hand_frozen"]), slack_sensitivity_P2=slack_sensitivity("P2"),
                target_stored_J=TARGET_STORED_J, bolt_eff_assumed=BOLT_EFF,
                provenance="simulated (draw_force, carriage_statics, positions); E 35 GPa assumed (30-40); bolt "
                           "efficiency 0.65 assumed; regions from CAD-10 r4 (cad); STR-02 keep-out simulated")
    (DOCS / "buildable_summary.json").write_text(json.dumps(summ, indent=1, default=float), encoding="utf-8")
    top_views(rows, details)
    print(len(rows), "rows; summary written")


if __name__ == "__main__":
    main()
