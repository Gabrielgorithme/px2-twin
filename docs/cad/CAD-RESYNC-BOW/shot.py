"""CAD-RESYNC-BOW: shots and a dry fire of the bow as his CAD has it on 12-29, beside the loads the parts were judged at (loads_table).

DRYFIRE-SETTLE's bow model as LIMBCLAMP-ONE ran it (docs/limbclamp_one/shot.py), nothing changed but the tip: the clamp drawn solid weighs
15.85 g each instead of the 12.12 g LIMBCLAMP-ONE shot, and the cap, spacer, nuts and screws are gone. Weights and places: the committed cad_sync
reference (12-29 read) against the 12-27 record, which is the tip the model's case was built with. The cam's 0.02 g change is left out (0.1 %).

    python docs/cad/CAD-RESYNC-BOW/shot.py      -> shot.json      (3 processes, about 4 min a case; a finished case is not run again)
Per side, N, ms. Simulated on assumed inputs (limb E 37 GPa, string stiffness).
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from docs.limbclamp_one import shot as L  # noqa: E402

FILES = {False: "data/cad_sync/records/2026-12-27_resyncmount.json", True: "data/cad_sync/reference.json"}
L.SCR = ROOT / "scratch" / "bow_shot"
JOBS = ["dry 313", "shot 190 gr", "shot 154 gr", "shot 250 gr", "shot 400 gr", "near: shot 186 gr", "near: shot 188 gr", "near: shot 192 gr", "near: shot 194 gr"]
JOBS += [f"near: shot {g} gr" for g in (150, 152, 154, 156, 158, 170, 180, 200, 220)]      # how far the string's second swing scatters
L.NEAR.update({f"near: shot {g} gr": (dict(ea=L.S.EA_SHOT, bolt_kg=g * L.G), 25.0) for g in (150, 152, 154, 156, 158, 170, 180, 200, 220)})

LATE = [f"late: dry {ea}" for ea in range(309, 318)]      # the string's second swing in a dry fire comes near 20 ms, "dry 313" stops at 16: these run to 35 ms, old and new tips
L.NEAR.update({n: (dict(ea=float(n.split()[-1]) * 1e3), 35.0) for n in LATE})


def tip(new: bool) -> dict:
    """LIMBCLAMP-ONE's tip(), with the weights read from the CAD record instead of a clamp weight typed in."""
    rows = []
    for v in json.loads((ROOT / FILES[new]).read_text(encoding="utf-8"))["parts"].values():
        for i in v.get("instances", []):
            if i["name"].startswith("A. Cam-1/") and "LeftCam" not in i["name"]:
                t = np.array(i["transform"], float)
                o = t[9:12] * (1000 if abs(t[9:12]).max() < 1 else 1)
                rows.append((i["name"], v["mass_g"], (np.array(v["com_mm"]) @ t[:9].reshape(3, 3) + o)[:2]))
    axle, pin = (next(r[2] for r in rows if k in r[0]) for k in ("6X25", "3x10 Dowel"))
    en = (axle - pin) / np.linalg.norm(axle - pin)
    r = np.array([[en[1], -en[0]], en])
    m = sum(q[1] for q in rows)
    c = sum(q[1] * q[2] for q in rows) / m
    return dict(g=m, com=r @ (c - axle), k=math.sqrt(sum(q[1] * ((q[2] - c) ** 2).sum() for q in rows) / m), n=len(rows))


def one(name, new=True):
    L.tip = tip
    return L.run(name, new)


if __name__ == "__main__":
    f = HERE / "shot.json"
    db = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated on assumed inputs; per side; [N, ms]; first swing up to 11 ms"}
    db["tips"] = {k: {a: (round(b, 3) if isinstance(b, float) else np.round(b, 3).tolist()) for a, b in tip(k == "12-29").items()} for k in ("12-27", "12-29")}
    print(db["tips"], flush=True)
    todo = [(n, True) for n in JOBS + LATE if f"{n} new" not in db] + [(n, False) for n in LATE if f"{n} old" not in db]
    with ProcessPoolExecutor(3) as ex:
        for q in as_completed([ex.submit(one, *j) for j in todo]):
            k, v = q.result()
            db[k] = v
            f.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(k, json.dumps(v, default=float), flush=True)
    late = {"label": "simulated on assumed inputs, no bolt guide; N per side; EA 309 to 317 kN; highest string load at the cam post, after 11 ms"}
    for w in ("old", "new"):
        v = [db[f"{n} {w}"]["later"]["string_cam"] for n in LATE]
        late[f"{w} tips"] = {"peak_N": sorted(x[0] for x in v), "median_N": float(np.median([x[0] for x in v])), "at_ms": [min(x[1] for x in v), max(x[1] for x in v)]}
    db["late_dry_string"] = late
    f.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(late, indent=1))
