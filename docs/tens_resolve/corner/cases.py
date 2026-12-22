"""TENSIONER-CORNER: shapes of the plate's rear corner compared under TENSIONER-FILLET-REJUDGE's per-kN case (same
support, knob load, material, peak box; docs/tens_resolve/cases.py), on STEPs exported by SolidWorks from copies of
Components/Tensioner.SLDPRT. "screen": one mesh, h 0.25 at the corner on both sides, h 1.0 at the wing (the wing's own
solve is "final"). "final": the fillet study's mesh, converged at the peak, wing and root.

    python -m docs.tens_resolve.corner.cases screen r20 r25 ...   |   final <shape>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from docs.tens_resolve import cases as old  # noqa: E402
from docs.tens_resolve.geom import AFFINE  # noqa: E402

STEPS = REPO / "scratch" / "tc"                       # study copies (git-ignored)
SAVED = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-22.step"
TS = {"shot 190 gr": (1348.7, 338.0), "dry fire EA 222.5": (3005.0, 460.0), "dry fire EA 272": (3245.0, 460.0),
      "dry fire EA 313": (3481.0, 460.0)}


def step(shape):
    return SAVED if shape == "saved" else STEPS / f"{shape}.step"


def build(gmsh, shape="r20", **_):
    occ = gmsh.model.occ
    ents = occ.importShapes(str(step(shape)))
    occ.affineTransform(ents, AFFINE)
    occ.synchronize()


def case(shape, which="root", screen=True):
    import hashlib
    pt = json.loads((REPO / "docs/tens_resolve/patches.json").read_text(encoding="utf-8"))
    c = old.case(which, pt)
    tag = hashlib.sha256(step(shape).read_bytes()).hexdigest()[:12]
    c["name"] = f"TENSCOR_{which}_{shape}" + ("_scr" if screen else "")
    c["geometry"] = {"py": "docs.tens_resolve.corner.cases:build", "args": {"shape": shape}, "cache_tag": f"tc_{tag}"}
    if screen:
        c["converge"] = False
        c["refine"] = c["refine"][2:] + [dict(at=[-219.2, y, 17.7], r=2.5, h=0.25) for y in (11.8, -11.9)]
    return c


def spots(r):
    """Highest von Mises per region, both sides: the corner, the rest of the root, the wing (off the knob mask)."""
    f = r.fields()
    x, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    ay = np.where(x[:, 1] > old.Y_SYM, x[:, 1], 2 * old.Y_SYM - x[:, 1])
    knob = np.hypot(x[:, 0] - old.KNOB[0], ay - old.KNOB[1]) < old.MASK_R
    corner = (x[:, 0] < -217.5) & (x[:, 0] > -223.4) & (ay > 10.45) & (ay < 15)
    reg = {"corner": corner, "root elsewhere": ~corner & (x[:, 0] > -222) & (ay < 21), "wing": (ay >= 21) & ~knob}
    out = {}
    for n, k in reg.items():
        for s, sel in (("+y", x[:, 1] > old.Y_SYM), ("-y", x[:, 1] < old.Y_SYM)):
            i = np.flatnonzero(k & sel)
            j = i[np.argmax(vm[i])]
            out[f"{n} {s}"] = [round(float(vm[j]), 1), x[j].round(2).tolist()]
    return out


def main():
    from tools import fe
    mode, shapes = sys.argv[1], sys.argv[2:]
    out = Path(__file__).with_name("screen.json" if mode == "screen" else "final.json")
    for s in shapes:
        for w in (["root"] if mode == "screen" else ["root", "wing"]):
            c = case(s, w, mode == "screen")
            r = fe.solve(c)
            d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
            d[s if mode == "screen" else f"{s} {w}"] = {
                "key": fe.case_key(c), "n_nodes": r["n_nodes"], "peak_MPa_per_kN": round(r["peak_vm"], 1),
                "converged": r.get("converged"), "change_pct": r.get("change_pct"), "h_at_peak": r.get("h_at_peak"),
                "equilibrium_ok": (r.get("reaction_audit") or {}).get("equilibrium_ok"), "MPa_per_kN": spots(r)}
            out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print("DONE", s, w, d[s if mode == "screen" else f"{s} {w}"]["MPa_per_kN"], flush=True)


if __name__ == "__main__":
    main()
