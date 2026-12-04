"""TENS-ROOT: mesh convergence for one geometry and knob position, by local halving around the peaks.

Level 0: h 0.6 mm over the root box (x -219.5..-196.5, y 9..22), 1.6 far away. Level k >= 1: level 0 plus balls of
radius 3.0 / 1.5 / 0.75 mm and size 0.3 / 0.15 / 0.075 mm (each level keeps the coarser balls) centred on the largest
root peaks of the previous level (both load directions, up to 5 points 1.5 mm apart). Each level runs in its own
process (memory); results go to docs/tens_root/fe_runs.jsonl.

    python docs/tens_root/converge.py <series name> [levels] [support]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
OUT = HERE / "fe_runs.jsonl"
JOBS = ROOT / "scratch" / "tens_root" / "jobs"
LEVELS = [(None, None), (3.0, 0.3), (1.5, 0.15), (0.75, 0.075)]

KNOBS = {  # knob centre B(x, y) and cable direction knob -> cam (brace = after-shot peaks, rear stop), TENS-OPT
    "a": ([-188.187, 27.677], {"brace": [0.7213, 0.6926], "rear stop": [0.8826, 0.4701]}),
    "b": ([-190.5, 38.5], {"brace": [0.7533, 0.6577], "rear stop": [0.9213, 0.3889]}),
    "c": ([-196.9545, 39.9895], {"brace": [0.7703, 0.6377], "rear stop": [0.9334, 0.3588]}),
}


def series(name):
    """name: '<geometry>@<knob>', geometry one of geom.SPECS."""
    import geom
    g, k = name.split("@")
    return (OCC[g] if g in OCC else geom.SPECS[g]), KNOBS[k]


# the redesigned roots on the exact OCC geometry (geom_occ.py; parameters over geom_occ.DEFAULT)
OCC = {
    "N4": {"occ": {}},  # O4: solid root y0 13.9 .. y1 19.5, r_in 1.6, r_out 1.5
    "N4w": {"occ": {"y1": 21.0}},  # same, outer face y 21.0 (a thicker root)
    "N5": {"occ": {"x_rear": -222.4, "r_plan": 1.1}},  # O5: the root carried rearward to x -222.4
    "N4n": {"occ": {"nose_r": 9.45}},  # N4 with the wing nose R9.45 about the slot (6.4 mm ligament, TENS-OPT section 10)
}


def peaks_of(rec, n=5, sep=1.5, regions=("root",)):
    pts = []
    for c in rec["cases"].values():
        for reg in regions:
            for p in c["regions"][reg][:3]:
                pts.append((p["vm"], p["at"]))
    pts.sort(key=lambda q: -q[0])
    out = []
    for v, a in pts:
        if all(sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5 > sep for b in out):
            out.append(a)
        if len(out) == n:
            break
    return out


def main():
    sys.path.insert(0, str(HERE))
    name = sys.argv[1]
    nlev = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    support = sys.argv[3] if len(sys.argv) > 3 else "clamp"
    spec, (knob, dirs) = series(name)
    JOBS.mkdir(parents=True, exist_ok=True)
    balls, prev = [], None
    for lev in range(nlev):
        r, h = LEVELS[lev]
        if lev > 0:
            balls = balls + [[*a, r, h] for a in peaks_of(prev)]
        tag = f"{name}|{support}|L{lev}"
        job = dict(tag=tag, series=name, level=lev, geometry=spec, knob=knob, dirs=dirs, h_root=0.6, balls=balls,
                   support=support, out=str(OUT))
        done = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines()] if OUT.exists() else []
        done = [r for r in done if r["job"]["tag"] == tag and r["job"]["balls"] == balls]
        if not done:  # each (series, support, level) is solved once; a re-run reuses it
            jp = JOBS / (tag.replace("|", "_").replace("@", "_") + ".json")
            jp.write_text(json.dumps(job), encoding="utf-8")
            subprocess.run([sys.executable, str(HERE / "root_fe.py"), str(jp)], check=True)
            done = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines()]
            done = [r for r in done if r["job"]["tag"] == tag]
        prev = done[-1]


if __name__ == "__main__":
    main()
