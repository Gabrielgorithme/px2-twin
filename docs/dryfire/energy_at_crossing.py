"""DRY-LOADS C.1: where the shot's energy is at the brace crossing (dry fire) or bolt exit (shots), p2_sized.

    python docs/dryfire/energy_at_crossing.py   -> docs/dryfire/energy_at_crossing.json (about 3 min)

shot_dynamics' own partition (ShotResult.exit_partition_J) on the twin's fields; simulated on assumed inputs.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))


def main():
    from dry_loads_study import setup_case
    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.sims.shot_dynamics.sim import GRAIN_G, simulate_kwargs

    out = {}
    for knob, e in (("b", 35.0), ("C", 40.0)):
        design, cad, polys, setup, e_shot, x_l, _ = setup_case(knob, e)
        f = setup.fields(222.5e3)
        rows = {}
        for gr in (0.0, 154.0, 250.0, 400.0):
            r = simulate(f, gr * GRAIN_G, e_shot, x_l, **simulate_kwargs())
            rows["dry" if gr == 0 else f"{gr:g}gr"] = {k: round(float(v), 4) for k, v in r.exit_partition_J.items()}
            rows["dry" if gr == 0 else f"{gr:g}gr"]["KE_bolt_J"] = round(float(r.KE_bolt_J), 4)
        out[f"{knob} E{e:g} EA222.5"] = {"E_shot_J": e_shot, "partition": rows}
        print(knob, e, json.dumps(out[f"{knob} E{e:g} EA222.5"]), flush=True)
    (HERE / "energy_at_crossing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
