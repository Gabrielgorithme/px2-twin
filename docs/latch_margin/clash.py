"""CLOSER-IN-SIM: does the nut clash with the closer or the midarm in what the twin shows?

    python -m docs.latch_margin.clash [build]          -> prints one line per place and pair, and docs/latch_margin/clash.json

Places: every sample of the timeline (the animation, cocking to shot) and every node of Play's closing and pull-away tables.
Outlines: the nut of the latch spec, the raw export for the closer's bushing, its pin and the midarm (cad_contact), put where the
sample's own poses put them. Overlap = how far the nut must be shrunk to come free (mm). Simulated poses, rigid outlines."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]


def depth(nut, other) -> float:
    if not nut.intersects(other):
        return 0.0
    lo, hi = 0.0, 5.0
    while hi - lo > 1e-3:
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if nut.buffer(-m).intersects(other) else (lo, m)
    return hi


def main(build: str) -> None:
    from shapely import affinity
    from shapely.geometry import Point, Polygon

    import px2_twin.toy.toy_latch  # noqa: F401  (registers Play's latch pack)
    from px2_twin.core.cycle_adapters import lever_joint
    from px2_twin.sims.latch_contact import cad_contact as CC
    from px2_twin.sims.latch_contact.latch_margin import drawn_closer
    from px2_twin.twin import toy_pack as T
    from px2_twin.twin.build import build_design, load_definition
    from px2_twin.twin.service import TwinService

    ds = build_design(load_definition(build))
    spec = json.loads(Path(ds.latch.profile_spec_file).read_text(encoding="utf-8"))
    N, lv, cg = tuple(ds.latch.nut_pivot_B), ds.lever, ds.carriage
    nut0 = affinity.translate(Polygon(spec["profiles_rel_B"]["nut"]), *N)
    sc, cl = CC._scene(CC.MESH_SET), drawn_closer(ds)
    arms = [CC._cut_y(CC._mesh(sc, CC.MIDARM), y) for y in CC.Y_MIDARM]
    e0, j0 = np.array(CC._pin_centre(sc, CC.REAR_DOWEL)), CC.midarm_joint(sc)
    a0 = math.atan2(*(j0 - e0)[::-1])

    def look(nut_deg: float, rear, joint, tilt: float) -> dict[str, float]:
        """nut_deg as latch_contact counts it (+ = opening)."""
        nut, rear = affinity.rotate(nut0, -nut_deg, origin=N), np.asarray(rear, float)
        if np.hypot(*(rear - N)) > 160.0:
            return {}
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        x, z = cl["pin_C"]
        pin = rear + (x * c - z * s, x * s + z * c)
        turn = math.degrees(math.atan2(*(np.asarray(joint) - rear)[::-1]) - a0)
        out = {"closer bushing": depth(nut, affinity.translate(affinity.rotate(cl["bush_C"], tilt, origin=(0, 0)), *pin)),
               "closer pin": depth(nut, Point(pin).buffer(1.5, 64))}
        out["midarm"] = max(depth(nut, affinity.translate(affinity.rotate(a, turn, origin=tuple(e0)), *(rear - e0))) for a in arms)
        return out

    def worst(rows) -> dict:
        r = {}
        n = 0
        for where, args in rows:
            n += 1
            for k, d in look(*args).items():
                if d > r.get(k, (-1.0, ""))[0]:
                    r[k] = (round(d, 4), where)
        return {"n": n, **{k: {"overlap_mm": d, "at": w} for k, (d, w) in r.items()}}

    svc = TwinService()
    svc.warm(build)
    tl = svc.timeline(build, bolt_gr=190.0, include_shapes=False)
    tl = json.loads(tl) if isinstance(tl, (str, bytes)) else tl
    xz = lambda p: (p["origin_B"][0], p["origin_B"][2])  # noqa: E731
    rows = []
    for i, s in enumerate(tl["samples"]):
        P = s["poses"]
        # the lever joint is the midarm's origin; B angle of the nut = - the sim's
        rows.append((f"{i} {s.get('segment', s.get('phase', ''))} rear pin {xz(P['carriage'])[0]:.2f}",
                     (-P["nut"]["angle_deg"], xz(P["carriage"]), xz(P["midarm"]), P["carriage"]["angle_deg"])))
    out = {"build": build, "timeline": worst(rows)}
    pack = T.get_pack(build, "latch")
    for t in ("close", "pull_away"):
        tab = pack["tables"][t]
        out[f"play {t}"] = worst((f"travel {x - cg.rear_stop_x_B:.3f}", (a, (x, cg.zR), lever_joint(
            lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, (x, cg.zR)), 0.0))
            for x, a in zip(tab["x"]["values"], tab["columns"]["nut_deg"]["values"]))
    nr = pack["manifest"]["reversal"]["no_return"]
    rowc = {c.id: c.value for c in svc._builds[build].res.checks}
    out["margin_mm"] = {"play": [nr["last_catch_turn_mm"], nr["first_miss_turn_mm"]], "check list": rowc["latch_turn_back_margin"],
                        "study": json.loads((REPO / "docs/latch_margin/margin.json").read_text(encoding="utf-8"))["result"]["last_catch_mm"]}
    Path(__file__).with_name("clash.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "p2_sized")
