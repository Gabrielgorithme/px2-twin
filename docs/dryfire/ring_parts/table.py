"""PARTS-RING: the table. Every active Effort row that carries a dry-fire load gets a line: "follows at once", or its factor at 2 % damping (likely) and 5 %. Needs the other scripts' json files.

    python <folder>/table.py            from the repository's root -> results.json, and the table for README.md on the screen

Riser and rear holder: POST-SWING's own numbers, typed in below, whatever this branch's Effort rows say. Simulated on assumed weight and damping."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOAD = dict(Tp_N=3100.0, Ts_N=5050.0, axle_N=4750.0, clamp_N=4080.0)
# u now, u ringing at 2 %, at 5 %: docs/handoffs/POST-SWING.md and docs/dryfire/swing/posts/README.md, the bow's body held still
POST_SWING = {"riser_window_end": (0.91, 1.12, 1.09), "rear_holder_dry": (0.66, 0.85, 0.83)}
LIMB_END = 4188 / 4082                                                              # limb end's push with the riser's give over without, nine in ten: posts/gives.json, `riser`
J = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))  # noqa: E731


def main():
    rows = json.loads(Path("px2_twin/effort/rows.json").read_text(encoding="utf-8"))
    rows = rows if isinstance(rows, list) else rows.get("rows", rows)
    rows = rows if isinstance(rows, list) else list(rows.values())
    parts, clamp, te, lip, grip = J("parts.json"), J("clamp.json"), J("tensioner.json")["spots"], J("swing_lip.json")["cases"], J("swing_grip.json")["cases"]
    cam = parts["cam"]["spots"]
    post, h1, hole, rest = (cam[k] for k in ("string post, all round it", "cable post, all round it", "cable post, wall of its hole", "rest of the cam"))
    couple = clamp["one-piece clamp's own dry fire, at 4750 N"]
    own = [max(parts[f"limb clamp on its limb, {h} held"][d]["slot's walls at the mouth"][z] for h in ("both faces", "one face") for d in ("into the limb", "along the limb")) for z in ("0.02", "0.05")]
    F = {}                                                                         # id: (2 % damping, 5 %, why)

    def f(ids, a, b, why):
        for i in ids.split():
            F[i] = (a, b, why)
    f("cam_post_neck cam_post_foot_cf cam_post_lug_cf", post["0.02"]["all_60_ms"], post["0.05"]["all_60_ms"], "NOT KNOWN, 1.03 to 1.7: see string_post_not_bounded")
    f("cam_cable_foot cam_h1_groove_cf", h1["0.02"]["all_60_ms"], h1["0.05"]["all_60_ms"], "cam's lobe swings at 5 to 9 kHz, cable rises in 0.46 ms")
    f("cam_h1_hole_wall_cf", hole["0.02"]["all_60_ms"], hole["0.05"]["all_60_ms"], "same")
    f("cam_h1_lobe_cf", rest["0.02"]["all_60_ms"], rest["0.05"]["all_60_ms"], "same")
    f("cam_bore_sleeve_bearing cam_bore_shear_out cam_bore_hub_groove_wall cam_needle_bearing", 1.0, 1.0, "follows at once: the load is the push at the bore itself; the cam's bounce on its axle is in it")
    f("axle_pin_limbs", 1.0, 1.0, "judged in time already (clamp's rocking in it); alone about 30 kHz")
    f("limbclamp_round limbclamp_dent_edge", couple["factor, couple_on_bore"]["0.02"], couple["factor, couple_on_bore"]["0.05"], "axle's push follows at once; at most, if all of the clamp's rocking counts")
    m = couple["factor, couple_on_limb"]
    f("limbclamp_slot_wall limbclamp_exit_edge limbclamp_end_wall limb_end_face_bearing", LIMB_END * m["0.02"] * own[0], LIMB_END * m["0.05"] * own[1], "riser's give, clamp's rocking and its own bending, all three at their highest")
    f("primary_string_eye cable_eye", 1.0, 1.0, "follows at once: the cords are the moving masses of the bow model")
    top = [lip[z]["spots"]["rear corner, top (the judged spot)"] for z in ("2 %", "5 %")]
    f("tensioner_rear_corner", *(t["swinging_MPa"] / t["at_once_MPa"] for t in top), "arm at 470, 1490, 2050 Hz; its top hardly feels it")
    k, s = te["knob, groove"]["factor"], te["screw, thread by the nut"]["factor"]
    f("cableknob_m8", k["0.02"]["p90"], k["0.05"]["p90"], "on the arm; only the cable's share grows")
    f("knob_screw_m8_core", s["0.02"]["p90"], s["0.05"]["p90"], "on the arm; only the cable's share grows")
    out = []
    for r in rows:
        if not r.get("active") or r.get("bolt_only") or r["load"] not in LOAD:
            continue
        if r["id"] in POST_SWING:
            u, a, b = POST_SWING[r["id"]]
            out.append(dict(row=r["id"], u_now=u, factor_2=round(a / u, 2), factor_5=round(b / u, 2), u_2=a, u_5=b, why="POST-SWING: on the riser's own spring, body held still"))
            continue
        q, off = LOAD[r["load"]], r.get("offset", 0.0)
        u = lambda x: (off + r["k"] * (q * x) ** r.get("n", 1.0)) / r["allowable"]  # noqa: E731, B023
        a, b, why = F.pop(r["id"])
        out.append(dict(row=r["id"], u_now=round(u(1), 3), factor_2=round(a, 2), factor_5=round(b, 2), u_2=round(u(a), 2), u_5=round(u(b), 2), why=why))
    assert not F, F
    assert all(i in [o["row"] for o in out] for i in POST_SWING)
    extra = []
    for z, n in (("low edge", "tensioner, rear corner's low edge"), ("low edge, at the ledge", "same edge, at the CAD's 0.2 mm ledge")):
        a, b = lip["2 %"]["spots"][z], lip["5 %"]["spots"][z]
        extra.append(dict(row=n, u_now=round(a["at_once_MPa"] / 460, 2), factor_2=round(a["swinging_MPa"] / a["at_once_MPa"], 2), factor_5=round(b["swinging_MPa"] / b["at_once_MPa"], 2), u_2=a["u"], u_5=b["u"],
                          grip_u_2=grip["2 %"]["spots"][z]["u"], grip_u_5=grip["5 %"]["spots"][z]["u"], why="held at the riser's lip; the arm's end bobs at 470 Hz"))
    extra += [dict(row="riser, neighbour window's corner", u_now=0.82, factor_2=1.22, factor_5=1.20, u_2=1.00, u_5=0.98, why="POST-SWING, body held still"),
              dict(row="riser, 10 mm hole", u_now=0.55, factor_2=None, factor_5=1.25, u_2=None, u_5=0.69, why="POST-SWING, body held still"),
              dict(row="limb post, upper", u_now=0.77, factor_2=1.0, factor_5=1.0, u_2=0.77, u_5=0.77, why="follows at once: 10.9 kHz, load rises in 4 ms"),
              dict(row="limb post, lower", u_now=0.74, factor_2=1.0, factor_5=1.0, u_2=0.74, u_5=0.74, why="follows at once"),
              dict(row="front limb holder", u_now=0.83, factor_2=1.0, factor_5=1.0, u_2=0.83, u_5=0.83, why="follows at once: over 100 kHz on its seat, load rises in 1.5 ms or more")]
    res = dict(label="simulated on assumed weight and damping; 2 % is the likely damping, 5 % the kind one", loads_N=LOAD, rows=out, not_in_effort=extra,
               string_post_not_bounded="the string's saved history has steps as short as its own sampling; if they are the bow model's own, the factor is near the first pull's 1.03; if they are real, a mass on a spring at the post's 20 kHz "
               "makes 1.4 (5 %) to 1.7 (2 %) of them and still 1.25 at 60 kHz (hist.json). The mark on the cam is accepted either way",
               no_dry_load="limb strain, crown, carriage, slider, nut, sear, trigger, rear pin: the string has left them; what the loose string hits is DRYFIRE-HITS")
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in extra + out:
        print(f"| {r['row']} | {r['u_now']:.2f} | {r['factor_2']} / {r['factor_5']} | {r['u_2']} / {r['u_5']} | {r['why']} |")


if __name__ == "__main__":
    main()
