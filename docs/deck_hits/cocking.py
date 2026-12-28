"""DECK-HITS: what cocking alone does to OutPlateV2 at the places the string's taps load. -> cocking.json

    python -m docs.deck_hits.cocking

FE-MOVE3's cycle as FE-PLATES-1219 reads it (stations moving_outplate_v4, E 37, share 0.5 per plate), here at the slot's two ends and along the strip instead of at the
plate's worst spot. Highest stress of each sign (sign of the tensor's trace) over the whole cycle, any node of the place. strength.py puts it once per shot in front of the taps. Simulated."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in ("docs/fe/plates1219", "docs/fe/fe_move", "docs/trigger_hw"):
    sys.path.insert(0, str(REPO / p))


def main() -> None:
    import cycle1220 as Y
    import plates1219

    from docs.deck_hits.plate_fe import NOSE, REAR
    from tools import fe

    plates1219._patch()
    C = Y.C
    meta, paths, nodes, _ = Y.load_stations()
    X = fe.load(meta["mesh_fe_key"]).fields()["nodes"][nodes].astype(float)
    near = lambda c, r: np.hypot(X[:, 0] - c[0], X[:, 2] - c[2]) < r  # noqa: E731
    at = {"slot's rear end": near(REAR, 2.0), "slot's front end": near(NOSE, 4.0), "top strip": (X[:, 0] > -160) & (X[:, 0] < -20) & (X[:, 2] > 19.0),
          "slot's rear end, lower side (cocking's worst)": near((-166.0, 0, 15.2), 1.0)}
    H = {k: [] for k in at}
    top = 0.0
    for s in C.M3.timeline():
        S6, info = C.field(meta, paths, s)
        if info:
            v = C.MV.vm6(S6) * np.sign(S6[:, :3].sum(1))
            top = max(top, float(np.abs(v).max()))
            for k, q in at.items():
                H[k].append((v[q].max(), v[q].min()))
    out = dict(label="simulated, linear stations x the sample's loads; highest pull and push over the cocking cycle, MPa", station_cache=meta["station_cache"], whole_plate_peak_MPa=round(top, 1),
               places={k: dict(nodes=int(at[k].sum()), pull=round(float(max(a for a, _ in h)), 1), push=round(float(min(b for _, b in h)), 1)) for k, h in H.items()})
    (HERE / "cocking.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
