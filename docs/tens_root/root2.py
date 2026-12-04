"""TENS-ROOT2: FE jobs for the redesigned Tensioner (N4's solid root with its front corner made real, and the wing
fixed at the end of the take-up leg), on the exact OCC geometry (geom_occ.py), solved by root_fe.py.

Root fix common to every series (`ROOT_FIX`): the lower block's front face moved back from x -201.5 to -203.5 so the
r_in fillet has a plate ledge >= 0.7 mm everywhere (in N4 its toe ran past the plate's front edge at y 12.4: the
knife edge TENS-ROOT found singular), its concave plan corner R3.0 and r_in 1.5 (one Ø6 R1.5 corner-radius cutter
makes r_in, r_out and that corner). Its convex plan corner (x_low, y0) stays sharp in the model (a convex edge; a
rounded R2.0 variant left 0.05 mm facets in the fillet chain and HXT failed on self-intersecting facets).

Wing options (TENS-ROOT section 7 item 2), each at (c) with the load-model variants on the same mesh:
- W0: TENS-OPT's force-line wing as is (nose R7.45 about F, C, L), the N4 reference with the root fix;
- Wg: nose R9.45 about the whole slot (TENS-OPT section 10: 6.4 mm of ligament everywhere);
- WL: nose grown about the leg end only (R7.45 about F and C, R9.45 about L);
- Ws: shorter take-up leg, 2.5 mm instead of 5.0 (nose R7.45).
Load cases (per kN of cable): (c) brace (154 gr shot), (c) rear stop, (c) brace with a stiff flange and washer
(contact pressure ~ distance along d: the check of the couple's load model asked by TENS-ROOT section 7), (c) brace
with a large washer (DIN 9021 M6, OD 18: R 9.0), and on the final series (b) brace and rear stop.

    python docs/tens_root/root2.py <series> [levels]   -> docs/tens_root/fe_runs2.jsonl
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
OUT = HERE / "fe_runs2.jsonl"
JOBS = ROOT / "scratch" / "tens_root2" / "jobs"
LEVELS = [(None, None), (3.0, 0.3), (1.5, 0.15), (0.75, 0.075)]

KB, KC = [-190.5, 38.5], [-196.9545, 39.9895]
DB = {"brace": [0.7533, 0.6577], "rear stop": [0.9213, 0.3889]}
DC = {"brace": [0.7703, 0.6377], "rear stop": [0.9334, 0.3588]}
CASES_C = [dict(name="c brace", knob=KC, d=DC["brace"]),
           dict(name="c rear stop", knob=KC, d=DC["rear stop"]),
           dict(name="c brace stiff", knob=KC, d=DC["brace"], dist="stiff"),
           dict(name="c brace washer R9", knob=KC, d=DC["brace"], washer_r=9.0)]
CASES_B = [dict(name="b brace", knob=KB, d=DB["brace"]), dict(name="b rear stop", knob=KB, d=DB["rear stop"])]
# the knob down the take-up leg: 2.0 mm (a cable cut 2 mm long at the (c) end, TENS-OPT section 8) and the leg end L;
# cable direction as at C (the cam is ~150 mm away: < 1 deg change, `assumed`)
LEG_DIR = (-0.88765141, -0.46051599)
K2 = [round(KC[0] + 2.0 * LEG_DIR[0], 4), round(KC[1] + 2.0 * LEG_DIR[1], 4)]
KL = [round(KC[0] + 5.0 * LEG_DIR[0], 4), round(KC[1] + 5.0 * LEG_DIR[1], 4)]
CASES_LEG = [dict(name="c leg2 brace", knob=K2, d=DC["brace"]), dict(name="c leg2 rear stop", knob=K2, d=DC["rear stop"]),
             dict(name="c L brace", knob=KL, d=DC["brace"]), dict(name="c L rear stop", knob=KL, d=DC["rear stop"])]

ROOT_FIX = dict(x_low=-203.5, r_in=1.5, r_low=3.0)
SERIES = {
    "W0": dict(geom={**ROOT_FIX}, cases=CASES_C),
    "Wg": dict(geom={**ROOT_FIX, "nose_r": 9.45}, cases=CASES_C),
    "WL": dict(geom={**ROOT_FIX, "nose_r": [7.45, 7.45, 9.45]}, cases=CASES_C),
    "Ws": dict(geom={**ROOT_FIX, "leg_len": 2.5}, cases=CASES_C),
}


def add_final(name, base):
    SERIES[name] = dict(geom=SERIES[base]["geom"], cases=CASES_C + CASES_B + CASES_LEG)


for _k in ("W0", "WL", "Wg", "Ws"):
    add_final(_k + "f", _k)


def peaks_of(rec, n=6, sep=1.5, regions=("root", "wing")):
    """Refinement centres: the largest real peaks of every case but the load-model variants (stiff, large washer)."""
    pts = []
    for cn, c in rec["cases"].items():
        if "stiff" in cn or "washer" in cn:
            continue
        for reg in regions:
            for p in c["regions"][reg][:2]:
                pts.append((p["vm"], p["at"]))
    pts.sort(key=lambda q: -q[0])
    out = []
    for v, a in pts:
        if all(sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5 > sep for b in out):
            out.append(a)
        if len(out) == n:
            break
    return out


def records():
    return [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines()] if OUT.exists() else []


# a final series "<base>f" starts at L1 from its base series' L0 (same geometry; the 6-run budget of the spec), with
# extra L1 balls round the knob positions down the leg that the base's L0 did not load (EXTRA_L1)
EXTRA_L1 = [[*KL, 18.0, 4.0, 0.3]]


def main():
    name = sys.argv[1]
    nlev = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    s = SERIES[name]
    JOBS.mkdir(parents=True, exist_ok=True)
    balls, prev, lev0 = [], None, 0
    if name.endswith("f"):
        prev = [r for r in records() if r["job"]["tag"] == f"{name[:-1]}|clamp|L0"][-1]
        lev0 = 1
    for lev in range(lev0, nlev):
        r, h = LEVELS[lev]
        if lev > 0:
            balls = balls + [[*a, r, h] for a in peaks_of(prev)] + (EXTRA_L1 if lev == 1 and lev0 == 1 else [])
        tag = f"{name}|clamp|L{lev}"
        job = dict(tag=tag, series=name, level=lev, geometry={"occ": s["geom"]}, knob=KC, cases=s["cases"],
                   h_root=0.6, balls=balls, support="clamp", out=str(OUT))
        done = [r for r in records() if r["job"]["tag"] == tag and r["job"]["balls"] == balls]
        if not done:  # each (series, level) is solved once; a re-run reuses it
            jp = JOBS / (tag.replace("|", "_") + ".json")
            jp.write_text(json.dumps(job), encoding="utf-8", newline="\n")
            subprocess.run([sys.executable, str(HERE / "root_fe.py"), str(jp)], check=True)
            done = [r for r in records() if r["job"]["tag"] == tag]
        prev = done[-1]


if __name__ == "__main__":
    main()
