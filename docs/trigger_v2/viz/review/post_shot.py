"""Reviewer: state after a shot + trigger let go (end of latch_contact auto_test: release() + relax(60), not framed),
compared with the state reset() builds to start the cycle. mc11_93 start-up question.
    python docs/trigger_v2/viz/review/post_shot.py <dev.json or '{}'> <out.json>"""
import copy, json, sys, tempfile
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3
from px2_twin.sims.latch_contact import sim as L
from px2_twin.core.cad_import import load_snapshot


def state(s):
    return {"nut": round(s.nut.deg, 3), "sear": round(s.searB.deg, 3), "trigger": round(s.trigB.deg, 3)}


def main(dev_arg, out):
    dev = json.loads(Path(dev_arg).read_text()) if dev_arg.endswith(".json") else json.loads(dev_arg)
    params = {**G3.SPEC["parameters"], **{k: v for k, v in dev.items() if not k.startswith("_")}}
    spec = {**G3.SPEC, **copy.deepcopy(G3.G.generate(params)), "parameters": params}
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    p = Path(tempfile.mkdtemp()) / "s.json"; p.write_text(json.dumps(spec))
    rows = []
    for mu in (0.05, 0.15, 0.30):
        d = G3.BASE.model_copy(deep=True); d.latch.profile_spec_file = str(p); d.latch.mu = mu
        d.latch.nut_pivot_B = (G3.BASE.latch.nut_pivot_B[0] + piv["nut"][0], G3.BASE.latch.nut_pivot_B[1] + piv["nut"][1])
        cad = load_snapshot()
        s = L._LatchSim(L._build_latch_cfg(d, cad))
        s.reset(); after_reset = state(s)
        res, frames, _ = s.auto_test(travel_step=d.solver.latch_travel_step_mm, lt_spec=d.latch,
                                     trigger_step_deg=d.solver.latch_trigger_step_deg)
        after_shot = state(s)
        rows.append({"mu": mu, "after_reset": after_reset, "after_shot_trigger_released": after_shot,
                     "captured": res["captured"], "released": res["released"], "maxInterf": res["maxInterf"]})
        print(rows[-1], flush=True)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
