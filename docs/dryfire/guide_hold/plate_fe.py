"""GUIDE-HOLD: solid FE (CalculiX, tools/fe) of the plates the guide pushes and pulls on, and of the changed guide. -> plate_fe.json

    python -m docs.dryfire.guide_hold.plate_fe [case ...]

mid_front, mid_rear   MidPlateV2 as it is, 100 N down on the floor of its front (rear) lug pocket; held behind x -184 and ahead of x 8, where the bow's screws clamp it.
mid_middle            the same, 100 N down on the strip's top edge at x -100. These three give the strip's own give and the 1.3 mm web's stress (fit.py).
mid_holes             mid_middle with the two M2 holes of one plate: what they add in the strip.
out_middle/rear/front OutPlateV2 with the two holes for the hex key, 100 N down on the strip's top edge at x -100 and right above each hole; _today: without holes.
mid_thread_*          100 N up on one hole of one plate, as the screw presses there when the guide wants up.
mid_front_pocket, mid_middle_rear_pocket   the two above again, fine at the lug pockets' top edges, peak read there.
..._r                 the same with a 0.2 mm radius between the pockets' floors and walls, which the CAD leaves sharp.
guide_*_up, _down     the deeper guide held 8 mm either side of one pair of screws, which press 100 N down (up) into their holes as a round pin does
                      (bearing load; down on 50 degrees of the hole only, an M2 in a 2.1 hole touches on about 30). Some bending between the holds is in it.
guide_*_bend          the guide as a cantilever, 100 N up at its end: what the holes add to plain bending.
Shapes from his CAD's export (shapes.py). Simulated, still loads, elastic."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.guide_hold import shapes as S
from tools import fe

HERE = Path(__file__).resolve().parent
G = "docs.dryfire.guide_hold.shapes:"


def pocket(x: float) -> dict:
    return {"box": [[x - 2.6, 3.3, 19.8], [x + 2.6, 4.2, 21.3]], "normal": [0, 0, 1], "centroid": True}


HOLD = [fe.fix(fe.box([-270, 3, -12], [-184, 13, 26])), fe.fix(fe.box([8, 3, -12], [15, 13, 26]))]


def cases() -> dict:
    holes = list(S.SCREW)
    near = [f"0.4+0.25*Max(0, Sqrt((x-({x}))^2+(z-({z}))^2)-1.6)" for x, z in S.SCREW.items()]
    web = ["0.6 + 0.25*Max(0, Abs(x+5)-9) + 0.25*Max(0, 9-z)", "0.5+0.25*Max(0, Sqrt((x+179.6)^2+(z-19)^2)-2.5)"] + [f"0.5+0.25*Max(0, Sqrt((x-({x}))^2+(z-21)^2)-3)" for x in (S.REAR, S.FRONT)]
    mid = dict(geometry={"py": G + "mid", "args": {"holes": []}, "cache_tag": "gh1"}, material="7075-T6", fix=HOLD, h=3.0, fields=web)
    front = {"box": [[-16, 3, 8], [7, 8, 23.6]]}
    top = lambda lo, hi, y0, y1: {"box": [[lo, y0, 22.9], [hi, y1, 23.1]], "normal": [0, 0, 1], "centroid": True}  # noqa: E731
    out = dict(geometry={"py": G + "out", "args": {"holes": holes}, "cache_tag": "gh2"}, material="7075-T6", h=3.0, fields=near,
               fix=[fe.fix(fe.box([-270, 10, -12], [-171, 13, 26])), fe.fix(fe.box([-3, 10, -12], [15, 13, 26]))])
    c = {"mid_front": mid | dict(loads=[fe.force(pocket(S.FRONT), [0, 0, -100.0])], peak_in=front),
         "mid_rear": mid | dict(loads=[fe.force(pocket(S.REAR), [0, 0, -100.0])], peak_in={"box": [[-183, 3, 18], [-160, 8, 23.6]]}),
         "mid_middle": mid | dict(loads=[fe.force(top(-104, -96, 3.4, 7.6), [0, 0, -100.0])], peak_in=front),
         "mid_holes": mid | dict(geometry={"py": G + "mid", "args": {"holes": holes}, "cache_tag": "gh2"}, fields=web + [q.replace("0.4+", "0.36+") for q in near], loads=[fe.force(top(-104, -96, 3.4, 7.6), [0, 0, -100.0])],
                                 peak_in=[{"box": [[x - 1.6, 3, 19], [x + 1.6, 8, 23.2]]} for x in holes][0]),
         "out_middle": out | dict(loads=[fe.force(top(-110, -90, 10, 13), [0, 0, -100.0])], peak_in={"box": [[-170, 10, 18], [-146, 13, 23.5]]}),
         "out_rear": out | dict(loads=[fe.force(top(-152, -148, 10, 13), [0, 0, -100.0])], peak_in={"box": [[-152, 10, 18], [-148, 13, 23.5]]}),
         "out_front": out | dict(loads=[fe.force(top(-29.5, -25.5, 10, 13), [0, 0, -100.0])], peak_in={"box": [[-29.5, 10, 18], [-25.5, 13, 23.5]]})}
    for k in ("out_middle", "out_rear", "out_front"):
        c[k + "_today"] = c[k] | dict(geometry={"py": G + "out", "args": {"holes": []}, "cache_tag": "gh1"})
    fine = [f"0.2+0.25*Max(0, Sqrt((x-({x}))^2+(z-({z}))^2)-1.3)" for x, z in S.SCREW.items()]
    bar = dict(geometry={"py": G + "guide", "args": {"under": S.UNDER, "holes": holes}, "cache_tag": "gh5"}, material="6061-T6", h=2.5, fields=["1.2"])
    for n, x, bend_fix, bend_at in (("rear", holes[0], [[-125, -8, 15], [-5, 8, 30]], [-172, -168]), ("front", holes[1], [[-180, -8, 15], [-52, 8, 30]], [-16, -13])):
        z = S.SCREW[x]
        bore = fe.cyl([x, 0, z], [0, 1, 0], S.D_HOLE / 2, tol=0.02)
        b = bar | dict(fields=["1.2", fine[0 if n == "rear" else 1]], fix=[fe.fix(fe.box([-180, -8, 15], [x - 8, 8, 30])), fe.fix(fe.box([x + 8, -8, 15], [-5, 8, 30]))], peak_in={"box": [[x - 2.2, -4, 18], [x + 2.2, 4, 25]]})
        c[f"guide_{n}_down"] = b | dict(loads=[fe.bearing(bore, [0, 0, 100.0])])
        c[f"guide_{n}_up"] = b | dict(h_peak=0.08, loads=[fe.bearing(bore | {"box": [[x - 0.45, -4, z - 1.2], [x + 0.45, 4, z]], "centroid": True}, [0, 0, -100.0])])  # the guide wants up: the screws press on the metal under them
        c[f"guide_{n}_bend"] = b | dict(fix=[fe.fix(fe.box(*bend_fix))], loads=[fe.force({"box": [[bend_at[0], -3.5, S.UNDER - 0.1], [bend_at[1], 3.5, S.UNDER + 0.1]], "normal": [0, 0, -1], "centroid": True}, [0, 0, 100.0])])
        y0, y1 = 3.4, 7.6
        c[f"mid_thread_{n}"] = c["mid_holes"] | dict(fields=["1.5", fine[0 if n == "rear" else 1].replace("0.2+", "0.23+")], loads=[fe.bearing(fe.cyl([x, 0, z], [0, 1, 0], 1.0, tol=0.02) | {"box": [[x - 1.1, y0, z - 1.1], [x + 1.1, y1, z + 1.1]]}, [0, 0, 100.0])],
                                                     peak_in={"box": [[x - 1.6, 3, 19], [x + 1.6, 8, 23.2]]})
    pk = [f"0.35+0.25*Max(0, Sqrt((x-({x}))^2+(y-4.1)^2+(z-23)^2)-0.8)" for x in (-37.3, -32.1, -168.7, -163.5)]
    c["mid_front_pocket"] = c["mid_front"] | dict(fields=web + pk[:2], peak_in={"box": [[-39, 3, 21.5], [-30.5, 8, 23.6]]})
    c["mid_front_pocket_r"] = c["mid_front_pocket"] | dict(geometry={"py": G + "mid", "args": {"holes": [], "pocket_r": 0.2}, "cache_tag": "gh6"}, h_peak=0.025)
    c["mid_middle_rear_pocket"] = c["mid_middle"] | dict(fields=web + pk[2:], peak_in={"box": [[-170.5, 3, 21.5], [-162, 8, 23.6]]})
    c["mid_middle_rear_pocket_r"] = c["mid_middle_rear_pocket"] | dict(geometry=c["mid_front_pocket_r"]["geometry"], h_peak=0.05)
    return {k: dict(v, name="gh_" + k) for k, v in c.items()}


def spots(r, boxes: dict) -> dict:
    f = r.fields()
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    o = {}
    for n, (lo, hi) in boxes.items():
        k = np.all((X > lo) & (X < hi), axis=1)
        if k.any():
            i = np.flatnonzero(k)[vm[k].argmax()]
            o[n] = dict(MPa=round(float(vm[i]), 1), at=X[i].round(2).tolist())
    return o


WHERE = {"web": ([-12, 6, 8], [7, 8, 23.6]), "front pocket": ([-39, 3, 19], [-30.5, 8, 23.6]), "rear pocket": ([-170, 3, 19], [-162, 8, 23.6]), "slot's rear end": ([-183, 3, 17], [-175, 8, 23.6]),
         "rear screw hole": ([-151.6, 3, 19.6], [-148.4, 8, 22.6]), "front screw hole": ([-29.1, 3, 19.7], [-25.9, 8, 22.7]),
         "guide rear hole": ([-152.2, -4, 18], [-147.8, 4, 25]), "guide front hole": ([-29.7, -4, 18], [-25.3, 4, 25]), "outplate slot end": ([-170, 10, 18], [-158, 13, 23.6]), "outplate rear key hole": ([-151.6, 10, 19.6], [-148.4, 13, 22.6]), "outplate front key hole": ([-29.1, 10, 19.7], [-25.9, 13, 22.7])}


def main(names: list[str]) -> None:
    p = HERE / "plate_fe.json"
    db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated, still 100 N down, elastic", cases={})
    for n, c in cases().items():
        if names and n not in names:
            continue
        r = fe.solve(c, where=os.environ.get("GH_FE", "local"))
        f = r.fields()
        X, U = np.asarray(f["nodes"]), np.asarray(f["disp"])
        rec = dict(fe_key=getattr(r, "key", None), converged=bool(r.converged), peak_MPa=round(float(r.peak_vm), 1), at=[round(float(q), 2) for q in r.peak_at], spots=spots(r, WHERE), change_pct=getattr(r, "change_pct", None), warnings=list(r.warnings)[:3])
        if n.startswith("mid"):
            y = (X[:, 2] > 19) & (np.abs(X[:, 1] - 5.5) < 2.1)
            rec["strip_down_um_per_100N"] = {str(x): round(float(-U[y & (np.abs(X[:, 0] - x) < 1.2), 2].mean() * 1e3), 2) for x in (-170, -160, -140, -120, -100, -80, -60, -45, -35, -25, -18, -12.5) if (y & (np.abs(X[:, 0] - x) < 1.2)).any()}
        db = json.loads(p.read_text(encoding="utf-8"))  # another process may have added to it
        db["cases"][n] = rec
        print(n, json.dumps(rec), flush=True)
        p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
