"""SHOT-RING: from root.json, holder.json, arm.json, cam.json to the two Effort rows' points (effort_src.json) and one line per fatigue row (results.json). No solve.

    python -m docs.ballistics.shot_ring.result

Loads: the page's design shot (rows.json `design_case`), which no run of the 190 gr crowds reaches. Root over limb end and every counting factor are nine-in-ten ratios of the 190 gr crowd at the stiff cord.
Riser: the R3 corner the twin still shows; the R6 of his CAD beside it. Rear holder: HOLDER-PINHOLE's shot solve, taken in proportion to the push (no new solve). Simulated on assumed inputs."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from docs.ballistics.shot_ring import count as C
from docs.ballistics.shot_ring import holder as Ho

HERE = Path(__file__).resolve().parent
J = lambda p: json.loads((C.REPO / p).read_text(encoding="utf-8"))  # noqa: E731
L = dict(Ts_N=1520.0, clamp_N=1720.0, axle_N=2020.0, Tp_N=940.0)


def main() -> None:
    root, arm, cam = (json.loads((HERE / f).read_text(encoding="utf-8")) for f in ("root.json", "arm.json", "cam.json"))
    rows = {r["id"]: r for r in J("px2_twin/effort/rows.json")["rows"]}
    still, sp = root["crowds"]["190stiff, still"], root["riser"]
    end, push = 2 * still["limb_end"]["peak"]["p90"], 2 * still["riser_gets"]["peak"]["p90"]
    up = L["clamp_N"] / end
    R3 = "window corner by the body, R3, mesh b"
    hold = J("docs/cad/CAD-RESYNC-BOW/effort_src.json")["holder"]
    src = dict(label="simulated on assumed inputs", note="limb end's load of a shot at which the limbs' root gives the push the stress is for; per side; docs/ballistics/shot_ring/result.py",
               root_over_limb_end=round(push / end, 4),
               riser=dict(shot_clamp_N=round(end, 1), root_push_N=round(push, 1), window_MPa=sp["190stiff, still"][R3]["peak_MPa"]["p90"]),
               holder=dict(shot_clamp_N=round(hold["shot_clamp_N"] * end / push, 1), root_push_N=hold["shot_clamp_N"], shot_fatigue_eq_MPa=hold["shot_fatigue_eq_MPa"]))
    k = {n: src[n][s] / src[n]["shot_clamp_N"] for n, s in (("riser", "window_MPa"), ("holder", "shot_fatigue_eq_MPa"))}
    src["table"] = {"riser": dict(shot=round(k["riser"] * L["clamp_N"] / C.F75, 3)), "rear_holder": dict(shot=round(k["holder"] * L["clamp_N"] / C.F75, 3))}
    (HERE / "effort_src.json").write_text(json.dumps(src, indent=1) + "\n", encoding="utf-8", newline="\n")

    out = dict(label="simulated on assumed weight and damping; u at the page's design shot; at once, then every swing counted: following at once, ringing at 2 % (likely) and 5 % damping", loads_N=L, rows={})
    f = lambda x: None if x is None else round(float(x), 2)  # noqa: E731

    def put(n, now, at_once, two, five, note=""):
        out["rows"][n] = dict(u=f(now), counted_at_once=f(at_once), counted_ringing_2=f(two), counted_ringing_5=f(five), note=note)
    for s in ("window corner by the body, R3, mesh b", "window corner by the body, R6, mesh b", "neighbour window's corner, R3, mesh d", "neighbour window's corner, R6, mesh d"):
        put("riser, " + s.split(", mesh")[0], *(up * v / C.F75 for v in (sp["190stiff, still"][s]["peak_MPa"]["p90"], *(sp[f"190stiff, {c}"][s]["one_pull_MPa"]["p90"] for c in ("still", "2", "5")))))
    s = "front 5 mm pin's hole, R6, mesh a"      # the post's push, which does not grow with the shot
    put("riser, front 5 mm pin's hole (no row)", *(v / C.F75 for v in (sp["190stiff, still"][s]["peak_MPa"]["p90"], *(sp[f"190stiff, {c}"][s]["one_pull_MPa"]["p90"] for c in ("still", "2", "5")))))
    _, on, off = Ho.read(Ho.OLD["804 N, rim 0.25"][0])
    i = np.argsort(-Ho.row(None, on, off))[:150]
    q = [np.percentile([Ho.counted(r["riser_gets"] * up / 804.0, on[i], off[i]).max() for r in C.runs(c, "190stiff").values()], 90) for c in ("still", "2", "5")]
    put("rear_holder_fatigue", src["table"]["rear_holder"]["shot"], *q, "solve at 804 N per limb carried on in a straight line to the design shot")
    a = {z: arm["lip"]["crowds"]["190stiff"][z] for z in ("0.02", "0.05")}
    u = lambda i, x=1.0: (rows[i].get("offset", 0.0) + rows[i]["k"] * L[rows[i]["load"]] * x) / rows[i]["allowable"]  # noqa: E731
    for i, z in (("tensioner_hole_edge_fatigue", "knob hole's edge under the washer"), ("cableknob_m8_fatigue", "knob, groove"), ("knob_screw_m8_fatigue", "screw, thread by the nut")):
        put(i, u(i), u(i, a["0.02"][z]["swing_factor_if_it_followed_at_once"]), *(u(i, a[d][z]["swing_factor"]) for d in a), "only the cable's share grows")
    z = "rear corner, top (the judged spot)"
    once = arm["lip"]["crowds"]["190stiff"]
    cable = once["cable_one_pull_N"]["p90"] / once["cable_N"]["p90"]
    i = "tensioner_rear_corner_fatigue"
    put(i, u(i), u(i, cable), *(u(i, a[d][z]["one_pull_MPa"] / a[d][z]["at_once_MPa"]) for d in a))
    more = L["Ts_N"] / once["cable_N"]["p90"]
    for z in ("low edge", "low edge, at the ledge"):
        put(f"tensioner, {z} (no row), at the runs' own cable load", a["0.02"][z]["at_once_MPa"] / C.F75, a["0.02"][z]["at_once_MPa"] * cable / C.F75, *(a[d][z]["u_counted"] for d in a))
        put(f"tensioner, {z} (no row), brought up to {L['Ts_N']:.0f} N", *(more * v for v in (a["0.02"][z]["at_once_MPa"] / C.F75, a["0.02"][z]["at_once_MPa"] * cable / C.F75, *(a[d][z]["u_counted"] for d in a))))
    c = {d: cam["cam"][f"190stiff, cable post, all round it, {d}"]["whole shot"] for d in a}
    i = "cam_cable_foot_fatigue"
    put(i, u(i), u(i, c["0.02"]["counted_at_once"]), *(u(i, c[d]["counted_swinging"]) for d in a))
    c = {d: cam["cam"][f"190stiff, string post, all round it, {d}"]["whole shot"] for d in a}
    i = "cam_post_neck_fatigue"
    put(i, u(i), u(i, c["0.02"]["counted_at_once"]), *(u(i, c[d]["counted_swinging"]) for d in a), "NOT SETTLED: the string's short spikes may be the bow model's own cord pieces")
    ax = still["axle"]["one_pull"]["p90"] / still["axle"]["peak"]["p90"]
    g = cam["clamp"]
    put("axle_pin_limbs_fatigue", u("axle_pin_limbs_fatigue"), None, *(u("axle_pin_limbs_fatigue", ax * g[f"factor, {d}"]["axle_MPa"] / g["factor, 0.02"]["axle_MPa"]) for d in a), "already solved in time; the axle load's own count on top")
    put("limbclamp_round_fatigue", u("limbclamp_round_fatigue"), u("limbclamp_round_fatigue", ax), *(u("limbclamp_round_fatigue", ax * g[f"factor, {d}"]["couple_on_bore_Nmm"]) for d in a), "at most: as if all of the clamp's rocking counted")
    out["string_peak_190stiff_N"] = still["string"]["peak"]["p90"]
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(src))
    for n, r in out["rows"].items():
        print(f"| {n} | {r['u']} | {r['counted_at_once']} | {r['counted_ringing_2']} / {r['counted_ringing_5']} | {r['note']} |")


if __name__ == "__main__":
    main()
