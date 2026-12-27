"""HOLDER-PINHOLE: HOLDER-THREAD's joint (holder_ends.py) with other pins, at both ends of the screws' tightening.

    python -m docs.dryfire.holder_pinhole.run <load>:<preload N>:<pin>:<hw>R<rim>[B<mouth>][:mu50|:free][:loose|:snug][:7075] ...      -> results.json
7075: the holder in 7075-T6, the riser's metal, instead of 6061-T6 ("u" in results.json stays on 276 MPa).
B30: 0.30 mm elements at the worst point of the pin hole's mouth too. load dry | shot (the shot is also let off again, 2 % left on); preload 2600 -> 2.69 kN, 4300 -> about 4.1 kN (HOLDER-THREAD); mu50, free: friction under the heads, as in holder_ends.py.
pin p8 (8 x 12, today's) | p8x14 (2.2 mm proud in the pocket) | p10 (10 x 12, end chamfers 2.0 mm x 15 deg assumed from ISO 8734) | p10s10, p10s15 (the same, 1.0 or 1.5 mm further
back along the limb) | p10s15r1 (the same with the holder's outer rear round R1 instead of R2: more metal behind the rear screw head) | p10new (the same,
and the pin 0.5 mm proud of the holder's face instead of 0.2 mm under it: the end chamfer leaves 2.9 mm of bearing instead of 2.2) | p10out (the same, 1.0 mm proud: 3.4 mm of bearing) | p14out (the same, 14 long: 6.5 instead of 4.5 mm in the riser) | p10cut (10 x 12 cut from longer dowel stock, the cut end with a 0.3 mm break outside and flush with the holder: 4.1 mm of bearing) | p10cutr (the same, the mouth of the holder's hole rounded R1 instead of the 0.1 mm chamfer) | p10fin (the pin he makes: 10 x 16 cut to 12, maker's end in the riser, cut end with a 0.3 mm break outside, 0.5 mm proud: the holder bears on its whole thickness); loose: the pin in real contact with the riser's hole too, not one metal with it, 0.0045 mm radial play as
if without glue; snug: the same with the play filled by the glue, which pushes but does not pull; all with their loosest H7/m6 play (9 um on the
diameter for 8 and 10 mm alike) and a 0.1 mm mouth chamfer. p10 is cut in HOLDER-CAD's export; the others are exports of the CAD part (step_of).
Loads simulated; friction 0.1, preload and yield curves assumed; results simulated."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.dryfire.holder_cad import run as C
from docs.dryfire.holder_share import model as S
from docs.dryfire.holder_share import run as SR
from tools import fe

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.json"
NEW = M.ROOT / "docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step"
OLD = C.STEP
TRIAL = M.ROOT / "scratch/hp_cad"               # exports of a scratch copy of his part with the pin hole at 10 mm and moved back (s10: 1.0 mm)
SHIFT = {"p8": 0.0, "p8x14": 0.0, "p10": 0.0, "p10s10": 1.0, "p10s15": 1.5, "p10s15r1": 1.5, "p10new": 1.5, "p10out": 1.5, "p14out": 1.5, "p10cut": 1.5, "p10cutr": 1.5, "p10fin": 1.5}
FINAL = "p10new"                                 # the pin of the saved CAD, whose export is NEW
for _p, _s in SHIFT.items():
    S.KINDS["m_" + _p] = {**S.KINDS["m8l"], "d": 10.0 if not _p.startswith("p8") else 8.0, "at": -43.0 - _s}


def step_of(pin):
    return NEW if pin in (FINAL, "p10out", "p14out", "p10cut", "p10cutr", "p10fin") else TRIAL / f"RearLimbHolder_{pin[3:]}.step" if SHIFT[pin] else OLD


def _pin(d, length, c, tip=8.3):
    return dict(d=d, lo=tip - length + c, hi=tip - c, tip=tip, r=d / 2 - c * C.TAN)


PINS = {"p8": _pin(8.0, 12, 1.6), "p8x14": _pin(8.0, 14, 1.6), "p10": _pin(10.0, 12, 2.0), "p10s10": _pin(10.0, 12, 2.0), "p10s15": _pin(10.0, 12, 2.0), "p10s15r1": _pin(10.0, 12, 2.0), "p10new": _pin(10.0, 12, 2.0, 9.0), "p10out": _pin(10.0, 12, 2.0, 9.5), "p14out": _pin(10.0, 14, 2.0, 9.5),
        "p10cut": dict(d=10.0, lo=-1.5, hi=8.2, tip=8.5, r=4.7), "p10cutr": dict(d=10.0, lo=-1.5, hi=8.2, tip=8.5, r=4.7, round=1.0),
        "p10fin": dict(d=10.0, lo=-1.0, hi=8.7, tip=9.0, r=4.7)}
C.PINS.update({k: v for k, v in PINS.items()})
_use = C._use


def use(kind, pin):
    pin = pin.removesuffix("_h7")
    _use("m_" + pin)
    S.R_DH = S.R_D + C.FIT


def build(gmsh, gaps, pin, sha, loose=False, play=C.FIT):
    """loose: the pin only touches the riser's hole, instead of one metal with it; play: radial play there (0.0045 no glue, 0 glue fills it), taken up on the hole's rear wall."""
    C.use, C.STEP = use, step_of(pin)
    occ = gmsh.model.occ
    if not loose:
        return C.build(gmsh, gaps, pin, sha)
    whole = occ.fragment

    def split(ris, rest, **k):
        w = [(v, occ.getBoundingBox(*v)) for v in rest]
        pins = [v for v, b in w if abs(b[3] - b[0] - 2 * S.R_D) < 0.01 and b[4] > 8]
        if not pins:
            return whole(ris, rest, **k)                                       # M.build's own call: no pin yet
        x = S.DOWELS["dowel middle"] + S.R_DH - S.R_D + play
        ris, _ = occ.cut(ris, [(3, occ.addCylinder(x, -6, 0, 0, 12, 0, S.R_D + play)), (3, occ.addCone(x, M.JOINT - S.CH, 0, 0, S.CH + 0.2, 0, S.R_D + play, S.R_D + play + S.CH + 0.2))])
        return whole(ris, [v for v in rest if v not in pins], **k)

    occ.fragment = split
    try:
        C.build(gmsh, gaps, pin, sha)
    finally:
        occ.fragment = whole


def loosen(c, end, play):
    """Contact of the pin in the riser's hole; its inner end (drawn only to where its chamfer starts) is held along its axis over a patch about 3 mm in radius (the glue), free to tilt."""
    x, f = S.DOWELS["dowel middle"], C.FIT
    near = [[x - S.R_D - 1, -3.6, -0.1], [x + S.R_D + 1, 4.05, S.R_D + 1]]
    c["contacts"].append(fe.contact({"cyl": [[x + f + play, 0, 0], [0, 1, 0], S.R_D + play], "tol": 0.004, "body": 1, "box": near},
                                    {"cyl": [[x + f, 0, 0], [0, 1, 0], S.R_D], "tol": 0.004, "body": 8, "box": near}, 0.1, M.K))
    c["fix"].append(fe.fix({"plane": ["y", end], "tol": 0.01, "body": 8, "box": [[x - 3.0, end - 0.1, -0.1], [x + 3.0, end + 0.1, 3.0]]}, "y"))


