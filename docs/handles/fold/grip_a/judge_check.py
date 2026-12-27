"""HANDLE-GRIP: ergo/model/judge.py on the final parts found another pose of the hand (score 5.7, push sideways 30.2 against 30) than on hinge_up/1/result_clean (5.6, 25.7).
Here its search on the final parts is started from the pose it found for the other shape, and the other way round. Nothing in judge.py is changed. -> judge_check.json"""
import json
import sys
from argparse import Namespace
from pathlib import Path

import numpy as np

sys.path.insert(0, "C:/PX2work/scratch/ergo/model")
import judge as J  # noqa: E402

SHAPE = {"result_clean": "C:/PX2work/scratch/hinge_up/1/result_clean", "final": "C:/PX2work/scratch/grip/mockup/final"}
JUDGED = Path("C:/PX2work/scratch/ergo/model/judged")


def main():
    h, o = J.Hand(205.0, 95.0), {}
    pose = {n: np.array(json.loads((JUDGED / d / "judge.json").read_text())["x"]) for n, d in (("result_clean", "hinge_up_1_result_clean"), ("final", "mockup_final"))}
    for s, f in SHAPE.items():
        e = J.make_env(J.parts_of(Namespace(now=False, folder=f))[1])
        for p, x in pose.items():
            c = J.Case(h, 1, env=e)
            J.polish(c, [x], 30)
            m = J.metrics(c, c.x)
            o[f"shape {s}, search from the pose of {p}"] = {"score": round(float(m["cost"]), 2), "failed": [str(q) for q in J.fails(m)], **{n: round(float(v), 1) for n, v, _ in J.checks(m) if n.startswith(("push side", "room"))}}
            print(s, p, list(o.values())[-1], flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
