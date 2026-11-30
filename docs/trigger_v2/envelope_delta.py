"""R13 envelope, delta form: what does the new latch group add, against the posed midarm, beyond what today's
NutV2 / Sear / TriggerLeft+Right already occupy at the same rear-pin position?

Why a delta: Gabriel's answer at Gate 0 is that midarm vs today's trigger is resolved in CAD (midarm split + pocket).
The y stack of today's parts isn't in the envelope export (they were excluded as "being redesigned") and the
mid-November STEP is stale (midarm moved 0.5 mm in y since). Comparing like with like in the same y layers removes
the y-stack uncertainty: any overlap today's parts also have is the CAD's existing arrangement (flagged separately
when it exists), any *new* overlap is mine to fix or to hand over as a plate change.

Run from DigitalTwin/:  python docs/trigger_v2/envelope_delta.py [candidate_preset] [baseline_preset]"""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))
import envelope_check as E
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G

PHASES = ("approach", "rear_stop", "pull_away", "trigger_pull", "fire")
Y_NUT = (-3.3, 3.3); Y_FULL = (-5.25, 5.25)


def run(preset):
    d = load_preset(preset); d.solver.latch_convergence_check = False
    return d, TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]


def rot(g, deg, piv):
    return affinity.rotate(g, -deg, origin=tuple(piv))


_TODAY = {}


def today_parts(cad, f, nut_pivot):
    N, S, T = np.array(nut_pivot), np.array(cad.sear_pivot_B), np.array(cad.trigger_pivot_B)
    if not _TODAY:
        mk = lambda rel, piv: Polygon([tuple(piv + np.asarray(q)) for q in rel]).buffer(0)
        _TODAY.update(nut=mk(cad.nut_poly_rel, N), sear=mk(cad.sear_poly_rel, S), trig=mk(cad.trigger_poly_rel, T))
        _TODAY["trig_up"] = _TODAY["trig"].intersection(E.trigger_thick_zone(cad))
    return [("nut", Y_NUT, rot(_TODAY["nut"], f["nut_deg"], N)),
            ("sear", Y_FULL, rot(_TODAY["sear"], f["sear_deg"], S)),
            ("trigger", (-3.75, 3.75), rot(_TODAY["trig"], f["trigger_deg"], T)),
            ("trigger outer", (3.75, 5.25), rot(_TODAY["trig_up"], f["trigger_deg"], T)),
            ("trigger outer", (-5.25, -3.75), rot(_TODAY["trig_up"], f["trigger_deg"], T))]


def main(cand="trigger_v3_candidate", base="frozen_cad_nut_z16", min_area=0.01):
    cad = load_snapshot().latch
    dc, lc = run(cand); _, lb = run(base)
    spec = json.loads((ROOT / "data/cad_snapshots" / dc.latch.profile_spec_file).read_text())
    p = {**G.DEFAULTS, **spec["parameters"]}; Lnom = G.derive(p)
    stow = E.LK["rear_pin_x_stow_B"]
    bfr = [f for f in lb["frames"] if f["phase"] in PHASES and f["rear_pin_B"][0] < stow]
    bx = np.array([f["rear_pin_B"][0] for f in bfr])
    worst, today_flags = {}, {}
    for f in [f for f in lc["frames"] if f["phase"] in PHASES and f["rear_pin_B"][0] < stow]:
        xs = f["rear_pin_B"][0]
        mids = E.pose_midarm(xs)
        # today's parts at every baseline frame within 0.25 mm of this rear-pin x (same carriage position)
        near = [bfr[i] for i in np.where(np.abs(bx - xs) <= 0.25)[0]] or [bfr[int(np.argmin(np.abs(bx - xs)))]]
        for m in mids:
            today_ov = []
            for bf in near:
                for nm, yr, g in today_parts(cad, bf, lb["nut_pivot_B"]):
                    if E.y_overlap(yr, m["y"]):
                        ov = g.intersection(m["posed"])
                        if ov.area > min_area:
                            today_ov.append(ov)
                            k = (nm, m["name"], m["y"])
                            if ov.area > today_flags.get(k, {"area": 0})["area"]:
                                today_flags[k] = {"area": round(ov.area, 2), "rear_pin_x": round(xs, 2), "bounds": [round(v, 1) for v in ov.bounds]}
            today_u = unary_union(today_ov) if today_ov else Polygon()
            for nm, yr, g in E.parts_at(spec, p, Lnom, f, cad):
                if not E.y_overlap(yr, m["y"]):
                    continue
                ov = g.intersection(m["posed"])
                if ov.area <= min_area:
                    continue
                new = ov.difference(today_u)
                k = (nm, m["name"], m["y"])
                if new.area > worst.get(k, {"area": 0})["area"]:
                    worst[k] = {"area": round(new.area, 3), "phase": f["phase"], "t": f["t_mm"], "rear_pin_x": round(xs, 2),
                                "angles": [f["nut_deg"], f["sear_deg"], f["trigger_deg"]], "bounds": [round(v, 1) for v in new.bounds]}
    print("== NEW overlap (new part minus today's parts, same midarm pose) ==")
    for k, v in sorted(worst.items(), key=lambda kv: -kv[1]["area"]):
        if v["area"] > min_area:
            print(k, v)
    print("== today's parts already overlapping the posed midarm (same y-layer assumption) ==")
    for k, v in sorted(today_flags.items(), key=lambda kv: -kv[1]["area"]):
        print(k, v)
    return worst, today_flags


if __name__ == "__main__":
    main(*(sys.argv[1:] or []))