def main():
    for a in sys.argv[1:]:
        load, N, pin, size, *soft = a.removesuffix(":7075").split(":")
        holder = M.AL7075 if a.endswith(":7075") else M.AL6061
        play = {"loose": C.FIT, "snug": 0.0}.get(soft[-1] if soft else "")
        soft = soft if play is None else soft[:-1]
        sha = hashlib.sha256(step_of(pin).read_bytes()).hexdigest()[:12]
        size, _, ball = size.partition("B")
        hw, _, rim = size.partition("R")
        lc = M.FT.holder_load(R.LOADS[load])
        kind = "m_" + pin
        S.use = lambda k, pin=pin: use(k, pin)
        c, sg = S.case(kind, (0.0,), 0.1, lc["axial_N"], lc["rear_N"], int(hw.rstrip("L")) / 100, "HP_" + a.replace(":", "_"), light=hw.endswith("L"), rim=int(rim) / 100)
        x, half = S.DOWELS["dowel middle"], S.R_DH + 1.0                      # S.case's search box is 5 mm to each side: too small for a 10 mm hole
        for s in ("slave", "master"):
            b = c["contacts"][-1][s]["box"]
            b[0][0], b[1][0], b[1][2] = x - half, x + half, half
        if "round" in PINS[pin]:
            c["contacts"][-1]["slave"]["tol"] = 0.02                           # the first 0.2 mm of the round may touch too
        if soft:
            for i in (2, 4):                                                   # head on holder: front, rear
                assert c["contacts"][i]["slave"]["plane"][0] == "y", c["contacts"][i]
                c["contacts"][i]["mu"] = 0.0 if soft == ["free"] else int(soft[0][2:]) / 1000
        c["geometry"] = {"py": "docs.dryfire.holder_pinhole.run:build", "args": {"gaps": list(sg), "pin": pin, "sha": sha, **({} if play is None else {"loose": True} if play else {"loose": True, "play": 0.0})}}
        if play is not None:
            loosen(c, PINS[pin]["lo"], play)
        d, inp, mesh = M.solve(c, 0.1, M.ALPHA * float(N) / 3100, mats=[holder, M.AL7075] + [M.STEEL] * 7,
                               balls=[dict(at=[M.SCREWS["rear"] - M.R_HOLE, M.SEATS["rear"], 0.1], r=0.2, h=int(rim) / 100)]
                               + ([dict(at=[S.DOWELS["dowel middle"] + 4.08, M.JOINT + S.CH, 2.9], r=1.0, h=int(ball) / 100)] if ball else []), steps=(1.0,) if load == "dry" else (1.0, 0.02))
        r = SR.read(d, inp, mesh, kind, sg, (0.0,))
        r["holder_step"] = sha
        out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        out[a] = r
        OUT.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")
        for st, f in r["steps"].items():
            q = f["dowels"]["dowel middle"]
            print("DONE", a, d.name, r["nodes"], st, {n: (round(v["shear_N"]), round(v["tension_N"]), round(v["u_129"], 2)) for n, v in f["screws"].items()},
                  {k: v if isinstance(v, list) else round(v, 3) for k, v in q.items()}, "\n   H", [(v["at"], round(v["MPa"]), round(v["strain_pct"], 3)) for v in f["holder_scan"][:7]],
                  "\n   R", [(v["at"], round(v["MPa"])) for v in f["riser_scan"][:9]], flush=True)


if __name__ == "__main__":
    main()
