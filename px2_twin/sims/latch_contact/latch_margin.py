"""TWIN-TRUTH-FIX: how far short of the rear stop the carriage can turn back with the sear still getting in front of the nut.

latch_contact always cocks to the stop as drawn, so it always latches. This runs its own closing stroke, keeps the sim's
state at every travel step near the stop, and pulls away from there: the last step that still latches is the margin of the
latch, in mm of carriage travel (simulated, rigid outlines). Play's latch pack finds the same point with whole strokes
(toy_latch.solve_latch, reversal.no_return). A part that puts the closing pin that much too far forward costs the same.
"""

from __future__ import annotations

import copy
from typing import Any, Callable

NEAR_MM = 2.0      # states kept from this travel to the stop
AWAY_MM = 3.0      # the sear holds the nut, or not, well before this travel on the way out
START_MM = 8.0     # the closer meets the open nut at 4.8 mm: nothing touches the nut before


def catches(sim, step: float) -> bool:
    """Pull away from this state (a copy: the state is kept) and say whether the nut is held."""
    s = copy.deepcopy(sim)
    s.move_to(AWAY_MM, "pull_away", None, travel_step=step)
    return bool(s.latched)


def turn_back_margin(design, cad, edit: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    """{"last_catch_mm", "first_miss_mm"} on the sim's travel steps, last_catch_mm None when it misses at the stop itself.
    ``edit`` changes the sim's cfg in place first (a tolerance)."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim

    cfg = _build_latch_cfg(design, cad)
    cfg["travelMax"] = START_MM
    if edit is not None:
        edit(cfg)
    sim = _LatchSim(cfg)
    sim.reset()
    step = float(design.solver.latch_travel_step_mm)
    n = int(round(NEAR_MM / step))
    sim.move_to(n * step, "approach", None, travel_step=step)
    kept = {n: copy.deepcopy(sim)}
    for k in range(n - 1, -1, -1):
        sim.move_to(k * step, "approach", None, travel_step=step)
        kept[k] = copy.deepcopy(sim)
    if not catches(kept[0], step):
        return {"last_catch_mm": None, "first_miss_mm": 0.0, "nut_at_stop_deg": float(sim.nut.deg)}
    lo, hi = 0, n
    if catches(kept[n], step):
        raise RuntimeError(f"still latches {NEAR_MM} mm short of the stop")
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (m, hi) if catches(kept[m], step) else (lo, m)
    return {"last_catch_mm": round(lo * step, 4), "first_miss_mm": round(hi * step, 4), "nut_at_stop_deg": float(sim.nut.deg)}


# ---- the closer as drawn (CAD export), and what it does beside the midarm ----------------------------------------------
# latch_contact's own closer pin and bushing come from the 2026-11-29 STEP, whose carriage stood 2.28 deg tilted, and they are
# used on a level carriage: the pin is 0.49 mm from the drawn one (0.43 mm forward, 0.22 mm low) and the bushing is an old one.
CLOSER_DOWEL, CLOSER_BUSH, MIDARM = "3x7.5 Dowel#1", "2x1 Oblong Slider Trimmed#1", "PlateMidarmV2#1"
CLOSER_BUSH_M = "Mirror2x1 Oblong Slider Trimmed#1"      # its mirror on the other plate, a file of its own
REAR_DOWEL, FRONT_DOWEL = "5x33 Dowel#1", "3x33 Dowel#1"
Y_BUSH = 3.0                 # the bushing's collar, the only part of it as wide as the nut reaches (nut |y| <= 3.31)
Y_MIDARM = (0.6, 1.5, 2.4)   # the midarm's thin eye, inside the nut's width
BUSH_TURN_DEG = 90.0         # stowed drawing to straight slot: long side along the slot, no half turn on the way


def _centre(sc, node: str, y: float):
    import numpy as np

    from px2_twin.sims.latch_contact import cad_contact as CC

    s = CC._mesh(sc, node).section(plane_origin=[0.0, y, 0.0], plane_normal=[0.0, 1.0, 0.0])
    q = np.vstack([np.asarray(e) for e in s.discrete])[:, [0, 2]]
    return (q.max(0) + q.min(0)) / 2


def _place(g, src, dst, deg: float):
    from shapely import affinity

    return affinity.translate(affinity.rotate(g, deg, origin=tuple(src)), dst[0] - src[0], dst[1] - src[1])


def drawn_closer(design, mesh_set: str | None = None) -> dict[str, Any]:
    """{"pin_C": the closer pin in the level carriage frame, "bush_C": its bushing about that pin} from the CAD export."""
    import math

    from px2_twin.sims.latch_contact import cad_contact as CC

    sc = CC._scene(mesh_set or CC.MESH_SET)
    r, f, c = (_centre(sc, n, 5.0) for n in (REAR_DOWEL, FRONT_DOWEL, CLOSER_DOWEL))
    cg = design.carriage
    a = math.atan2(cg.zF - cg.zR, cg.dx) - math.atan2(f[1] - r[1], f[0] - r[0])
    dx, dz = c - r
    pin = (dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a))
    cut, other = CC._cut_y(CC._mesh(sc, CLOSER_BUSH), Y_BUSH), CC._cut_y(CC._mesh(sc, CLOSER_BUSH_M), -Y_BUSH)
    if cut.hausdorff_distance(other) > CC.TOL_MM:
        raise RuntimeError("the two closer bushings do not have the same outline: solve each side")
    return {"pin_C": pin, "bush_C": _place(cut, c, (0.0, 0.0), BUSH_TURN_DEG)}


def put_drawn_closer(cfg: dict[str, Any], closer: dict[str, Any]) -> None:
    """The drawn closer in place of the sim's own (its frame has x turned round: forward = -x)."""
    p, b = cfg["slider"]["pins"][2], cfg["bushings"][0]
    assert p["name"] == "closer rod" and b["name"] == "closer bushing"
    p["p"] = [-closer["pin_C"][0], closer["pin_C"][1]]
    b["poly"] = [[-x, z] for x, z in list(closer["bush_C"].exterior.coords)[:-1]]


def pinch(design, closer: dict[str, Any], mesh_set: str | None = None) -> dict[str, float]:
    """How far short of the rear stop the nut is held between the closer's bushing and the midarm's eye: from there on the
    bushing asks for a nut more closed than the midarm lets it be. Drawn outlines, rigid; 0 = never."""
    import json
    import math
    from pathlib import Path

    import numpy as np
    from shapely import affinity
    from shapely.geometry import Polygon

    from px2_twin.sims.latch_contact import cad_contact as CC

    sc = CC._scene(mesh_set or CC.MESH_SET)
    spec = json.loads(Path(design.latch.profile_spec_file).read_text(encoding="utf-8"))
    n = spec["pivots_B"]["nut"]
    nut0 = affinity.translate(Polygon(spec["profiles_rel_B"]["nut"]), *n)
    nut = lambda a: affinity.rotate(nut0, -a, origin=tuple(n))  # noqa: E731
    cuts = [CC._cut_y(CC._mesh(sc, MIDARM), y) for y in Y_MIDARM]
    e0 = _centre(sc, REAR_DOWEL, 5.0)
    far = np.vstack([np.asarray(e) for e in CC._mesh(sc, MIDARM).section(plane_origin=[0, 1.5, 0], plane_normal=[0, 1, 0]).discrete
                     if abs(np.ptp(np.asarray(e)[:, 0]) - 3.1) < 0.05])[:, [0, 2]]      # the lever joint's 3.1 mm hole
    j0 = (far.max(0) + far.min(0)) / 2
    lv, cg = design.lever, design.carriage
    (px, pz), r, L = lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm
    assert abs(math.dist(e0, j0) - L) < 0.02, "not the lever joint's hole"

    def angles(short: float) -> tuple[float, float]:
        ex, ez = cg.rear_stop_x_B + short, cg.zR
        D = math.hypot(ex - px, ez - pz)
        a = (r * r - L * L + D * D) / (2 * D)
        h = math.sqrt(r * r - a * a)
        jx, jz = px + a * (ex - px) / D + h * (ez - pz) / D, pz + a * (ez - pz) / D - h * (ex - px) / D
        turn = math.degrees(math.atan2(jz - ez, jx - ex) - math.atan2(j0[1] - e0[1], j0[0] - e0[0]))
        arms = [_place(c, e0, (ex, ez), turn) for c in cuts]
        bush = affinity.translate(closer["bush_C"], ex + closer["pin_C"][0], ez + closer["pin_C"][1])
        free = lambda x, gs: all(nut(x).intersection(g).area <= 2e-3 for g in gs)  # noqa: E731
        ask = next((x for x in np.arange(30.0, -30.0, -0.1) if free(x, [bush])), -30.0)
        let = next((x for x in np.arange(20.0, -30.0, -0.1) if not free(x, arms)), -30.0) + 0.1
        return float(ask), float(let)

    lo, hi = 0.0, 3.0
    ask, let = angles(lo)
    if ask >= let:
        return {"short_mm": 0.0, "nut_deg": ask, "at_stop_ask_deg": ask, "at_stop_let_deg": let}
    while hi - lo > 0.01:
        m = 0.5 * (lo + hi)
        x, y = angles(m)
        lo, hi = (m, hi) if x < y else (lo, m)
    return {"short_mm": round(hi, 2), "nut_deg": round(angles(hi)[0], 1), "at_stop_ask_deg": round(ask, 1), "at_stop_let_deg": round(let, 1)}


# ---- the page's check list ---------------------------------------------------------------------------------------------
def latch_key(design, cad, mesh_set: str | None = None) -> str:
    """What the study's figures belong to: the sim's outlines, pivots, pins and stops, and the drawn parts of the export."""
    import hashlib
    import json

    from px2_twin.sims.latch_contact import cad_contact as CC
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg

    cfg = _build_latch_cfg(design, cad)
    keep = {k: cfg[k] for k in ("nut", "slider", "bushings", "parts")}
    lv = design.lever
    keep["lever"] = [lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm, design.carriage.rear_stop_x_B]
    glb = CC.glb_path(mesh_set or CC.MESH_SET)
    keep["glb"] = hashlib.sha256(glb.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(keep, sort_keys=True, default=str).encode()).hexdigest()


def margin_checks(design, cad) -> list:
    """The latch's margin and the nut's pinch as two rows of the check list, from docs/latch_margin/margin.json (12 minutes of
    solves). Another latch than the study's gets no number."""
    import json

    from px2_twin.core.schema import CheckResult
    from px2_twin.sims.latch_contact import cad_contact as CC

    d = json.loads((CC.REPO / "docs" / "latch_margin" / "margin.json").read_text(encoding="utf-8"))
    names = {"latch_turn_back_margin": "Latch margin: how far short of the rear stop a pull still latches",
             "latch_nut_pinch": "Nut held between closer and midarm before the rear stop"}
    if latch_key(design, cad) not in d["latch_keys"]:
        return [CheckResult(id=i, sim="latch_contact", name=n, value="not solved for this latch", status="WARN",
                            note="Run python -m docs.latch_margin.study.") for i, n in names.items()]
    r, p, own = d["result"], d["pinch"]["as_drawn"], d["sims_own_closer"]
    need = round(r["margin_mm"] - r["margin_1_in_100_mm"], 2)
    out = [CheckResult(
        id="latch_turn_back_margin", sim="latch_contact", name=names["latch_turn_back_margin"], value=r["last_catch_mm"], limit=need,
        unit="mm", margin=round(r["last_catch_mm"] - need, 3), status="PASS" if r["last_catch_mm"] >= need else "WARN",
        note=f"Latches {r['last_catch_mm']:g} mm short, misses at {r['first_miss_mm']:g} mm, with the closer pin and bushing as drawn. "
             f"{need:g} mm is what 99 of 100 bows need with garage tolerances (assumed, a guide and not a rule); {r['missing']} of "
             f"{r['draws']} drawn bows miss. The animation's own closer sits 0.49 mm off the drawing and would give {own['last_catch_mm']:g} mm.")]
    s = p["short_mm"]
    out.append(CheckResult(
        id="latch_nut_pinch", sim="latch_contact", name=names["latch_nut_pinch"], value=s, limit=0.0, unit="mm", margin=round(-s, 2),
        status="WARN" if s > 0.0 else "PASS",
        note=f"On the drawn parts the closer pushes the nut onto the midarm {s:g} mm before the stop (rigid outlines, CAD export); the latch has "
             "caught before that. The animation does not show it: its closer is not the drawn one." if s > 0.0 else "Clear up to the stop."))
    return out
