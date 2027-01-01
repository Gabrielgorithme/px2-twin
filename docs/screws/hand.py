"""SCREW-HEADS, hand calculations.   python -m docs.screws.hand   -> hand.json
Friction 0.10 to 0.20 (assumed, VDI 2230's usual range), thread and cone alike; torque held to the value given. Limits: 10.9 = 940 MPa yield,
7075-T6 = 460 MPa (shear 0.577 of it). A countersunk head turns on a cone: its friction arm is divided by sin 45."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES = {"M3": dict(P=0.5, d2=2.675, d3=2.387, As=5.03, d=3.0, head=6.0, hole=3.2), "M4": dict(P=0.7, d2=3.545, d3=3.141, As=8.78, d=4.0, head=8.0, hole=4.3)}


def tighten(size, T, mu):
    s = SIZES[size]
    arm = (s["head"] + s["hole"]) / 4 / math.sin(math.pi / 4)
    F = 1000 * T / (0.16 * s["P"] + 0.578 * s["d2"] * mu + arm * mu)
    tau = 16 * F * (0.16 * s["P"] + 0.578 * s["d2"] * mu) / (math.pi * s["d3"] ** 3)
    return F, tau


def screw(size, T, thread_mm, added=0.0, shank=None):
    """shank: FE stress in the shank with bending, and the pull it was solved at; scaled by adding the difference in pull."""
    s, out = SIZES[size], dict(torque_Nm=T)
    for n, mu in (("low friction 0.10", 0.10), ("middle 0.14", 0.14), ("high friction 0.20", 0.20)):
        F, tau = tighten(size, T, mu)
        sig = (F + added) / s["As"] if shank is None else shank[0] + (F + added - shank[1]) / s["As"]
        out[n] = dict(clamp_N=round(F), stress_MPa=round(max(math.hypot(F / s["As"], math.sqrt(3) * tau), math.hypot(sig, math.sqrt(3) * tau / 2))))
    F = out["low friction 0.10"]["clamp_N"]
    out["u_10_9"] = round(out["low friction 0.10"]["stress_MPa"] / 940, 2)
    strip = (F + added) / (0.875 * math.pi * s["d"] * thread_mm)
    out |= dict(thread_mm=thread_mm, thread_MPa=round(strip), thread_u=round(strip / (0.577 * 460), 2))
    return out


def main():
    f = json.loads((HERE / "front_flush.json").read_text(encoding="utf-8"))
    out = {"label": "hand calculation; friction assumed, loads simulated"}
    k = "p7c:both:3600:el52:a"
    st = f[k]["steps"]
    last = st[-1]["screw"]
    out["front holder, M3 x 10 countersunk"] = dict(from_solve=k, **screw("M3", 1.5, 4.7 - 0.7, last["pull_N"] - st[0]["screw"]["pull_N"], (last["shank_MPa_with_bending"], last["pull_N"])))
    q = (last["shank_MPa_with_bending"] - st[1]["screw"]["shank_MPa_with_bending"]) / 2
    lim = 0.85 * (150 / 3.0 + 45)                                          # VDI 2230, rolled thread, endless life; 25 000 shots allow more
    out["front holder, M3 x 10 countersunk"] |= dict(shot_swing_plus_minus_MPa=round(q, 1), fatigue_limit_MPa=round(lim), fatigue_u=round(q / lim, 2))
    b = screw("M3", 1.0, 2.0 - 0.35)
    F = b["low friction 0.10"]["clamp_N"]
    wall, deep, r, rh = 3.68 - 3.1, 1.5, 3.1, 1.6                          # hole to plate edge 3.68 (CAD mesh), countersink 6.2 across in the 2 mm plate
    area = (wall + 3.68 - rh) / 2 * deep + (2 - deep) * (3.68 - rh)
    hoop = F / (2 * math.pi) * 1.0                                         # 45 degree cone without friction: outward push per mm x radius
    b |= dict(metal_to_plate_edge_mm=round(wall, 2), ring_section_mm2=round(area, 2), ring_pull_MPa=round(hoop / area), ring_u_with_bending_x3=round(3 * hoop / area / 460, 2),
              cone_pressure_MPa=round(F / (math.pi * (3.0 ** 2 - rh ** 2))), note="x3: bending and crowding at the thin side, assumed upper factor")
    out["bow body, M3 x 25 countersunk through 2 mm plates"] = b
    F, tight, As = 4100.0, 594.0, SIZES["M4"]["As"]                        # hardest tightening at 2.4 N.m and its stress: docs/fe/fewer_screws/hand.json
    rows = json.loads((HERE / "rear_flush.json").read_text(encoding="utf-8"))
    fire = lambda k: rows[k]["steps"]["fire"]  # noqa: E731
    shank = lambda q: max(q["zones"][n + " screw's shank, bending included, no twist"]["MPa"] for n in ("front", "rear"))  # noqa: E731
    most = lambda q: max(v["tension_N"] for v in q["screws"].values())  # noqa: E731
    r, soft, ring = fire("dry:4300:100LR30:low"), fire("dry:2600:100LR30:low"), fire("ring:2600:100LR30B30:low1")
    # the hardest tightening was solved at the older dry fire only: what the ringing one adds at 2.5 kN is added on top
    bend = shank(r) + shank(ring) - shank(soft)
    twist = math.sqrt(tight ** 2 - (F / As) ** 2)
    pull = most(r) + most(ring) - most(soft)
    out["rear holder, M4 x 10 low head 10.9"] = dict(tight_MPa=tight, ringing_dry_fire_MPa=round(math.hypot(bend, twist / 2)), u_10_9=round(max(tight, math.hypot(bend, twist / 2)) / 940, 2),
                                                     pull_N=round(pull), head_strength_80pct_N=round(0.8 * 1040 * As), head_u=round(pull / (0.8 * 1040 * As), 2), into_riser_mm=7.3, hole_mm=8.1)
    (HERE / "hand.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
