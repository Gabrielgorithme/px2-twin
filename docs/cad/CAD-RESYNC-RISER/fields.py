"""CAD-RESYNC-RISER: the riser halves' and the Tensioner's stress pictures on their solves of the shape saved 12-30 (riser_solve.json, tensioner_solve.json).

The six entries keep their name, place, limit and scaling in manifest.d/CAD-RESYNC-BOW.json; the old field files are copied to data/fe_fields/_archive/CAD-RESYNC-RISER_superseded first.
    python docs/cad/CAD-RESYNC-RISER/fields.py archive | entries | shapes     (archive, entries, then python -m tools.fe export-all, shapes, python -m tools.fe.mesh_edges)
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe import twin  # noqa: E402

TASK, SET = "CAD-RESYNC-RISER", "px2_2026-12-30"
MAN, ARCH = twin.FIELDS / "manifest.d/CAD-RESYNC-BOW.json", twin.FIELDS / f"_archive/{TASK}_superseded"
PARTS = ("RiserLeft#1", "RiserRight#1", "Tensioner#1")
J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
EVENT = {"latched": "bow latched", "shot": "design shot (190 gr, limb E 37)", "dry": "one dry fire"}


HOLD = {"where": "corner of the seat the body grips", "at_B": [-306.17, 17.83, 23.0], "radius_mm": 3.0,
        "note": "the model holds this seat rigidly, so the stress at its edge has no limit (1331 MPa in the dry fire, finer mesh 1336) and is not read; judged a support effect, not proven (docs/handoffs/RISER-CORNER-CAD.md)"}


def mine(e):
    return e["part"] in PARTS


def archive():
    n = 0
    for e, part in F.targets():
        if part in PARTS:
            src = twin.FIELDS / twin._safe(part)
            for f in (src / f"{e['load_case']}.json", *(src / q for q in J(src / f"{e['load_case']}.json")["files"].values() if isinstance(q, str) and q.startswith(e["load_case"]))):
                (ARCH / src.name).mkdir(parents=True, exist_ok=True)
                if not (ARCH / src.name / f.name).exists():
                    shutil.copy2(f, ARCH / src.name / f.name)
                    n += 1
    print(n, "files archived")


def entries():
    r, t, d = J(HERE / "riser_solve.json")["cases"], J(HERE / "tensioner_solve.json"), J(MAN)
    for e in filter(mine, d["entries"]):
        k = {"shot_peak": "shot", "latched": "latched", "dry_fire": "dry"}[e["case_group"]]
        was = e["fe_key"]
        if e["part"] == "Tensioner#1":
            q, v = t[k], t[k]["max_vm_MPa"]
            e.update(fe_key=q["key"], source=f"the arm alone, linear, on his part of 12-30, docs/cad/{TASK}/tensioner_solve.py {k}; one density")
            if k == "dry":
                e["source"] += (f". Rear corner {v['rear corner']:.0f} MPa here, 357 in the contact solve of the whole joint on two meshes, which is the one judged (u 0.78, docs/cad/TENSIONER-EDGE-CAD/fe.json). "
                                f"Low edge {v['low rear edge']:.0f} here, the arm held by its sides and following at once; held on the riser's lip and ringing 445 in nine dry fires of ten (u 0.97; Effort row tensioner_low_edge)")
            e["scaling"]["ref_source"] = f"docs/cad/{TASK}/tensioner_solve.json"
        else:
            c = r["dry_a" if k == "dry" else k]
            q, s = c["loads"], c["spots_MPa"]
            how = f"two densities, {c['change_pct']:+.1f} %" if k != "dry" and c.get("change_pct") is not None else "one density"
            src = f"docs/cad/{TASK}/riser_solve.py {k}: his RiserLeft of 12-30 (window corner R6) alone, linear, pins pressing their holes without friction, the 10 mm pin with 80 % of the push along the limb; "
            if k == "dry":
                a, b = "window corner by the body", "neighbour window's corner"
                src += (f"window corner by the body {s[a][0]:.0f} MPa (finer mesh {r['dry_b']['spots_MPa'][a][0]:.0f}), the neighbour window's corner {s[b][0]:.0f} ({r['dry_d']['spots_MPa'][b][0]:.0f}), u 0.67, about 0.80 if the riser rings with the bow's body held still. "
                        "The 10 mm pin's hole reads high here, the pin being a smooth push: 0.55 in contact on the shape before (docs/handoffs/POST-SWING.md). Left out: the M5's and M4s' own squeeze")
            else:
                src += how + ". Left out: the M5's and M4s' own squeeze"
            head = "one dry fire, the string's pull alone (nine of ten pull less; the post's push comes at another instant)" if k == "dry" else EVENT[k]
            e.update(fe_key=c["key"], source=src, load=f"{head}, per limb: post {q['post']:.0f} N, along the limb {q['limb_end']:.0f} N, rear holder {q['rear']:.0f} N, cushion {q['cushion']:.0f} N; hardest cushion (assumed)")
            e["not_converged"] = [HOLD]
            e["scaling"].update(ref_load_N=2.0 * q["limb_end"], ref_source=f"docs/cad/{TASK}/riser_solve.json")
            if k == "dry":                                                            # the twin's clamp_N is the push at the limb ends; the solve has the push of their root that goes with it, as the Effort row
                R = J(REPO / "docs/dryfire/swing/posts/effort_src.json")["riser"]
                assert abs(R["root_push_N"] - 2.0 * q["limb_end"]) < 1.0
                e["scaling"].update(ref_load_N=R["dry_clamp_N"], ref_source="docs/dryfire/swing/posts/effort_src.json riser.dry_clamp_N",
                                    note="solved at the push of the limbs' root, 4380 N a side, which goes with 4080 N at the limb ends (clamp_N); the pushes don't grow together")
        print(e["part"], e["load_case"], was, "->", e["fe_key"])
    twin_text = MAN.read_text(encoding="utf-8")
    MAN.write_text(json.dumps(d, indent=1, ensure_ascii="\\u" in twin_text or twin_text.isascii()) + "\n", encoding="utf-8", newline="\n")


def shapes():
    note = {"Riser": f"solved on docs/cad/{TASK}/steps/RiserLeft.step, the saved part (right: its mirror image)", "Tensioner": f"solved on docs/cad/{TASK}/steps/Tensioner.step, the saved part"}
    F.write([F.make_row(e, p, mesh_set=SET, note=next(v for k, v in note.items() if p.startswith(k))) for e, p in F.targets() if p in PARTS])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
