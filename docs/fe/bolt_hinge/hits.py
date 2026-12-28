"""BOLT-HINGE: every push of the loose string on the bolt hold arm, from all dry fires already run with the arm in the string's way. -> hits.json

    python -m docs.fe.bolt_hinge.hits        reads the runs kept in the worktrees' scratch/settle (not in git); run once

Runs: docs/dryfire/hits (2 x 30 sets of inputs and the likely one), docs/dryfire/guide_hold (guide today / held / again, first version and final),
docs/dryfire/guide_glue (guide glued / closed pockets, the shape that was chosen). Same string model, same 30 sets of inputs, 60 to 120 ms: later swings are
chaotic, so each is another throw of the same dice. Force on the ARM, both string halves together, mean over 1 us; place in frame B. Simulated on assumed inputs."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WT = Path("C:/PX2work/wt2")
SETS = ("w2/scratch/settle/hits", "w5/scratch/settle/gh_first", "w5/scratch/settle/guide_hold", "w5/scratch/settle/guide_hold_first", "w1/scratch/settle/guide_glue")
ARM = 3                                                                 # the arm's place in the model's list (behind.py: first of the parts behind)


def main():
    out, seen, count = {}, {}, {}
    for s in SETS:
        for f in sorted((WT / s).glob("*.npz")):
            z = np.load(f)
            if "ys" not in z.files or len(z["ys"]) < 5:
                continue
            assert abs(z["ys"][ARM] - 0.75e-3) < 1e-9, f
            h = z["hits"]
            sig = hashlib.sha256(h.tobytes() + z["rows"].tobytes()).hexdigest()
            name = s.split("/")[-1] + "/" + f.stem
            if sig in seen:
                print("same run twice:", name, seen[sig])
                continue
            seen[sig] = name
            count[s.split("/")[-1]] = count.get(s.split("/")[-1], 0) + 1
            a = h[:, ARM]
            k = a[:, 2] > 0.5
            if k.any():
                out[name] = dict(us=z["rows"][k].tolist(), forward_N=(-a[k, 0]).round(1).tolist(), up_N=(-a[k, 1]).round(1).tolist(),
                                 x_mm=(a[k, 3] * 1e3).round(2).tolist(), z_mm=(a[k, 4] * 1e3).round(2).tolist())
    doc = dict(label="simulated on assumed inputs; force on the arm, both string halves, mean over 1 us, frame B", runs=count, runs_total=sum(count.values()), runs_that_hit=len(out), hits=out)
    (HERE / "hits.json").write_text(json.dumps(doc) + "\n", encoding="utf-8", newline="\n")
    print(count, sum(count.values()), len(out))


if __name__ == "__main__":
    main()
