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
    parts = PARTS.get(car, "no carrier drawn (CAD-10): 2 new brackets from the OutPlateV2 face, 32.5 mm reach")
    if w > 25.0 + 1e-6:
        parts += "; wider stack: " + PARTS_WIDE
    flange_R = post_numbers()["flange_R"]
    edge = edge_distance(reg[car], j["x"], j["y"]) if car in reg else None
    cop = d["cable_on_post"]
    rm = root_moment(car if car != "none" else "body", (j["x"], j["y"]), cop["curve_full"]) \
        if car in ("body", "between", "ear", "none") else None
    flags = []
    if d.get("flat_at_brace"):
        flags.append(f"flat at brace: wrap {d['pri_leave_brace_deg']:.1f} < {R6_END_CAD11:.3f} deg (not reachable until STR-15)")
    if d.get("head_under_primary"):
        flags.append(f"post head under the primary ({d['post_to_primary_min_mm']:.1f} mm in plan)")
    if j["name"].startswith("roomy") or (car == "body" and j["x"] < -164.0):
        flags.append("rear of x -164 near the body: taken from CAD-10 only; latch zone, clearance to TRIG-10 not checked "
                     "(CAD-10: bracket 18.5 mm out from OutPlateV2, not drawn)")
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
    tol = _j(OUT / "tolerance_results.json").get(j["name"])
    out["tol_window"] = tol["window"] if tol else None
    out["tol_rows"] = tol["rows"] if tol else None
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
    elif r["wrap_brace"] - R6_END_CAD11 < 2.0:
        b.append(f"R6 groove end (CAD-11), {r['wrap_brace'] - R6_END_CAD11:.1f} deg inside")
    if r["catch_margin"] < 0.5:
        b.append("catch")
    cap = CAP_P1 if r["family"].startswith("P1") else CAP_P2
    if r["family"] in ("P1_w30", "P1_w25") and r["width"] > (30.0 if r["family"] == "P1_w30" else 25.0) - 0.15:
        b.append("limb width at the stock")
    if r["strain_total"] > cap - 0.01:
        b.append(f"strain {cap} %")
    return ", ".join(b) or "interior"


def slack_sensitivity(fam: str = "P2", floors=(0.0, 5.0, 10.0, 15.0, 20.0, 40.0)) -> dict:
    """Best stored energy among every solve of this task (coarse global pass, searches, refinements; not refined
    further) with the brace tension above a floor. Only > 0 is the twin's rule; the picks use 5 N (FLOOR_N)."""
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
                e = evaluate(r, fam, floor=0.0)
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


def slack_edge(points: dict | None = None) -> dict:
    """Lowest full-draw strain without slack: on every root line (same anchor and cable length) that has a solve with
    brace tension > 0 and one with brace tension < 0, the strain and stored energy are interpolated linearly to
    tension 0 (the slack edge). Best (lowest strain) per carrier and per named point. Also the stored energy there at
    30 mm full width, E 35. Interpolated between two solves: simulated, not a solve."""
    from collections import defaultdict

    from px2_twin.sims.string_opt.buildable import basic, strain_total

    rows = read_rows(OUT / "solves.csv")
    lines = defaultdict(list)
    for r in rows:
        if r.get("status") not in ("ok", "slack") or r.get("min_Ts_N") is None or r.get("strain_pct") is None:
            continue
        if r.get("track") != "mesh" or r["post_axle_min_mm"] < KEEP_OUT or r["brace_x"] > -38.01:
            continue
        lines[(round(r["post_x"], 3), round(r["post_y"], 3), round(r["Ls_abs_req_mm"], 3))].append(r)
    edges = []
    for (x, y, ls), v in lines.items():
        ok = [r for r in v if r["status"] == "ok" and min(r["min_Ts_N"], r["min_Tp_N"]) > 0]
        sl = [r for r in v if r["status"] == "slack"]
        if not ok or not sl:
            continue
        a = min(ok, key=lambda r: strain_total(r))
        b = max(sl, key=lambda r: strain_total(r))
        ta, tb = min(a["min_Ts_N"], a["min_Tp_N"]), min(b["min_Ts_N"], b["min_Tp_N"])
        f = ta / (ta - tb)
        eps = strain_total(a) + f * (strain_total(b) - strain_total(a))
        e = a["stored_J"] + f * (b["stored_J"] - a["stored_J"])
        edges.append(dict(x=x, y=y, Ls=ls, eps_edge=eps, E30_J=e * k_section(30.0),
                          wrap_brace=a.get("pri_leave_brace_deg"), flat=bool(a.get("pri_leave_brace_deg") is not None
                                                                              and a["pri_leave_brace_deg"] < R6_END_CAD11)))
    reg = regions()
    out = {}
    for car in ("slot", "ear", "body", "between"):
        c = [e for e in edges if in_reg(reg[car], e["x"], e["y"])]
        out[car] = min(c, key=lambda e: e["eps_edge"]) if c else None
        c2 = [e for e in c if not e["flat"]]
        out[car + "_reachable"] = min(c2, key=lambda e: e["eps_edge"]) if c2 else None
    for name, (x, y) in (points or {}).items():
        c = [e for e in edges if abs(e["x"] - x) < 0.01 and abs(e["y"] - y) < 0.01]
        out[name] = min(c, key=lambda e: e["eps_edge"]) if c else None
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


