"""CAD-RESYNC-BAR: the bar's three stress pictures on the shape saved 2 January (bar_solve.py alone), each entry in place in CAD-RESYNC-KNOB's manifest file, same load cases. The knobs' pictures stay: the knob did not change.

    python docs/cad/CAD-RESYNC-BAR/fields.py archive | entries | shapes     (archive, entries, then python -m tools.fe export-all, shapes, python -m tools.fe.mesh_edges)"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe import twin  # noqa: E402

TASK, SET, H = "CAD-RESYNC-BAR", "px2_2027-01-02", "docs/cad/CAD-RESYNC-BAR"
MAN, PART = twin.FIELDS / "manifest.d/CAD-RESYNC-KNOB.json", "Tensioner#1"
KIND = {"shot_190gr_1520N_flush": "shot", "latched_580N_flush": "latched", "dry_fire_5050N_flush": "dry"}
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731


def archive():
    src, to, n = twin.FIELDS / "Tensioner", twin.FIELDS / f"_archive/{TASK}_superseded/Tensioner", 0
    for c in KIND:
        for f in sorted(src.glob(c + ".*")):
            to.mkdir(parents=True, exist_ok=True)
            if not (to / f.name).exists():
                shutil.copy2(f, to / f.name)
                n += 1
    print(n, "files copied to", to.relative_to(REPO).as_posix())


def entries():
    bar, s = J(f"{H}/bar_alone.json"), J(f"{H}/effort_src.json")
    j, b = s["joint"], s["bar"]
    judged = (f"the bar alone: the screw's steady squeeze round the hole is not in this solve; judged in contact ({H}/effort_src.json: {j['hole_edge']['at_N_MPa'][1][1]:.0f} MPa, u {j['hole_edge']['at_N_MPa'][1][1] / 460:.2f} in a dry fire, over the 0.85 target and accepted by Gabriel on 2 January 2027; "
              f"u {j['hole_edge_fatigue']['at_N_MPa'][0][1] / 338:.2f} over 25 000 shots)")
    text = MAN.read_text(encoding="utf-8")
    d = json.loads(text)
    for e in d["entries"]:
        if e["part"] != PART:
            continue
        k = KIND[e["load_case"]]
        q = bar[k]
        e["fe_key"] = q["key"]
        e["source"] = f"the bar alone, linear, on his part of 2027-01-02 (TENS-BAR-CAD), {H}/bar_solve.py alone {k}; two meshes, 74 000 and 120 000 nodes"
        if k == "dry":
            top, low = (q["places"][n][0][0] for n in ("corner, top", "corner, low"))
            e["source"] += (f". Corner at the mount, top edge {top:.0f} MPa here, {b['contact_top_MPa']:.0f} in the contact solve of the whole joint; lower edge {low:.0f} here, the arm following at once. "
                            f"With the arm ringing u {b['ring_top_u']:.2f} at the top edge and {b['ring_low_u']:.2f} at the lower one, 0.90 with the arm's frequencies 3 % off (Effort rows tensioner_rear_corner, tensioner_low_edge)")
        e["scaling"].update(ref_load_N=q["Ts_N"], ref_source=f"{H}/bar_alone.json")
        for n in e["not_converged"]:
            if n["where"].startswith("knob joint"):
                n["note"] = judged
        print(e["load_case"], e["fe_key"])
    MAN.write_text(json.dumps(d, indent=1, ensure_ascii=text.isascii()) + "\n", encoding="utf-8", newline="\n")


def shapes():
    F.write([F.make_row(e, p, mesh_set=SET, note=f"solved on {H}/steps/Tensioner.step, the saved part") for e, p in F.targets() if p == PART])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
