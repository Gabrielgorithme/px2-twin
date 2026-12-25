"""DRYFIRE-PARTS step 5: room round the new Tensioner nose, the shoulder screw, its nut and the wider knob joint, over the whole twin cycle.
TENSIONER-SLOT-NOSE's check (docs/tens_resolve/slot_nose/clearance.py: parts at rest, then every moving part and cord of the twin's dry-fire
cycle) on the metal the new shapes add. The joint is also slid along its whole slot against the parts that do not belong to it.

    python -m docs.dryfire.parts.clear                  -> clear.json, clear_nose.json              (PICK)
    python -m docs.dryfire.parts.clear <case> slim      -> clear_slim.json, clear_nose_slim.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import geom as G
from docs.dryfire.parts import tens as T
from docs.tens_resolve.slot_nose import clearance as C

HERE = Path(__file__).resolve().parent
OWN = ("CableKnob#", "M6x20", "M6x16", "M6 Washer#", "M6 Nut#", "Tensioner#")


def ring(c, r, z0, z1, n=36):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.concatenate([np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t), 0 * t + z] for z in np.linspace(z0, z1, max(2, int((z1 - z0) / 1.0) + 1))])


def main(name=T.PICK, tag="dp"):
    import trimesh
    from tools.fe.twin import part_mesh
    here = C.Path
    out = {}
    kw = T.CASES[name]
    end = "" if tag == "dp" else f"_{tag}"
    zt, zb = kw.get("zt", 22.0), G.Z_BOT - kw["shape"].get("drop", 0.0)
    names = [p.get("node") or p.get("name") for p in json.loads((G.REPO / "data/meshes/px2_2026-12-22/parts.json").read_text(encoding="utf-8"))["parts"]]
    M = {n: part_mesh(n) for n in names if not n.startswith(OWN)}
    centres = [G.F + s * (G.C - G.F) for s in (0, 0.5, 1)] + [G.C + s * (G.L - G.C) for s in (0.5, 1)]
    m8 = kw.get("m8")                                            # shoulder d 10: M8 nut 13 across flats, 8 high; washer d 16
    _, _, dk, hk = T.M8.values() if m8 else T.SCREW
    rn, hn, rw, rt = (7.5, 6.5, 8.0, 4.0) if m8 else (5.8, 5.0, 6.0, 3.0)
    rw, tw = kw.get("wash") or (rw, 1.6)
    lt = 13.0 if m8 else 11.0                                    # thread length, ISO 7379
    pieces = {"cable's eye": (kw.get("knob_r", 7.5) + 1.5, kw.get("zg", 20.0) - 1.5, kw.get("zg", 20.0) + 1.5), "knob": (kw.get("knob_r", 7.5), G.Z_TOP + kw["shape"].get("rise", 0.0), zt), "screw head": (dk, zt, zt + hk), "nut": (rn, zb - tw - hn, zb - tw), "washer": (rw, zb - tw, zb),
              "thread's end": (rt, zt - kw.get("ls", 12.0) - lt, zb - tw - hn)}
    for k, (r, z0, z1) in pieces.items():
        rows = []
        for i, c in enumerate(centres):
            P = ring(c, r, z0, z1)
            for n, m in M.items():
                if "Cable" in n and (i or "eye" in k):                          # the cable goes where its knob goes
                    continue
                q, at = C.dist(m, P, 25.0)
                if np.isfinite(q):
                    rows.append([n, round(q, 2), at.round(1).tolist(), ["today's place", "", "", "", "slot's far end"][i]])
        out[k] = sorted(rows, key=lambda t: t[1])[:4]
        print(k, out[k], flush=True)
    # the new Tensioner's added metal over the cycle
    p = HERE / f"clear{end}.json"
    p.write_text(json.dumps(dict(label="simulated (mesh distances, twin mesh set px2_2026-12-22)", joint=out), indent=1) + "\n", encoding="utf-8", newline="\n")

    class Here(type(here())):
        def with_name(self, name):
            return HERE / f"clear_nose{end}.json"
    from tools.fe import twin
    real = twin.part_mesh

    def part(n, *a, **k):                                        # that list is one mesh set older: a renamed part (the knob's own screw) is put far away
        try:
            return real(n, *a, **k)
        except Exception:  # noqa: BLE001
            print("not in today's mesh set:", n)
            return trimesh.creation.box(extents=(1, 1, 1), transform=trimesh.transformations.translation_matrix([1e4, 1e4, 1e4]))
    twin.part_mesh = part
    C.Path = Here
    try:
        C.main(str(G.STEP), str(HERE / f"Tensioner_{tag}.step"))
    finally:
        C.Path, twin.part_mesh = here, real


if __name__ == "__main__":
    main(*sys.argv[1:])
