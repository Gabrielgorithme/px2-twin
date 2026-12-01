"""STR-13: coarse probe of the parts of a carrier region that STR-02's map never solved.

CAD-10's body-plate region (symmetric pair) has three parts. STR-02's map (x -240..-85, y -80..75) covers only the
middle one. The part forward of the cams (x -53..12) and the part outboard of the limb tips (y 94..132) get a coarse
probe here (and the between-limbs region above y 75 likewise): points spread over each part, at the cable length
that puts the cam at the CAD Load pose for that anchor and 15 mm shorter, rooted on both strain lines. If a probe point gives a valid build better than the searched
pick, the pattern search is seeded from it (buildable.pattern_search); otherwise the report says the part was probed
and what stops it.

Usage: python -m px2_twin.sims.string_opt.buildable_probe --workers 4
"""

from __future__ import annotations

import argparse
import json

from shapely.geometry import Point, box

from px2_twin.sims.string_opt.buildable import CAP_P1, CAP_P2, OUT, Store, evaluate, regions
from px2_twin.sims.string_opt.sweep import ref_cable_length

MAP_BOX = (-240.0, -80.0, -85.0, 75.0)  # x0, y0, x1, y1 of STR-02's anchor grid (docs/strings/map_sweep.csv)


def probe_points(n_per_part: int = 3) -> list[tuple[str, float, float]]:
    """Points in the part of each carrier region outside STR-02's anchor grid: the representative point of each
    unmapped piece and points spread over its bounding box, all at least 2 mm inside the region."""
    reg = regions()
    out = []
    for car in ("body", "between"):
        rest = reg[car].difference(box(*MAP_BOX))
        pieces = [rest] if rest.geom_type == "Polygon" else list(getattr(rest, "geoms", []))
        for i, g in enumerate(pieces):
            if g.geom_type != "Polygon" or g.area < 100.0:
                continue
            x0, y0, x1, y1 = g.bounds
            c = g.representative_point()
            pts = [(c.x, c.y)]
            for fx, fy in ((0.25, 0.5), (0.75, 0.5), (0.5, 0.25), (0.5, 0.75)):
                p = Point(x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))
                if g.buffer(-2.0).contains(p):
                    pts.append((p.x, p.y))
            for x, y in pts[:n_per_part]:
                out.append((f"{car}_unmapped{i}", round(x, 2), round(y, 2)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, required=True)
    a = ap.parse_args(argv)
    store = Store()
    jobs, meta = [], []
    for part, x, y in probe_points():
        try:
            l0 = ref_cable_length((x, y))
        except Exception as e:  # an anchor with no Load-pose reference
            meta.append(dict(part=part, x=x, y=y, error=str(e)[:100]))
            continue
        for ls in (l0 - 15.0, l0):
            for cap, d0 in ((CAP_P2, 40.0), (CAP_P1, 20.0)):
                jobs.append((x, y, round(ls, 3), cap, d0))
                meta.append(dict(part=part, x=x, y=y, ls=round(ls, 3), cap=cap))
    rows = store.solve(jobs, a.workers)
    res = []
    for j, r in zip(jobs, rows):
        fam = "P2" if j[3] < 0.9 else "P1_w30"
        e = evaluate(r, fam)
        res.append(dict(x=j[0], y=j[1], ls=j[2], cap=j[3], status=r.get("status"), why=e["why"], flat=e["flat"],
                        E_J=e.get("E_J"), strain=e["eps"], min_Ts_N=r.get("min_Ts_N"),
                        cam_rot_deg=r.get("cam_rot_deg"), stored_ref_J=r.get("stored_J")))
    (OUT / "probe_results.json").write_text(json.dumps(dict(points=meta, results=res), indent=1, default=str))
    for x in res:
        print(x)


if __name__ == "__main__":
    main()
