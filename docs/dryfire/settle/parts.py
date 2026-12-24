"""DRYFIRE-SETTLE: every loaded part in one dry fire at the settled load, beside the old one. Writes parts.json, parts.md.

u = recorded stress x load ratio / limit, the rows and limits of docs/dryfire/sign/parts.py, with each part's own load:
the cable's peak (string nearly slack then), the axle's and limb end's peaks, the string's own peak 0.2 ms before and after.
The cam rows come from solves at the loads of the instant the cable peaks (parts_fe.json). Contact rows are estimates.

    python -m docs.dryfire.settle.parts"""

from __future__ import annotations

import json
from pathlib import Path

from docs.dryfire.rejudge.rejudge import collapse
from docs.dryfire.sign.parts import OLD, ROWS

HERE = Path(__file__).resolve().parent
RUNS = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
COL = {"3585 N (12-24)": dict(Tp=1767.7, Ts=3584.8, pin=4675.9, clamp=3870.8)}
for name, run in (("low 4620", "real, loss 0.1, EA 272"), ("**settled 5050**", "real, cam t5, flat loss 0.05"), ("high 5350", "real, flat loss 0.02, EA 340"),
                  ("2 g on the string", "dry | 2 g on the string's middle")):
    p = {k: max(v) for k, v in RUNS[run]["peak"].items()}
    COL[name] = dict(Tp=p["Tp_cam"], Ts=p["Ts_knob"], pin=p["axle"], clamp=p["limb_end"])


def main() -> None:
    fe = json.loads((HERE / "parts_fe.json").read_text(encoding="utf-8"))
    cam = fe.get("cam_t5_cable_fine") or fe["cam_t5_cable_mid"]
    neck = fe["cam_t5_string_fine"]["peaks"][0]["vm_MPa"] / 460.0 / 2500.0  # moves with the string only: 0.93 at 1768 / 3585 N too
    out = [dict(part="Cam, CAM-TRACKS (t5)", spot="string post neck", limit=460.0, how="solved at 2500 / 2000 N, scaled with the string",
                u={c: round(neck * v["Tp"], 2) for c, v in COL.items()}),
           dict(part="Cam, CAM-TRACKS (t5)", spot="round by the cable groove", limit=460.0, how="solved at 150 / 5050 N, scaled",
                u={c: round(cam["peaks"][0]["vm_MPa"] / 460.0 * v["Ts"] / 5050.0, 2) for c, v in COL.items() if not c.startswith("3585")} | {"3585 N (12-24)": 0.93})]
    for part, spot, s, drv, lim, how in ROWS:
        if part.startswith("Cam, "):
            continue
        u = {}
        for c, v in COL.items():
            if part.startswith("Knob screw"):
                u[c] = 1 / collapse(6250.0, v["Ts"], 1100.0)
            elif callable(s):
                u[c] = s(v) / lim
            else:
                u[c] = s * v[drv] / OLD[drv] / lim
        out.append(dict(part=part, spot=spot, limit=lim, how=how, u={c: round(x, 2) for c, x in u.items()}))
    (HERE / "parts.json").write_text(json.dumps(dict(note=__doc__, loads_N=COL, rows=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["Written by `parts.py`. u in one dry fire; over 1 = yields (cords: breaks). Simulated on assumed inputs.", "",
          "| Part | Spot | " + " | ".join(COL) + " | How |", "|---|---|" + "---|" * (len(COL) + 1)]
    md += [f"| {r['part']} | {r['spot']} | " + " | ".join(f"{r['u'][c]:.2f}" for c in COL) + f" | {r['how']} |" for r in out]
    (HERE / "parts.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md), json.dumps(COL, indent=0), sep="\n")


if __name__ == "__main__":
    main()
