"""CAM-TRACKS steps 1 to 4, geometry: where a cord lies, what the cutter's three paths leave, and what of f4's groove went.

  cords     every pose of the twin's shot and dry fire (scratch/clr/tl_*.json, docs/fe/fe1212/clearance/timeline.py): the angle on the cam at which
            string and cable leave their floor, against the last degree of kept floor
  cutter    docs/cam_flow/passes.bites on the new paths: metal left inside head or shank must be 0; and docs/cam_dryproof/cutter's reach at both posts
  grooves   f4's groove volume, stretch by stretch: kept, or filled
  swept     docs/cam_flow/checks.swept: nothing reaches further out than the old cam at any height (limbs, clamps, frame), bore and holes free
  mirror    the other cam is the same solid mirrored: volume and corners of the mirrored export
  python -m docs.cam_tracks.tracks t5     -> tracks.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from docs.cam_dryproof.clear import surf
from docs.cam_flow import checks, passes
from docs.cam_flow.shape import DEAD, H1, O, POST, REPO, TH_D, TH_H, TH_N, TH_W, U, deg, step_of as flow_step
from docs.cam_h1_oval.string_clear import to_part
from docs.cam_tracks.shape import CABLE_LIE, CABLE_PULL, HEAD, SHAPES, STRING_LIE, STRING_PULL, paths, step_of


def cords():
    out = {}
    for tl in ("shot", "dry"):
        for s in json.loads((REPO / f"scratch/clr/tl_{tl}.json").read_text(encoding="utf-8"))["samples"]:
            pose = s["poses"].get("cam_left")
            for k, key in (("string leaves the cable post's flange at", "string_primary_left"), ("cable leaves the hub at", "cable_secondary_left")):
                sh = s["shapes"].get(key)
                if pose is None or sh is None:
                    continue
                X = to_part(np.array(sh["points_B"], float), pose)[-2:, :2]
                n = (deg(X[1], X[0]) + (90 if k[0] == "s" else -90)) % 360              # normal of the straight run: exact, also past brace where the drawn end is held
                q = out.setdefault(k, dict(least_deg=[999, ""], most_deg=[-999, ""]))
                if n < q["least_deg"][0]:
                    q["least_deg"] = [round(n, 1), f"{tl}, {s['phase']}"]
                if n > q["most_deg"][0]:
                    q["most_deg"] = [round(n, 1), f"{tl}, {s['phase']}"]
    return out


def cutter(tag):
    X = surf(step_of(tag), 0.15)[0]
    out = {}
    for k, p in paths(SHAPES[tag]).items():
        P, joint, turn = passes.points(p)
        out[k] = dict(passes.bites(X, P, -1 if k == "cable" else 1), largest_step_between_elements_mm=round(joint, 5), turns_deg=[round(v, 1) for v in turn])
    return out


def grooves(tag):
    """f4's grooves as solids (outline filled minus f4), cut by the new cam: what is metal now went, the rest stayed."""
    import gmsh
    s = SHAPES[tag]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    rows = []
    try:
        o = gmsh.model.occ
        for k, (p, q) in dict(filled=(step_of(tag), flow_step("f4")), newly_cut=(flow_step("f4"), step_of(tag))).items():
            gmsh.clear()
            r, _ = o.cut(o.importShapes(str(REPO / p)), o.importShapes(str(REPO / q)))
            for d in r:
                if d[0] == 3 and 0.05 < o.getMass(*d) < 3000:           # OpenCASCADE also hands the whole cam back once: dropped, the balance below shows nothing is lost
                    rows.append(dict(what=k, mm3=round(o.getMass(*d), 2), box=[round(v, 2) for v in o.getBoundingBox(*d)]))
        V = [o.getMass(*o.importShapes(str(REPO / q))[0]) for q in (step_of(tag), flow_step("f4"))]
    finally:
        gmsh.finalize()
    gone = sum(x["mm3"] * (1 if x["what"] == "filled" else -1) for x in rows)
    assert abs(gone - (V[0] - V[1])) < 0.3, (gone, V)
    arc = lambda r, a, b: round(math.radians(abs(b - a)) * r, 1)  # noqa: E731
    spare = s["spare"]
    lengths = {
        "string groove, cable post's flange past the string's last contact": arc(8.0, TH_N, s["string_end"]),
        "string groove, neck edge": round(math.dist(U(TH_N, 8.0, H1), U(TH_N + 180, math.dist(O, POST) - 7.5, POST)), 1),
        "string groove, round the string post and hub": round(arc(math.dist(O, POST) - 7.5, TH_H, TH_N) + arc(7.5, TH_W, TH_H), 1),
        "string groove, waist and dead end": round(arc(100.0, TH_D % 360, TH_W) + arc(10.0, s["dead_end"], TH_D % 360), 1),
        "string post, between the legs of the eye": arc(4.0, STRING_PULL - STRING_LIE + spare, STRING_PULL + STRING_LIE - spare),
        "cable post, between the legs of the eye": arc(8.0, CABLE_PULL - CABLE_LIE + s["spare_cable"], paths(s)["cable"][2][4] % 360),
        "hub, by the arm": arc(11.0, s["hub_end"] + 30.3, 344.86)}
    return dict(f4_groove_edge_lengths_mm=lengths, lumps=sorted(rows, key=lambda x: -x["mm3"]))


def mirror(tag):
    import gmsh
    from tools.inside_corners import inside_corners
    f = REPO / f"scratch/dp/{tag}_mirror.step"
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        o = gmsh.model.occ
        d = o.importShapes(str(REPO / step_of(tag)))
        v = o.getMass(*d[0])
        o.mirror(d, 0, 0, 1, 0)
        o.synchronize()
        w = o.getMass(*d[0])
        gmsh.write(str(f))
    finally:
        gmsh.finalize()
    r = inside_corners(f)
    return dict(volume_mm3=[round(v, 2), round(w, 2)], corners={k: len(q) for k, q in r.items()})


if __name__ == "__main__":
    f = Path(__file__).with_name("tracks.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in sys.argv[1:]:
        s, res[t] = SHAPES[t], dict(label="geometry; cord poses simulated")
        res[t]["kept_floor_ends_deg"] = {"string, on the cable post's flange": s["string_end"], "string, on the dead end": s["dead_end"], "cable, on the hub": s["hub_end"]}
        for k, g in (("cords", cords), ("cutter", lambda: cutter(t)), ("grooves", lambda: grooves(t)), ("swept", lambda: checks.swept(step_of(t))), ("mirror", lambda: mirror(t))):
            res[t][k] = g()
            print(k, json.dumps(res[t][k], indent=0)[:3500], flush=True)
            f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
