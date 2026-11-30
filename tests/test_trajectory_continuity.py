"""Cycle trajectory continuity tests matching web/app.js computeCycleSnapshot."""

from __future__ import annotations

from px2_twin.core.engine import TwinEngine, load_preset


def _lerp(a: float, b: float, f: float) -> float:
    return a + (b - a) * f


def _lerp_pair(a: list[float], b: list[float], f: float) -> list[float]:
    return [_lerp(a[0], b[0], f), _lerp(a[1], b[1], f)]


def _lerp_angle_deg(a: float, b: float, f: float) -> float:
    d = ((b - a + 540.0) % 360.0) - 180.0
    return a + d * f


def _interp_stow(samples: list[dict], prog: float) -> dict:
    u = max(0.0, min(1.0, prog)) * (len(samples) - 1)
    i = int(u)
    f = u - i
    a, b = samples[i], samples[min(i + 1, len(samples) - 1)]
    return {
        "rear_pin_x_B": _lerp(a["rear_pin_x_B"], b["rear_pin_x_B"], f),
        "rear_pin_z_B": _lerp(a["rear_pin_z_B"], b["rear_pin_z_B"], f),
        "tilt_deg": _lerp(a["tilt_deg"], b["tilt_deg"], f),
    }


def _interp_draw(df: dict, string_x: float) -> dict:
    b = df["brace"]
    pts = [{**b, "string_x_B": b["x_B"], "draw_mm": 0.0, "hook_N": 0.0}, *df["points"]]
    if string_x >= pts[0]["string_x_B"]:
        return pts[0]
    if string_x <= pts[-1]["string_x_B"]:
        return {**pts[-1], "draw_mm": b["x_B"] - string_x}
    lo, hi = 0, len(pts) - 1
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if pts[mid]["string_x_B"] >= string_x:
            lo = mid
        else:
            hi = mid
    p0, p1 = pts[lo], pts[hi]
    denom = p1["string_x_B"] - p0["string_x_B"] or -1.0
    f = max(0.0, min(1.0, (string_x - p0["string_x_B"]) / denom))
    return {
        "phi_deg": _lerp_angle_deg(p0["phi_deg"], p1["phi_deg"], f),
        "axle_xy": _lerp_pair(p0["axle_xy"], p1["axle_xy"], f),
        "primary_tangent_xy": _lerp_pair(p0["primary_tangent_xy"], p1["primary_tangent_xy"], f),
    }


def _interp_lf(frames: list[dict], frac: float) -> dict:
    u = max(0.0, min(1.0, frac)) * (len(frames) - 1)
    i = int(u)
    f = u - i
    a, b = frames[i], frames[min(i + 1, len(frames) - 1)]
    return {
        "t_mm": _lerp(a["t_mm"], b["t_mm"], f),
        "rear_pin_B": _lerp_pair(a["rear_pin_B"], b["rear_pin_B"], f),
        "carriage_tilt_deg": _lerp(a["carriage_tilt_deg"], b["carriage_tilt_deg"], f),
        "nut_deg": _lerp(a["nut_deg"], b["nut_deg"], f),
        "sear_deg": _lerp(a["sear_deg"], b["sear_deg"], f),
        "trigger_deg": _lerp(a["trigger_deg"], b["trigger_deg"], f),
        "string_B": _lerp_pair(a["string_B"], b["string_B"], f),
    }


def _interp_by_rp(frames: list[dict], x_r: float) -> dict:
    if x_r >= frames[0]["rear_pin_B"][0]:
        return frames[0]
    if x_r <= frames[-1]["rear_pin_B"][0]:
        return frames[-1]
    lo, hi = 0, len(frames) - 1
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if frames[mid]["rear_pin_B"][0] >= x_r:
            lo = mid
        else:
            hi = mid
    a, b = frames[lo], frames[hi]
    f = max(0.0, min(1.0, (x_r - a["rear_pin_B"][0]) / (b["rear_pin_B"][0] - a["rear_pin_B"][0] or -1.0)))
    return _interp_lf([a, b], f)


