"""HANDLE-KEY-SEAT: what each side's slot flank and wedge face really carries, from the contact pressure on the key (seat.py reads its two sides at the links' pins, which the rigid key shares out by levers
even when one flank is bare) -> flanks.json. Reads finished solves, solves nothing.
Run: python docs/fe/handle_key_seat/flanks.py"""
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("seat", HERE / "seat.py")
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
DOWN = np.array(T.v3(T.L.V)) * [1, 0, 1]                           # about square to the key's sliding way


def split(key):
    """{part: [newton along the face's own normal, centre |y|]} of the pressure on the key's (body 2) faces"""
    q = T.fe.load(key).fields()
    X, tets, body, cp = q["nodes"], q["tets"], np.asarray(q["body"]), np.nan_to_num(q["cpress"])
    e = tets[body == 2][:, :4]
    f = np.vstack([np.sort(e[:, c], 1) for c in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))])
    opp = np.concatenate([e[:, 3], e[:, 2], e[:, 1], e[:, 0]])
    f, first, n = np.unique(f, axis=0, return_index=True, return_counts=True)
    f, opp = f[n == 1], opp[first][n == 1]
    a, b, c = X[f[:, 0]], X[f[:, 1]], X[f[:, 2]]
    nv = np.cross(b - a, c - a) / 2
    nv *= np.sign(np.einsum("ij,ij->i", a - X[opp], nv))[:, None]  # outward
    p, m = cp[f].mean(1), (a + b + c) / 3                          # corner nodes only
    F, o = -p[:, None] * nv, {}                                    # push on the key
    up = F @ (DOWN / np.linalg.norm(DOWN))
    for side, s in (("left", 1), ("right", -1)):
        for name, k in (("flank", (s * m[:, 1] > 0) & (abs(m[:, 1]) < 9.35)), ("wedge", (s * m[:, 1] > 0) & (abs(m[:, 1]) >= 9.35))):
            w = up[k]
            o[f"{side} {name}"] = [round(float(w.sum())), round(float((w @ abs(m[k, 1])) / w.sum()), 1) if abs(w.sum()) > 1 else None]
    return o


if __name__ == "__main__":
    seat = json.loads((HERE / "seat.json").read_text(encoding="utf-8"))
    out = {}
    for n in ("foldedK_left_5_spot", "folded_left_0", "folded_left_5_spot", "folded_left_5_spot2", "folded_left_10", "folded_left_10_spot", "folded_left_20", "folded_left_20_spot"):
        if n in seat:
            out[n] = {"links_at_pins_N": seat[n]["key_passes_N"], "contact_N_and_mean_y": split(seat[n]["key"])}
            print(n, json.dumps(out[n]), flush=True)
    (HERE / "flanks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
