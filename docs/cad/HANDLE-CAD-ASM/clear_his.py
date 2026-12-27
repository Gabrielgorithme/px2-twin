"""Last step of the clearances, after the replay: the down and folded positions read from his saved PX2 (px2_edit.py's record), the arm's whole way; merged into clearances.json (whose 16 positions came from the copy).
HandleStock, the hidden master of the two body halves, is left out. The right link and the rear spring use their own configuration's mesh. Runs outside SolidWorks."""
import sys
from clear import *

his = json.loads((ROOT / "scratch/px2_his.json").read_text())


def row(k, angle, gap):
    p, inv = his[k], np.linalg.inv(M(his[k]["A. Handles-1"]))
    r = {}
    for n in new:
        T = inv @ M(p["A. Handles-1/" + n])
        r[n] = [*T[:3, :3].T.ravel(), *(T[:3, 3] / 1e3)]
    return {"angle": angle, "key_gap_mm": gap, "places": r}


if __name__ == "__main__":
    print("shapes:", sorted(mesh[n] for n in new if "@Default" not in mesh[n]), "| meshes for them:", sorted(p.name for p in FINE.glob("*_*") if p.suffix.lower() == ".stl"))
    f = Path(__file__).parent / "clearances.json"
    out = json.loads(f.read_text(encoding="utf-8"))
    for part in ("overlap", "gap"):
        out[part] = {k: v for k, v in out[part].items() if "HandleStock" not in k}
    k = "HandleKey-1 / A. Handles-1/HandleMiddle-1"
    if out["overlap"].get(k, [0])[0] > 1:
        out["known_fault_key_at_its_solved_place_overlaps_the_tongue_mm3"] = out["overlap"][k][0]
    d = row("Preload Down", 6.0, 1.25)
    ref = {n: M(poses[0]["places"][n]) for n in new}
    print("his file against the copy, down, worst mm (key, lever and crank pin sit elsewhere on purpose):", sorted(((round(float(np.abs(M(d["places"][n]) - ref[n])[:3, 3].max()), 4), n) for n in new), reverse=True)[:6])
    at, res = one_pose((0, d, d))
    gaps, over = {}, {}
    for way, a, b, v, g, w in res:
        if "HandleStock" in b:
            continue
        q = f"{a} / {b}"
        if v:
            over[q] = [max(v, over.get(q, [0])[0]), w]
        elif g < SEE:
            gaps.setdefault(q, {})[way] = [g, w]
    out["overlap"] = {q: v for q, v in out["overlap"].items() if not v[1].startswith("6.0")} | {q: v for q, v in over.items() if v[0] > out["overlap"].get(q, [0])[0] or out["overlap"].get(q, [0, "6.0"])[1].startswith("6.0")}
    for q in out["gap"]:
        out["gap"][q] = {w: v for w, v in out["gap"][q].items() if not w.startswith("down")}
    for q, v in gaps.items():
        out["gap"].setdefault(q, {}).update(v)
    fo = next(r for r in poses if WAY(r) == "folded")
    out.pop("arm_to_folded_handle_mm", None)
    out["arm_way_deg"] = [0, 132.7]
    with Pool(3) as p:
        for name, fixed in (("arm_to_folded_handle_mm", False), ("arm_to_bow_body_cheeks_mm", True)):
            out[name] = min(p.map(arm_turn, [(float(t), fo, fixed) for t in np.r_[0:132.7:4, 132.7]]), key=lambda t: t[0])
            print(name, out[name], flush=True)
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("OVERLAPS")
    for q, v in sorted(out["overlap"].items(), key=lambda t: -t[1][0]):
        print("  ", q, v)
    print("DOWN, to the bow's parts")
    for q, v in sorted(gaps.items(), key=lambda t: min(x[0] for x in t[1].values())):
        if " / A. " in q:
            print("  ", q, v)
