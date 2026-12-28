"""FEWER-SCREWS, hand calculations on simulated loads.   python -m docs.fe.fewer_screws.hand   -> hand.json
Assumed throughout: friction and tightening spread of an M4 at 2.4 N.m (2690 to 4100 N, HOLDER-THREAD), bond 6.5 MPa, 12.9 = 1100, 8.8 = 640 MPa."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "front_results.json").read_text(encoding="utf-8"))
AS, D2, D3, P = 8.78, 3.545, 3.141, 0.7


def screw(key, holder_mm, length=8.0):
    """One of the holder's M4: worst added pull from the contact solve on top of the hardest tightening; thread it needs in the riser."""
    st = R[key]["steps"]
    n = st[0]["screw"]["pull_N"]
    add = max(s["screw"]["pull_N"] for s in st[1:]) - n
    swing = max(s["screw"]["pull_N"] for s in st[2:]) - min(s["screw"]["pull_N"] for s in st[1:])
    top = 4100.0
    mu = (2400 / top - 0.16 * P - 0) / (0.578 * D2 + 0.5 * 5.5)          # same friction in the thread and under the head
    tau = 16 * top * (0.16 * P + 0.578 * D2 * mu) / (math.pi * D3 ** 3)
    tight = math.hypot(top / AS, math.sqrt(3) * tau)
    work = math.hypot((top + add) / AS, math.sqrt(3) * tau / 2)          # half the twist stays in use (VDI 2230)
    into = length - holder_mm
    use = into - 0.35 - 0.35                                              # countersunk mouth, the screw's own chamfer
    strip = (top + add) / (0.875 * math.pi * 4 * use)
    return dict(push_per_cushion_N=st[-1]["push_N"], added_pull_N=add, pull_range_rest_to_worst_N=round(swing), clamp_left_at_3059N=min(s["screw"]["clamp_under_holder_N"] for s in st[1:]),
                stress_MPa=round(max(tight, work)), u_12_9=round(max(tight, work) / 1100, 2), u_8_8=round(max(tight, work) / 640, 2),
                fatigue_amplitude_MPa=round(swing / 2 / AS, 1), into_riser_mm=into, thread_used_mm=round(use, 2), thread_u=round(strip / (0.577 * 460), 2))


def main():
    out = {"label": "hand calculation on simulated loads"}
    for k, t, long in (("today:both:2690:el26:a", 2.5, 8.0), ("today:both:2690:el52:a", 2.5, 8.0), ("pock3_two:both:2690:el52:a", 4.5, 10.0)):
        if k in R:
            out["M4 of the front holder, " + k] = screw(k, t, long)
    one = next((R[k] for k in R if k.startswith("mid2_one:both")), None)
    if one:
        s = one["steps"][-1]
        e = 2 * 0.5 * s["push_N"] * s["limb_mm"] / 1000
        out["one screw breaks"] = dict(energy_in_cushions_J=round(e, 2), thrown_g=12.0, speed_m_s=round(math.sqrt(2 * e / 0.012), 1),
                                       turns_until_the_cushions_let_go=round(s["limb_mm"] / P, 1), note="holder 7075, head and half shank, two cushions: about 12 g; all the energy taken as speed: upper bound")
    F = 1720.0                                                             # N on the front lock, worst of 30 dry fires, the lock taking it alone: docs/handoffs/DRYFIRE-HITS.md
    out["front pin 3 x 24"] = dict(load_N=F, shear_MPa=round(F / 2 / (math.pi * 1.5 ** 2) * 4 / 3), u_shear=round(F / 2 / (math.pi * 1.5 ** 2) * 4 / 3 / 800, 2),
                                   u_pressure_lock_6061=round(F / (3 * 7) / 276, 2), u_pressure_plates_7075=round(F / 2 / (3 * 4) / 460, 2),
                                   u_tear_out_lock=round(F / (2 * 3.0 * 7) / (0.577 * 276), 2), same_on_one_M3_core_MPa=round(F / 2 / 5.03), clamp_of_the_M3_left_N=round(1000 / (0.2 * 3)),
                                   bond_each_end_N=round(math.pi * 3 * 1.5 * 6.5))
    (HERE / "hand.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