def _nopipe(line: str) -> str:
    """Search keys are 'carrier|family'; inside a table cell the pipe is shown as ' / '."""
    import re
    return re.sub(r"(\w|\))\|(P1_w30|P1_w25|P2_w25|P2)", r"\1 / \2", line)


def markdown(s: dict) -> str:
    t = s["today"]
    L = ["# STR-13 tables (generated by `python -m px2_twin.sims.string_opt.buildable_tables`; do not edit by hand)", "",
         "All figures `simulated` (draw_force on the mesh primary track, carriage_statics, positions), E 35 GPa "
         "`assumed` unless a column says E 30 / E 40 (exact E·I scaling). Regions from CAD-10 r4 (post size and pose margin `assumed` there, poses `simulated`). "
         "Bolt efficiency 0.65 `assumed`.", ""]
    L += ["## Table 1: best build per carrier and family (today's build first)", "",
          "| build | carrier | family | anchor B (x, y) | Lp half / Ls (mm) | width (mm), stock and section | stored J E35 [E30-E40] | fill | peak at nut N E35 / E40 | strain bend / bend+membrane % (STR-09) | brace x (catch margin mm) | min brace Tp / Ts N | wrap at brace deg | hand as-built N (target 100) | flange to cam pitch mm; keep-out margin mm | region edge mm | post to primary (plan) mm | rear stop hook N | cable window mm (tensioned, strain <= cap + 0.003) | bound by | flags | parts new or changed |",
          "|" + "---|" * 22]
    for r in [t] + s["rows"]:
        rs = r["rear_stop"]
        rear = f"{rs['hook_N']:.0f}" if rs.get("hook_N") is not None else "not solved at the rear stop"
        L.append("| " + " | ".join([
            r["name"], r["carrier"], r["family"], f"{r['x']:.2f}, {r['y']:.2f}", f"{r['Lp_half_mm']:.2f} / {r['Ls_mm']:.2f}",
            f"{r['width']:.2f}; {r['section']}", f"**{r['stored_J']:.2f}** [{r['stored_J_E30']:.2f}-{r['stored_J_E40']:.2f}]",
            f"{r['fill']:.3f}", f"{r['peak_E35']:.0f} / {r['peak_E40']:.0f}",
            f"{r['strain_bend']:.3f} / {r['strain_total']:.3f} ({_fmt(r['strain_str09'], 3)})",
            f"{r['brace_x']:.2f} ({r['catch_margin']:.2f})", f"{r['min_Tp']:.1f} / {r['min_Ts']:.1f}",
            f"{r['wrap_brace']:.1f}{' FLAT' if r['flat'] else ''}", f"{r['hand_asbuilt']:.1f}",
            f"{r['flange_to_cam_pitch']:.1f}; {r['keep_out_margin']:.1f}", _fmt(r["region_edge_mm"]),
            f"{r['post_to_primary']:.1f}", rear,
            ("not checked" if not r.get("tol_window") else
             f"{r['tol_window']['lo_mm']:+.2f} / {r['tol_window']['hi_mm']:+.2f}"), r.get("bound_by", ""), "; ".join(r["flags"]) or "-", r["parts"]]) + " |")
    L += ["", "## Table 2: best build with the hand force at today's value", "",
          f"Hand force on the frozen lever (the map's lever) at or under today's {t['hand_frozen']:.1f} N; best among "
          "the solved roots of this task (not refined).", "",
          "| carrier | family | anchor B | Lp half / Ls (mm) | width mm | stored J E35 | fill | peak N | hand frozen lever N | strain % |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for h in s["hand_at_today"]:
        if h.get("none"):
            L.append(f"| {h['carrier']} | {h['family']} | none solved | | | | | | | |")
            continue
        L.append(f"| {h['carrier']} | {h['family']} | {h['x']:.2f}, {h['y']:.2f} | {h['Lp']:.2f} / {h['Ls']:.2f} | "
                 f"{h['width']:.2f} | {h['E_J']:.2f} | {h['fill']:.3f} | {h['peak_N']:.0f} | {h['hand_frozen_N']:.1f} | "
                 f"{h['strain']:.3f} |")
    L += ["", "## Table 3: cable force on the post (rows on a new bracket or ear)", "",
          "Ts along the post to the secondary tangent, groove z 21.18 (CAD-10 r4, new post). Direction in B, deg from "
          "+x. Moment at the root CAD-10 names: the full in-plane moment rx·Fy - ry·Fx (r from the root point to the "
          "post) at the worst root point and pose of the whole draw, and the bound |F|max·|r|max (any force direction, "
          "farthest root point). Audit STR-13.1 F3: the arm is the distance to the root point, not its x component.", "",
          "| build | carrier | Ts brace N (dir) | Ts full N (dir) | peak Ts N at draw mm (dir) | root | arm to farthest root point mm | M in-plane max N·m (at draw mm) | bound |F|·|r| N·m |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in s["rows"]:
        if r["carrier"] not in ("body", "between", "ear", "none"):
            continue
        c, m = r["cable_on_post"], r["root_moment"] or {}
        L.append(f"| {r['name']} | {r['carrier']} | {c['brace']['Ts_N']:.0f} ({c['brace']['dir_deg']:.0f}) | "
                 f"{c['full']['Ts_N']:.0f} ({c['full']['dir_deg']:.0f}) | {c['peak_Ts_N']:.0f} at {c['at_draw_mm']:.1f} "
                 f"({c['dir_deg']:.0f}) | {m.get('root', '')} | {_fmt(m.get('arm_mm'))} | "
                 f"{_fmt(m.get('M_inplane_max_Nm'), 2)} ({_fmt(m.get('at_draw_mm'))}) | {_fmt(m.get('M_bound_Nm'), 2)} |")
        if m.get("alt"):
            a = m["alt"]
            L.append(f"| {r['name']} (alt. root) | {r['carrier']} | | | | {a['root']} | {_fmt(a['arm_mm'])} | "
                     f"{_fmt(a.get('M_inplane_max_Nm'), 2)} ({_fmt(a.get('at_draw_mm'))}) | {_fmt(a['M_bound_Nm'], 2)} |")
    L += ["", "## Table 4: energy against a brace-tension floor (P2 0.77 % at 30 mm full width; P1 1.0 % at <= 30 mm)", "",
          "Only brace tension > 0 is a rule of the twin. The picks of Table 1 use 5 N (audit STR-13.1 F2: the floor-0 "
          "optima are slack 0.25 mm of cable away). Best among every solve of this task (coarse global pass, searches, "
          "refinements), E 35; brace tension is the lowest of Tp and Ts over the draw at the build's width.", ""]
    for fam, key in (("P2", "slack_sensitivity_P2"), ("P1_w30", "slack_sensitivity_P1_w30")):
        L += [f"{fam}:", "", "| carrier | floor 0 N | 5 N | 10 N | 15 N | 20 N | 40 N |", "|---|---|---|---|---|---|---|"]
        for car, v in s.get(key, {}).items():
            cells = []
            for fl in ("0.0", "5.0", "10.0", "15.0", "20.0", "40.0"):
                bb = v.get(fl)
                cells.append("none" if bb is None else
                             f"{bb['E_J']:.2f} J at ({bb['x']:.1f}, {bb['y']:.1f}), brace {bb['brace_min_N']:.1f} N")
            L.append(f"| {car} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["", "## Table 5: lowest full-draw strain without slack", "",
          "On each solved root line (one anchor, one cable length) with a solve on each side of brace tension 0, "
          "strain and energy interpolated to tension 0. Lowest per carrier and per CAD-10 point; energy at 30 mm "
          "full width, E 35. Below this strain the build is slack at that anchor (among the solved cable lengths).", "",
          "| carrier or point | lowest strain % (bend+membrane) | at anchor, Ls | stored J at 30 mm | wrap at brace | "
          "lowest reachable (in the R6 groove) |", "|---|---|---|---|---|---|"]
    for k, e in s["slack_edge"].items():
        if k.endswith("_reachable"):
            continue
        rr = s["slack_edge"].get(k + "_reachable")
        rtxt = "n/a" if k + "_reachable" not in s["slack_edge"] else (
            "none" if rr is None else f"{rr['eps_edge']:.3f} % at ({rr['x']:.1f}, {rr['y']:.1f}), {rr['E30_J']:.2f} J")
        if e is None:
            L.append(f"| {k} | no root line crossed the slack edge | | | | {rtxt} |")
            continue
        L.append(f"| {k} | {e['eps_edge']:.3f} | ({e['x']:.2f}, {e['y']:.2f}), {e['Ls']:.2f} | {e['E30_J']:.2f} | "
                 f"{_fmt(e['wrap_brace'])}{' FLAT' if e['flat'] else ''} | {rtxt} |")
    L += ["", "## Convergence of each search (best objective at the end of each step level, J)", "",
          "| search | levels (step: best) |", "|---|---|"]
    for k, v in s["convergence"].items():
        L.append(f"| {k} | " + "; ".join(f"{a}: {b:.4f}" for a, b in v.items()) + " |")
    if s["no_reachable_build"]:
        L += ["", "## Searches with no reachable build", "",
              "Objective -1000: no valid solve; -100 + 0.1 x wrap: valid but on the flat at brace.", "",
              "| search | objective | last point | why |", "|---|---|---|---|"]
        for k, v in s["no_reachable_build"].items():
            L.append(f"| {k} | {v['E']:.2f} | ({v['x']:.2f}, {v['y']:.2f}) Ls {v['ls']:.2f} | {v.get('why')} |")
    return "\n".join(_nopipe(x) for x in L) + "\n"


def main():
    details = _j(OUT / "details.json")
    sr, pr = _j(OUT / "search_results.json"), _j(OUT / "points_results.json")
    # body plates and between the limbs come from the global pass (buildable_global.py, audit STR-13.1 F1)
    sr = {k: v for k, v in sr.items() if k.split("|")[0] in ("slot", "ear")}
    gr = _j(OUT / "global_results.json")
    sr.update({k: v for k, v in gr.items()})
    today_d = next(d for d in details if d["job"]["name"] == "today")
    today = row_of(today_d, None)
    rows = [row_of(d, today) for d in details if d["job"]["name"] != "today"]
    for r in rows:
        r["bound_by"] = bound_by(r)
    today["bound_by"] = "today's build"
    conv = {k: convergence(v) for k, v in {**sr, **pr}.items()}
    from px2_twin.sims.string_opt.buildable import Store, _key
    cache = Store().cache
    not_found = {}
    for k, v in {**sr, **pr}.items():
        if v.get("E", -1) > 0:
            continue
        fam_k = k.split("|")[1]
        cap = CAP_P1 if fam_k.startswith("P1") else CAP_P2
        rr = cache.get(_key(v["x"], v["y"], v["ls"], cap), {})
        why = v.get("why_last") or (evaluate(rr, fam_k)["why"] if rr else None)
        if why == "strain" and rr.get("status") == "ok":
            why = f"strain: no non-slack solve at or under {cap} % (Table 5)"
        not_found[k] = dict(E=v["E"], x=v["x"], y=v["y"], ls=v["ls"], why=why, flat=v.get("flat_last"))
    pts = {k.split("|")[0]: (v["x"], v["y"]) for k, v in pr.items()}
    summ = dict(today=today, rows=rows, convergence=conv, no_reachable_build=not_found, slack_edge=slack_edge(pts),
                hand_at_today=hand_at_today(today["hand_frozen"]), slack_sensitivity_P2=slack_sensitivity("P2"),
                slack_sensitivity_P1_w30=slack_sensitivity("P1_w30"),
                target_stored_J=TARGET_STORED_J, bolt_eff_assumed=BOLT_EFF,
                provenance="simulated (draw_force, carriage_statics, positions); E 35 GPa assumed (30-40); bolt "
                           "efficiency 0.65 assumed; regions from CAD-10 r4 (post size and pose margin assumed, poses simulated, per CAD-10's own provenance); STR-02 keep-out simulated")
    (DOCS / "buildable_summary.json").write_text(json.dumps(summ, indent=1, default=float), encoding="utf-8")
    (DOCS / "buildable_tables.md").write_text(markdown(summ), encoding="utf-8")
    top_views(rows, details)
    print(len(rows), "rows; summary written")


if __name__ == "__main__":
    main()
