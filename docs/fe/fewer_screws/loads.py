"""FEWER-SCREWS: the cushion's push on the front limb holder, per limb, at rest, full draw, 190 gr shot and dry fire.

Same root model and same histories as docs/cad/FRONT-SAFE/cushion_gap.py (limb E 37, every instant solved as if still), here with three
cushion stiffnesses. An instant in which the limb leaves its post has no solution in that model; its push is then bounded by moments about
the rear holder (cushion_gap.py's own bound). Simulated; the cushion's stiffness is assumed, never measured.
    python -m docs.fe.fewer_screws.loads      -> loads.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = REPO / "docs/cad/FRONT-SAFE/cushion_gap.py"


def main():
    from px2_twin.sims.draw_force.crown import CrownR300e
    from px2_twin.sims.draw_force.root import RootModel, RootOption
    ns = {"__file__": str(SRC), "__name__": "cushion_gap"}
    code = SRC.read_text(encoding="utf-8")
    assert code.rstrip().endswith("\nmain()")
    exec(compile(code.rstrip()[:-len("main()")], str(SRC), "exec"), ns)          # its states(), without its run
    st, ei = ns["states"]()
    out = {"label": "simulated on an assumed cushion stiffness, each instant solved as still", "push_N_per_limb": {}}
    for tpu in (26.0, 50.0, 100.0):
        rm = RootModel(RootOption(geometry=CrownR300e(), tpu_E_MPa=tpu), ei, 5.0)
        for k, rows in st.items():
            push, lost, why = [], [], {}
            for m, v, p in rows:
                try:
                    push.append(rm.solve(float(m), float(v), float(p))["cushion"]["R"] / 2)
                except Exception as e:
                    why[f"{type(e).__name__}: {e}"[:90]] = why.get(f"{type(e).__name__}: {e}"[:90], 0) + 1
                    lost.append(max(0.0, (v * 69 + abs(m)) / 58.9) / 2)
            r = dict(solved=len(push), not_solved=len(lost))
            if push:
                r |= dict(largest=round(max(push)), least=round(min(push)))
            if lost:
                r["why"] = why
                r["bound_off_post"] = round(max(lost))
            out["push_N_per_limb"][f"{k} | {int(tpu)} MPa"] = r
            print(k, tpu, r, flush=True)
    (HERE / "loads.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