def _interp_by_t(frames: list[dict], t_target: float) -> dict:
    desc = frames[0]["t_mm"] >= frames[-1]["t_mm"]
    if (t_target >= frames[0]["t_mm"]) if desc else (t_target <= frames[0]["t_mm"]):
        return frames[0]
    if (t_target <= frames[-1]["t_mm"]) if desc else (t_target >= frames[-1]["t_mm"]):
        return frames[-1]
    lo, hi = 0, len(frames) - 1
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if (frames[mid]["t_mm"] >= t_target) if desc else (frames[mid]["t_mm"] <= t_target):
            lo = mid
        else:
            hi = mid
    a, b = frames[lo], frames[hi]
    denom = b["t_mm"] - a["t_mm"]
    f = max(0.0, min(1.0, (t_target - a["t_mm"]) / denom)) if abs(denom) > 1e-9 else 0.0
    return _interp_lf([a, b], f)


def _cycle_snapshot(res, u: float) -> dict[str, float]:
    df = res.sims["draw_force"]
    sk = res.sims["stow_kinematics"]
    lc = res.sims["latch_contact"]
    cg = res.design.carriage

    approach = [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop")]
    pull = [f for f in lc["frames"] if f["phase"] == "pull_away"]
    trig_pull = [f for f in lc["frames"] if f["phase"] == "trigger_pull"]
    fire = [f for f in lc["frames"] if f["phase"] == "fire"]
    entry, rear_stop, pull_end = approach[0], approach[-1], pull[-1]
    pull_chain = [rear_stop, *pull]
    trig_end = trig_pull[-1] if trig_pull else pull_end
    fire_chain = [trig_end, *fire]
    fire_end = fire_chain[-1]
    stowed = sk["samples"][-1]
    span = min(12.0, max(0.0, entry["t_mm"] - rear_stop["t_mm"]))

    if u < 0.12:
        s = _interp_stow(sk["samples"], 1.0 - u / 0.12)
        rp, tilt, sb, lf = [s["rear_pin_x_B"], s["rear_pin_z_B"]], s["tilt_deg"], [df["brace"]["x_B"], cg.zs], entry
    elif u < 0.44:
        x_r = _lerp(sk["catch_rear_pin_x_B"], rear_stop["rear_pin_B"][0] + span, (u - 0.12) / 0.32)
        if x_r >= entry["rear_pin_B"][0]:
            rp, tilt, sb, lf = [x_r, cg.zR], 0.0, [x_r + cg.hx, cg.zs], entry
        else:
            lf = _interp_by_rp(approach, x_r)
            rp, tilt = lf["rear_pin_B"], lf["carriage_tilt_deg"]
            bb = min(1.0, max(0.0, (entry["rear_pin_B"][0] - x_r) / 6.0))
            sb = _lerp_pair([rp[0] + cg.hx, cg.zs], lf["string_B"], bb)
    elif u <= 0.58:
        lf = _interp_by_t(approach, _lerp(rear_stop["t_mm"] + span, rear_stop["t_mm"], (u - 0.44) / 0.14))
        rp, tilt = lf["rear_pin_B"], lf["carriage_tilt_deg"]
        bb = min(1.0, max(0.0, (entry["rear_pin_B"][0] - rp[0]) / 6.0))
        sb = _lerp_pair([rp[0] + cg.hx, cg.zs], lf["string_B"], bb)
    elif u <= 0.80:
        t_lo = min(12.0, pull_end["t_mm"])
        if u <= 0.66:
            lf = _interp_by_t(pull_chain, _lerp(rear_stop["t_mm"], t_lo, (u - 0.58) / 0.08))
            rp, tilt, sb = lf["rear_pin_B"], lf["carriage_tilt_deg"], lf["string_B"]
        elif u <= 0.72:
            lf = _interp_by_t(pull_chain, _lerp(t_lo, pull_end["t_mm"], (u - 0.66) / 0.06))
            rp, tilt, sb = lf["rear_pin_B"], lf["carriage_tilt_deg"], lf["string_B"]
        elif u <= 0.76:
            rp, tilt, lf, sb = [_lerp(pull_end["rear_pin_B"][0], sk["catch_rear_pin_x_B"], (u - 0.72) / 0.04), cg.zR], 0.0, pull_end, pull_end["string_B"]
        else:
            s = _interp_stow(sk["samples"], (u - 0.76) / 0.04)
            rp, tilt, lf, sb = [s["rear_pin_x_B"], s["rear_pin_z_B"]], s["tilt_deg"], pull_end, pull_end["string_B"]
    else:
        rp, tilt = [stowed["rear_pin_x_B"], stowed["rear_pin_z_B"]], stowed["tilt_deg"]
        if u <= 0.90:
            lf = _interp_lf(trig_pull, (u - 0.80) / 0.10)
            sb = lf["string_B"]
        elif u <= 0.95:
            lf = _interp_lf(fire_chain, (u - 0.90) / 0.05)
            sb = lf["string_B"]
        else:
            f = (u - 0.95) / 0.05
            lf = fire_end
            sb = [_lerp(fire_end["string_B"][0], df["brace"]["x_B"], f), _lerp(fire_end["string_B"][1], cg.zs, min(1.0, f * 4.0))]

    dp = _interp_draw(df, sb[0])
    return {
        "rpX": rp[0],
        "rpZ": rp[1],
        "tilt": tilt,
        "sX": sb[0],
        "sZ": sb[1],
        "phi": dp["phi_deg"],
        "axX": dp["axle_xy"][0],
        "axY": dp["axle_xy"][1],
        "ptgX": dp["primary_tangent_xy"][0],
        "ptgY": dp["primary_tangent_xy"][1],
        "nut": lf["nut_deg"],
        "sear": lf["sear_deg"],
        "trig": lf["trigger_deg"],
    }


def test_cycle_trajectory_continuity():
    res = TwinEngine().run(load_preset("frozen_2026_11_29"))
    pos_keys = ("rpX", "rpZ", "sX", "sZ", "axX", "axY", "ptgX", "ptgY")
    ang_keys = ("tilt", "phi", "nut", "sear", "trig")

    for ub in (0.12, 0.44, 0.58, 0.66, 0.72, 0.76, 0.80, 0.90, 0.95):
        a = _cycle_snapshot(res, ub - 1e-6)
        b = _cycle_snapshot(res, ub + 1e-6)
        for k in pos_keys:
            assert abs(b[k] - a[k]) < 0.05, f"Boundary u={ub} {k}: {a[k]} -> {b[k]}"
        for k in ang_keys:
            assert abs(b[k] - a[k]) < 0.5, f"Boundary u={ub} {k}: {a[k]} -> {b[k]}"

    rows = [_cycle_snapshot(res, i / 1000.0) for i in range(1001)]
    limits = {
        "sX": 3.5,
        "sZ": 0.25,
        "phi": 4.0,
        "nut": 4.5,
        "sear": 4.5,
        # Allow the ~8.9 deg physical trigger-return spring click at u ~= 0.578 as the sear drops behind the nut
        "trig": 10.5,
    }
    for k, lim in limits.items():
        worst = max(abs(rows[i][k] - rows[i - 1][k]) for i in range(1, len(rows)))
        assert worst < lim, f"Max |d({k})| per du=0.001 was {worst:.3f} >= {lim}"

    # Outside the sear-click window (u < 0.574 or u > 0.581), trigger steps stay tightly bounded (< 5.0 deg)
    for i in range(1, len(rows)):
        u = i / 1000.0
        if u < 0.574 or u > 0.581:
            dt = abs(rows[i]["trig"] - rows[i - 1]["trig"])
            assert dt < 5.0, f"Max |d(trig)| outside sear-click at u={u:.3f} was {dt:.3f} >= 5.0"
