"""HOLDER-CAD: the rear limb holder AS DRAWN in his CAD (export docs/cad/HOLDER-CAD/RearLimbHolder_new.step) with a stock 8 x 12 dowel, solved with HOLDER-SHARE's model.

    python -m docs.dryfire.holder_cad.run <load>:<pin>:<hw>[L][R<rim>] ...      -> results.json
load dry | shot; pin stock (8 x 12, 1.6 mm x 15 deg end chamfers assumed from ISO 8734, outer end 0.2 mm under the face, n 8.3 to -3.7)
| stock10 (8 x 10, n 8.3 to -1.7) | stock_c2, stock_c3 (the same, 0.2 or 0.3 mm chamfer on the holder's mouth) | cut (plain 11 mm, n 8.0 to -3.0, HOLDER-SHARE's); any of them + _h7 = the loosest H7/m6 fit instead of 0.01 mm. hw, R: element sizes in hundredths of a mm, as in holder_share/run.py.
Everything but the holder's shape and the dowel's ends is docs/dryfire/holder_share/model.py, kind m8l. Loads simulated, friction, preload, yield curves assumed, results simulated."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.dryfire.holder_share import model as S
from docs.dryfire.holder_share import run as SR

HERE = Path(__file__).resolve().parent
STEP = M.ROOT / "docs/cad/HOLDER-CAD/RearLimbHolder_new.step"
FIT = 0.0045                                     # radial play of the "_h7" pins: 8 H7 (+0 to +15 um) on 8 m6 (+6 to +15 um) leaves at most 9 um on the diameter; HOLDER-SHARE's model has 0.01, twice that
TAN = math.tan(math.radians(15))
# lo, hi: where the pin has its full diameter; tip: outer end; r: radius there
PINS = {"stock": dict(lo=-3.7 + 1.6, hi=8.3 - 1.6, tip=8.3, r=4 - 1.6 * TAN), "stock10": dict(lo=-1.7 + 1.6, hi=8.3 - 1.6, tip=8.3, r=4 - 1.6 * TAN),
        "stock_c3": dict(lo=-3.7 + 1.6, hi=8.3 - 1.6, tip=8.3, r=4 - 1.6 * TAN, ch=0.3), "stock_c2": dict(lo=-3.7 + 1.6, hi=8.3 - 1.6, tip=8.3, r=4 - 1.6 * TAN, ch=0.2),
        "cut": dict(lo=-3.0, hi=8.0, tip=8.0, r=4.0)}


_use = S.use


def use(kind, pin="stock"):
    _use(kind)
    S.R_DH = S.R_D + (FIT if pin.endswith("_h7") else 0.01)


def build(gmsh, gaps, pin, sha):
    use("m8l", pin)
    occ = gmsh.model.occ
    M.build(gmsh, gaps)
    box = lambda v: occ.getBoundingBox(*v)  # noqa: E731
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    old = [v for v in vols if box(v)[5] > 20]
    ris = [v for v in vols if v not in old and box(v)[3] - box(v)[0] > 20]
    bars = [v for v in vols if v not in old and v not in ris]
    assert len(old) == len(ris) == 1
    b0 = box(old[0])
    occ.remove(old, recursive=True)
    hold = occ.importShapes(str(STEP))
    occ.affineTransform(hold, [-1, 0, 0, -28.0, 0, 1, 0, 4.0, 0, 0, -1, 0])           # part frame -> limb root axes
    hold, _ = occ.intersect(hold, [(3, occ.addBox(-70, -10, 0, 60, 30, 60))])
    b1 = box(hold[0])
    occ.translate(hold, b0[0] - b1[0], b0[1] - b1[1], 0)                              # same rear end and lip as the part it replaces (0.002 mm)
    assert max(abs(b0[0] - b1[0]), abs(b0[1] - b1[1])) < 0.01, (b0, b1)
    x, J, p = S.DOWELS["dowel middle"], M.JOINT, PINS[pin.removesuffix("_h7")]
    ch = p.get("ch", S.CH)                                                            # chamfer of the holder's mouth at the joint
    if "round" not in p:
        mouth = [(3, occ.addCone(x, J - 0.2, 0, 0, ch + 0.2, 0, S.R_DH + ch + 0.2, S.R_DH))]
    else:                                                                # a rounded mouth instead (HOLDER-PINHOLE)
        q = p["round"]
        mouth, _ = occ.cut([(3, occ.addCylinder(x, J, 0, 0, q, 0, S.R_DH + q))], [(3, occ.addTorus(x, J + q, 0, S.R_DH + q, q, zAxis=[0, 1, 0]))])
    hold, _ = occ.cut(hold, [(3, occ.addCylinder(x, 3, 0, 0, 7, 0, S.R_DH))] + mouth)
    cx = x + S.R_DH - S.R_D                                                           # play 0: the pin touches when the load starts
    ris, _ = occ.cut(ris, [(3, occ.addCylinder(cx, -5, 0, 0, 10, 0, S.R_D)), (3, occ.addCone(cx, J - S.CH, 0, 0, S.CH + 0.2, 0, S.R_D, S.R_D + S.CH + 0.2))])
    body = [(3, occ.addCylinder(cx, p["lo"], 0, 0, p["hi"] - p["lo"], 0, S.R_D))]
    if p["tip"] > p["hi"]:
        body, _ = occ.fuse(body, [(3, occ.addCone(cx, p["hi"], 0, 0, p["tip"] - p["hi"], 0, S.R_D, p["r"]))])
    pins, _ = occ.intersect(body, [(3, occ.addBox(cx - 9, -6, 0, 18, 20, 9))])
    occ.fragment(ris, pins + bars)
    occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 9, len(gmsh.model.getEntities(3))


def main():
    sha = hashlib.sha256(STEP.read_bytes()).hexdigest()[:12]
    for a in sys.argv[1:]:
        load, pin, size = a.split(":")
        hw, _, rim = size.partition("R")
        lc = M.FT.holder_load(R.LOADS[load])
        S.use = lambda kind, pin=pin: use(kind, pin)                                   # S.case places the contacts with the same fit
        c, sg = S.case("m8l", (0.0,), 0.1, lc["axial_N"], lc["rear_N"], int(hw.rstrip("L")) / 100, "HC_" + a.replace(":", "_"), light=hw.endswith("L"), rim=int(rim) / 100 if rim else None)
        c["geometry"] = {"py": "docs.dryfire.holder_cad.run:build", "args": {"gaps": list(sg), "pin": pin, "sha": sha}}
        d, inp, mesh = M.solve(c, 0.1, M.ALPHA, mats=[M.AL6061, M.AL7075] + [M.STEEL] * 7,
                               balls=[dict(at=[M.SCREWS["rear"] - M.R_HOLE, M.SEATS["rear"], 0.1], r=0.2, h=int(rim) / 100)] if rim else [], steps=(1.0,))
        r = SR.read(d, inp, mesh, "m8l", sg, (0.0,))
        r["holder_step"] = sha
        p = HERE / "results.json"
        out = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        out[a] = r
        p.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")
        f = r["steps"]["fire"]
        print("DONE", a, d.name, r["nodes"], r["solve"], "friction", round(f["joint_friction_N"]), "move", f["move_mm"], flush=True)
        for n, v in {**f["screws"], **f["dowels"]}.items():
            print("  ", n, {k: round(float(x), 2) if isinstance(x, float) else x for k, x in v.items()}, flush=True)
        for w in ("holder_scan", "riser_scan"):
            for v in f[w][:9]:
                print("  ", w, v["at"], round(v["MPa"]), round(v["u"], 2), round(v["strain_pct"], 3), v["face"], flush=True)


if __name__ == "__main__":
    main()
