"""SEAR-BUSH session 4: what changed between two cad_sync records of the same day (session 3's re-read and the one
after the eccentric bush's notch). Compares every part's mass, volume, centre of mass, box, bores and instance
transforms, and lists the parts that differ beyond the read noise. Writes reread_diff.json beside this file.

    python docs/sear_bush/reread_diff.py audit_out/sear_bush/2026-12-16_searbush.json \
        audit_out/sear_bush/2026-12-16_searbush4.json
"""
import json
import sys
from pathlib import Path

TOL = {"mass_g": 1e-5, "volume_mm3": 1e-3, "com_mm": 1e-4, "box_mm": 1e-4, "cylinders": 1e-5, "transform": 1e-5}


def flat(v):
    if isinstance(v, (list, tuple)):
        out = []
        for x in v:
            out.extend(flat(x))
        return out
    return [v]


def differs(a, b, tol):
    fa, fb = flat(a), flat(b)
    if len(fa) != len(fb):
        return True
    return any(abs(float(x) - float(y)) > tol for x, y in zip(fa, fb))


def main(old_path, new_path):
    old = json.loads(Path(old_path).read_text(encoding="utf8"))
    new = json.loads(Path(new_path).read_text(encoding="utf8"))
    po, pn = old["parts"], new["parts"]
    changed = {}
    for name in sorted(set(po) | set(pn)):
        if name not in po or name not in pn:
            changed[name] = "only in " + ("new" if name in pn else "old")
            continue
        a, b = po[name], pn[name]
        d = {}
        for key in ("mass_g", "volume_mm3", "com_mm", "box_mm", "cylinders"):
            if key in a or key in b:
                if differs(a.get(key, []), b.get(key, []), TOL[key]):
                    d[key] = [a.get(key), b.get(key)]
        ia = {i["name"]: i["transform"] for i in a.get("instances", [])}
        ib = {i["name"]: i["transform"] for i in b.get("instances", [])}
        moved = [n for n in sorted(set(ia) | set(ib)) if n not in ia or n not in ib or differs(ia[n], ib[n], TOL["transform"])]
        if moved:
            d["instances_moved"] = moved
        if a.get("material") != b.get("material"):
            d["material"] = [a.get("material"), b.get("material")]
        if d:
            changed[name] = d
    out = {"old": Path(old_path).name, "new": Path(new_path).name, "tolerances": TOL,
           "parts_old": len(po), "parts_new": len(pn), "changed": changed,
           "whats_wrong_new": new.get("whats_wrong"), "step_new": new.get("step")}
    Path(__file__).with_name("reread_diff.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf8",
                                                            newline="\n")
    print(json.dumps(out, indent=1)[:4000])


if __name__ == "__main__":
    main(*sys.argv[1:3])
