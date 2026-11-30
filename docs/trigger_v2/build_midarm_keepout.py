"""Builds data/cad_snapshots/trigger_v3_midarm_keepout.json: the region the midarm plates sweep through, seen in the
sear's and the trigger's rest frames, over the cocking cycle near the rear stop (rear-pin x < -178).

Coupled, with margins: for every latch-sim frame of the given preset, the midarm is posed at the frame's rear-pin x
(and x +-0.25 mm), and seen from the part at the frame's angle (and +-2 deg). Only y layers that overlap the part's
layer count. The trigger_v3 generator subtracts it (plus midarm_clear_mm) from the sear plates and from the
material it ADDS to the trigger (pad, bridge). Today's trigger outline is left alone: its own clash with the
midarm is a CAD item (see 04_handoff.md, IF-2).

The keep-out depends on the motion, the motion barely on the cut (it removes no contact geometry); rebuild it and
check that the frames didn't move if the layout changes.
Run from DigitalTwin/:  python docs/trigger_v2/build_midarm_keepout.py [preset]"""
import json, sys, hashlib
from pathlib import Path
import numpy as np
from shapely import affinity
from shapely.geometry import mapping
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))
import envelope_check as E
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G

DA, DX, X_MAX = 2.0, 0.25, -178.0
REAR_STOP = E.LK["rear_pin_x_rear_stop_B"]
LAYERS = {"sear_centre": ("sear_deg", "S", [(-3.5, 3.5)]),
          "sear_cheek": ("sear_deg", "S", [(3.55, 5.3), (-5.3, -3.55)]),
          "trigger": ("trigger_deg", "T", [(-5.25, 5.25)])}
OUT = ROOT / "data/cad_snapshots/trigger_v3_midarm_keepout.json"


def rings(g):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.area > 1e-4:
            out.append({"exterior": [list(map(lambda v: round(v, 4), c)) for c in p.exterior.coords[:-1]],
                        "interiors": [[list(map(lambda v: round(v, 4), c)) for c in r.coords[:-1]] for r in p.interiors]})
    return out


def main(preset="trigger_v3_candidate"):
    d = load_preset(preset); d.solver.latch_convergence_check = False
    lc = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    spec = json.loads((ROOT / "data/cad_snapshots" / d.latch.profile_spec_file).read_text())
    p = {**{k: v for k, v in G.DEFAULTS.items()}, **spec["parameters"]}
    L = G.derive(p)
    frames = [f for f in lc["frames"] if f["rear_pin_B"][0] < X_MAX]
    acc = {k: [] for k in LAYERS}
    for f in frames:
        x0 = f["rear_pin_B"][0]
        for xs in sorted({max(x0 - DX, REAR_STOP), x0, min(x0 + DX, X_MAX)}):
            mids = E.pose_midarm(xs)
            for k, (ang, piv, ys) in LAYERS.items():
                a0, P = f[ang], L[piv]
                for m in mids:
                    if not any(E.y_overlap(y, m["y"]) for y in ys):
                        continue
                    for a in (a0 - DA, a0, a0 + DA):
                        if k == "trigger":
                            a = max(a, 0.0)
                        # part at angle a (sim deg, B rotation = -a about P): bring the midarm into the part's rest frame
                        g = affinity.rotate(m["posed"], a, origin=tuple(P))
                        acc[k].append(affinity.translate(g, -P[0], -P[1]))
    out = {"version": 1, "units": "mm", "frame": "B, relative to the part's pivot, part at rest (0 deg)",
           "source": {"preset": preset, "envelope": "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json",
                      "envelope_sha256": hashlib.sha256((ROOT / "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json").read_bytes()).hexdigest(),
                      "frames": len(frames), "rear_pin_x_max": X_MAX, "margin_deg": DA, "margin_x_mm": DX},
           "keepout_rel": {k: rings(unary_union(v).simplify(0.01)) for k, v in acc.items()}}
    OUT.write_text(json.dumps(out, indent=1))
    print("wrote", OUT, {k: round(unary_union(v).area, 1) for k, v in acc.items()})


if __name__ == "__main__":
    main(*(sys.argv[1:] or []))
