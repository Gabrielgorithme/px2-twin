"""Can the left half come off sideways with the bow strung? Three clamp screws and the left long link off first; half, its walnut, lever and lever screw move together. -> slide.json
grip_a's meshes with this task's changes, handle down and folded, exact overlaps in steps of 0.5 mm."""
import json
from pathlib import Path

import newshape as Q
import swing as W

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    N = W.load()
    for n, s in (("bone left", 1), ("bone right", -1)):
        N[n] = Q.pocket(N[n], s)
    print({n: (W.KIND[n], [round(x, 1) for x in m.bounding_box()]) for n, m in N.items()})
    E, _ = W.his_bow()
    move = [n for n in N if n == "bone left" or ("left" in n and "wood" in n) or n.startswith("lever")]
    off = [n for n in N if "screw" in n.lower() or ("long link" in n and "left" in n)]
    o = {"label": "simulated, exact meshes", "moves": move, "taken_off_first": off, "handle": {}}
    for name, way in (("down", 0), ("folded", 1)):
        at = {n: m.transform(W.np.asarray(W.S.where(W.KIND[n], way, 0))[:3, :4]) for n, m in N.items() if n not in off}
        rest = {n: m for n, m in at.items() if n not in move} | E
        start, worst = {}, {}
        for k in range(0, 61):
            for n in move:
                if n not in at:
                    continue
                q = at[n].translate([0, 0.5 * k, 0])
                for r, m in rest.items():
                    if W.near(q, m, 0) and (v := (q ^ m).volume()) > 0.05:
                        if k == 0:
                            start[f"{n} / {r}"] = round(v, 2)
                        if v > worst.get(f"{n} / {r}", [0])[0]:
                            worst[f"{n} / {r}"] = [round(v, 2), 0.5 * k]
        o["handle"][name] = {"overlaps_mm3_before_moving": start, "worst_overlap_mm3_at_mm_out": worst}
        print(name, json.dumps(o["handle"][name], indent=1), flush=True)
    (HERE / "slide.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
