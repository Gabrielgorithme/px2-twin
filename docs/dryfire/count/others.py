"""DRYFIRE-COUNT steps 4 and 5: cords, axle, screws, bearing: dry fires by hand formulas from sourced data. Reads ring.json; writes others.json.

    python -m docs.dryfire.count.others

Cords. Humeau et al. 2018 (Polymer Testing 65, fig. 3.3; Dyneema SK78 rope, pull from 10 % to 100 % at 0.1 and 1 Hz, 23 C, broke at the clamps by rubbing):
log10 N = 6.5 - 0.0033 s (MPa), measured from 580 to 1380 MPa, with 2000 MPa as the fibre's strength, so N = 10^(6.5 - 6.6 f), f = pull / strength.
Beyond f 0.69 this is stretched past its data; at f = 1 it gives 0.8, so it meets the plain break. Read N as within a factor of 5 either way (assumed).
Normal shots (STRING-SWING): nine tenths of the damage in the first count came from swings under 0.29 of the strength, where nothing was measured
and the straight line gives 3 million cycles even at no pull. So two readings: `line` as printed, and `power`, the line down to 0.29 and below it
a power law with the line's own slope there (4.4). Neither is measured there.
4660 N for the string is 3091 x 7200 / 4777: the same doubt as for the cable (assumed).
Axle. 1780 MPa is AXLE-BEND's 1696 at 4535 N, carried to 4750 N. The clamp contact solve's 2258 (settle/parts_fe.json) is real bending too, not a
contact edge, but of a clamp that leans freely: by hand F/2 x (21.6 - 1.5) mm = 2250 MPa. The limb holds the clamp and takes the difference
(AXLE-BEND `hand_check` 2149 against 1696 MPa at 4535 N). `limb gives no help` keeps it as a bound the real bow can't reach. Steel through two points: breaks at 5350 MPa in one pull (AXLE-BEND, ASP23), and 25 000 cycles from zero at 951.6 (low, ground surface, HSS-FATIGUE's
allowable) or 1300 (likely, test bars of the sister steel at R 0.1).
Screws. VDI 2230: 0.85 (150 / d + 45) MPa of amplitude at 2e6 cycles, slope 3 (rolled before hardening), on the thread core's stress.
Bearing. Palmgren's line-contact dent grows with the load to about the 3rd power (assumed), from 1/10 000 of the 1.5 mm needle at C0 1950 N."""
from __future__ import annotations

import json
import math

import numpy as np

from docs.dryfire.count.life import HERE, history, load, rainflow


def swings(x: np.ndarray) -> list[tuple[float, float]]:
    """(peak, count) of every swing over 5 % of the highest."""
    return [(float(x[h]), n) for lo, h, n in rainflow(x) if x[h] - x[lo] > 0.05 * x.max()]


F0 = 580 / 2000  # lowest pull measured, share of strength


def cycles(f: float, below: str) -> float:
    if f >= F0 or below == "line":
        return 10 ** (6.5 - 6.6 * f)
    return 10 ** (6.5 - 6.6 * F0) * (F0 / f) ** (6.6 * F0 * math.log(10))


def cord(peaks, strength: float, below: str = "line") -> float:
    d = sum(n / cycles(p / strength, below) for p, n in peaks)
    return float(f"{1 / d:.3g}") if peaks[0] and max(p for p, _ in peaks) < strength else 0.0


def main() -> None:
    ring = load("ring.json")
    out = {"label": "assumed strengths, sourced curves, simulated loads", "cable": {}, "string": {}}
    runs = {"low 4740 N, EA 272": "dry fire, softer cord EA 272", "likely 5050 N": "dry fire, likely", "high 5350 N": "dry fire, high corner"}
    for nm, r in runs.items():
        h = history(ring[r])
        k = dict(col=1, S=(4777, 5050, 5500, 5940, 6500, 7200, 8000)), dict(col=2, S=(3091, 3500, 4000, 4660))
        for key, q in zip(("cable", "string"), k):
            p = swings(h[:, q["col"]])
            out[key][nm] = {"highest pull N": round(max(a for a, _ in p)), "dry fires to a break, by real strength N": {str(s): cord(p, s) for s in q["S"]}}
    h = history(ring["dry fire, likely"])
    p = swings(np.r_[h[h[:, 0] < 9.0, 2], 0.0])
    out["string"]["likely 5050 N, first swing only"] = {"highest pull N": round(max(a for a, _ in p)), "dry fires to a break, by real strength N": {str(s): cord(p, s) for s in (3091, 3500, 4000, 4660)}}
    h = history(ring["shot 190 gr"])
    for key, col, S in (("cable", 1, (4777, 7200)), ("string", 2, (3091, 4660))):
        p = swings(h[:, col])
        out[key]["normal shot"] = {"highest pull N": round(max(a for a, _ in p))} | {
            f"shots to a break, by real strength N, {b}": {str(s): cord(p, s, b) for s in S} for b in ("line", "power")} | {
            "share of the line's damage from pulls nobody measured": {str(s): round(sum(n / cycles(a / s, "line") for a, n in p if a / s < F0) / sum(n / cycles(a / s, "line") for a, n in p), 2) for s in S}}
    ax = swings(history(ring["dry fire, likely"])[:, 3])
    top = max(a for a, _ in ax)
    out["axle"] = {}
    for nm, s, ref in (("low", 1860.0, 951.6), ("likely", 1780.0, 1300.0), ("high", 1700.0, 1300.0), ("limb gives no help", 2250.0, 1300.0)):
        b = math.log(5350 / ref) / math.log(25000)
        out["axle"][nm] = dict(stress_MPa=s, slope=round(1 / b, 2), dry_fires=float(f"{1 / sum(n / (5350 / (s * a / top)) ** (1 / b) for a, n in ax):.3g}"))
    out["screws"] = {}
    cab = swings(history(ring["dry fire, likely"])[:, 1])
    for nm, d, s in (("shoulder screw M8, thread core 396 MPa", 8, 396.0), ("mount screws M4, 0.68 of yield 1080 in shear with twist, taken as tension", 4, 0.68 * 1080)):
        sa = 0.85 * (150 / d + 45)
        out["screws"][nm] = dict(amplitude_at_2e6=round(sa, 1), dry_fires=float(f"{1 / sum(n / (2e6 * (sa / (s * a / 5050 / 2)) ** 3) for a, n in cab):.3g}"))
    q = 4750 / 1950
    out["bearing"] = dict(load_over_static_rating=round(q, 2), dent_um_one_fire=round(0.15 * q**3, 2), note="dent rule assumed; cracking of the needles or cup: no data")
    (HERE / "others.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
