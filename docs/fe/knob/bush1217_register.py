"""LIMB-TWIN session 6: register FE-KNOB's EccentricBush#1 re-solve on the 12-17 bush (docs/fe/knob/bush1217.json) in
data/fe_fields/manifest.d/FE-KNOB.json: the new fe_key, and its not_converged balls re-derived on the 12-17 bush by
export_knob._bush_notches' rule (balls R 0.9 at each notch wall edge's bore end, middle and outer end on the notch
floor y 11.7, and up the wall at y 12.1 / 12.5 at both ends).

The edges are read from the px2_2026-12-17 twin mesh (scratch measure in the handoff): the floor faces at y 11.7 and
their outline edges with one end on the bore (R 2.0 about (-223.081, 6.422)) or the outer face (R 3.0 about
(-222.897, 6.5)). Two rim notches (four wall edges, as on the D6.5 bush, moved with the re-cut) and the small V mark at
the top (two edges meeting at the apex (-223.016, 8.945), a re-entrant corner the D6.5 bush's balls did not have).

    python docs/fe/knob/bush1217_register.py
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-KNOB.json"
RES = json.loads((HERE / "bush1217.json").read_text(encoding="utf-8"))
OLD_KEY = "3ff12e6ebd6de54e"

# (bore or apex end (x, z), outer-face end (x, z)), frame B, measured on the px2_2026-12-17 twin mesh
EDGES = [((-221.176, 5.813), (-219.901, 6.349)), ((-221.322, 7.373), (-219.930, 6.942)),
         ((-224.986, 7.032), (-225.893, 6.651)), ((-223.978, 4.635), (-224.885, 4.254)),
         ((-223.016, 8.945), (-224.057, 9.267)), ((-223.016, 8.945), (-222.012, 9.367))]


def balls(values: list[float], change_pct: float) -> list[dict]:
    out, seen = [], set()
    for (bx, bz), (ox, oz) in EDGES:
        pts = [(bx, 11.7, bz), ((bx + ox) / 2, 11.7, (bz + oz) / 2), (ox, 11.7, oz), (bx, 12.1, bz), (bx, 12.5, bz),
               (ox, 12.1, oz), (ox, 12.5, oz)]
        for p in pts:
            p = tuple(round(v, 4) for v in p)
            if p in seen:   # the V mark's apex is shared by its two edges
                continue
            seen.add(p)
            out.append({"where": "EccentricBush rim notch edge (sharp CAD corner), 12-17 bush", "at_B": list(p),
                        "radius_mm": 0.9, "values_MPa": values,
                        "note": f"notch floor / wall edge: grows with refinement ({change_pct:+.1f} % on the last pass)"})
    return out


def main() -> None:
    d = json.loads(MAN.read_text(encoding="utf-8"))
    n = 0
    for e in d["entries"]:
        if e["part"] != "EccentricBush#1":
            continue
        assert e["fe_key"] == OLD_KEY, e["fe_key"]
        e["fe_key"] = RES["key"]
        e["source"] = (e["source"].split(" [LIMB-TWIN")[0] +
                       f" [LIMB-TWIN 12-18: re-solved on the 12-17 bush (TRIG-STOCK outer D 6.0), docs/fe/knob/bush1217.py; "
                       f"was {OLD_KEY}]")
        e["not_converged"] = balls([round(float(p["vm"]), 3) for p in RES["peaks_by_pass"]], float(RES["change_pct"]))
        n += 1
    assert n == 1, n
    MAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("EccentricBush#1 ->", RES["key"], len(e["not_converged"]), "balls")


if __name__ == "__main__":
    main()
