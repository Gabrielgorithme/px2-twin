"""CAD-RESYNC-KNOB: the twin's stress pictures of the bar, the two cable knobs and, new, their two countersunk screws, on the shapes of KNOB-B-CAD.

    python docs/cad/CAD-RESYNC-KNOB/fields.py entries | archive | shapes      (entries, archive, then python -m tools.fe export-all, shapes, python -m tools.fe.mesh_edges)

Bar: bar_solve.py, linear, so its colours follow the cable through the cycle as before. Knob and screw: knob_solve.py, in contact, one solve per event (they were all scaled from the dry fire before)."""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe import twin  # noqa: E402

TASK, SET = "CAD-RESYNC-KNOB", "px2_2027-01-01"
MAN, ARCH = twin.FIELDS / f"manifest.d/{TASK}.json", twin.FIELDS / f"_archive/{TASK}_superseded"
PARTS = ("Tensioner#1", "CableKnob#1", "CableKnob#2")
SCREW = "M6x10 Countersunk"
J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
SY, FAT = (460.0, "7075-T6 Sy 460 MPa (rows.json)"), (338.0, "7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)")
EVENT = {"shot": ("shot_190gr_1520N_flush", "shot_peak", "cable 1520 N, direction [0.753, 0.658], the design shot (190 gr, limb E 37)", FAT),
         "latched": ("latched_580N_flush", "latched", "cable 580 N, direction [0.904, 0.427], bow latched", FAT),
         "dry": ("dry_fire_5050N_flush", "dry_fire", "cable 5050 N, direction [0.753, 0.658], one dry fire (rule 28)", SY)}
WHY = "the cable mount with the shoulder screw, before KNOB-B-CAD (12-31); replaced by the entry of this task (CAD-RESYNC-KNOB)"


def entries():
    bar, joint, src = J(HERE / "bar_solve.json"), J(HERE / "knob_solve.json"), J(HERE / "effort_src.json")
    jt, bb = src["joint"], src["bar"]
    sup = J(MAN)["supersedes"] if MAN.exists() else [{"part": e["part"], "load_case": e["load_case"], "why": WHY} for e, p in F.targets() if p in PARTS]
    judged = (f"the bar alone: the screw's steady squeeze round the hole is not in this solve; judged in contact (docs/cad/{TASK}/effort_src.json: {jt['hole_edge']['at_N_MPa'][1][1]:.0f} MPa, u {jt['hole_edge']['at_N_MPa'][1][1] / 460:.2f} in a dry fire, "
              f"u {jt['hole_edge_fatigue']['at_N_MPa'][0][1] / 338:.2f} over 25 000 shots)")
    skip = [{"where": f"knob joint ({i} of 3), {'+' if s > 0 else '-'}y side", "at_B": [-190.4868, 38.5 if s > 0 else -38.6, z], "radius_mm": 13.0, "note": judged} for i, z in enumerate((9.0, 14.0, 19.0), 1) for s in (1, -1)]
    skip += [{"where": f"edge of the held face, {s}y side", "at_B": [-230.54, y, 22.0], "radius_mm": 2.0, "note": "the model holds the arm's root rigidly at the handle: a mark of the hold, not a stress of the part"} for s, y in (("+", 10.5), ("-", -10.6))]
    out = []
    for n, (lc, group, load, (al, name)) in EVENT.items():
        b, k = bar[n], joint[n]
        text = f"the bar alone, linear, on his part of 12-31, docs/cad/{TASK}/bar_solve.py {n}; one density"
        if n == "dry":
            v = b["max_vm_MPa"]
            text += (f". Rear corner {v['rear corner']:.0f} MPa here, {bb['rear']['smallest, fine']:.0f} in the contact solve of the whole joint (u {bb['rear_MPa'] / 460:.2f}). Low edge {v['low rear edge']:.0f} here, the arm held by its sides and following at once; "
                     "held on the riser's lip and ringing u 0.88 in nine dry fires of ten, 0.83 to 1.02 with the cable's angle and the arm's frequencies (Effort row tensioner_low_edge)")
        out.append({"part": "Tensioner#1", "sym_y": -0.05, "body": 0, "fe_key": b["key"], "load_case": lc, "case_group": group, "allowable_MPa": al, "allowable_name": name, "load": load + "; solved on the bar alone", "source": text,
                    "scaling": {"mode": "linear", "channel": "Ts_N", "ref_load_N": b["Ts_N"], "ref_source": f"docs/cad/{TASK}/bar_solve.json", "ratio_check": None, "valid_u_max": 1.0, "note": "linear elastic, away from the knob joint"},
                    "not_converged": skip, "display_mesh": False, "display_mesh_note": "Half model (cut at y -0.05): the twin-vertex field is drawn on both halves, as for the fields it replaces.", "peak_to_nearest_vertex": "bore_wall"})
        dens = "two densities" if n == "dry" else "one density"
        spot = k["spots_MPa"]
        c = {"fe_key": k["key"], "load_case": lc, "case_group": group, "load": f"{load}; M6 x 10 countersunk screw at about 4.2 kN, friction 0.2, play 0.02 (assumed)",
             "scaling": {"mode": "none", "channel": "Ts_N", "ref_load_N": k["Ts_N"], "ref_source": f"docs/cad/{TASK}/knob_solve.json", "valid_u_max": 1.0, "note": "contact and a tightened screw: solved at this pull only; the screw's squeeze stays when the cable lets go"},
             "display_mesh": False, "display_mesh_note": "twin-vertex field, as before", "peak_to_nearest_vertex": "fe_node"}
        where = f"KNOB-B-CHECK's contact solve of bar, knob and screw (docs/cad/{TASK}/knob_solve.py {n}; {dens})"
        knob = dict(c, body=1, allowable_MPa=SY[0], allowable_name=SY[1], source=f"{where}. Groove floor D16.6, the one in his CAD: {spot['knob'][0][0]:.0f} MPa" + (f"; the largest knob, D19.0, reads {jt['knob']['dry_MPa']['largest, fine']:.0f}, which is the one judged (u {jt['knob']['at_N_MPa'][1][1] / 460:.2f})" if n == "dry" else "")
                    + ". Judged on yield: most of it is the screw's steady squeeze; over 25 000 shots " + f"u {jt['knob_fatigue']['at_N_MPa'][0][1] / 338:.2f} (Effort row cableknob_b_fatigue)")
        screw = dict(c, body=2, allowable_MPa=940.0, allowable_name="10.9 yield 940 MPa (ISO 898-1, assumed)", source=f"{where}: {spot['screw'][0][0]:.0f} MPa. Thread as a D5.06 core glued to the knob, hex socket not in the model")
        for p, q in (("CableKnob", knob), (SCREW, screw)):
            out += [{"part": p + "#1", **q}, {"part": p + "#2", "mirror_y": True, "mirror_y0": -0.05, **q}]
    MAN.write_text(json.dumps({"supersedes": sup, "entries": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(out), "entries,", len(sup), "superseded;", len(twin.manifest_entries()), "in all")


def archive():
    """The nine superseded pictures leave the folders the page reads; nothing is deleted."""
    n = 0
    for q in J(MAN)["supersedes"]:
        src = twin.FIELDS / twin._safe(q["part"])
        for f in sorted(src.glob(q["load_case"] + ".*")):
            to = ARCH / src.name / f.name
            to.parent.mkdir(parents=True, exist_ok=True)
            assert not to.exists(), to
            shutil.move(f, to)
            n += 1
    print(n, "files moved to", ARCH.relative_to(REPO).as_posix())


def shapes():
    note = {"Tensioner": f"solved on docs/cad/{TASK}/steps/Tensioner.step, the saved part", "CableKnob": "solved on KNOB-B-CHECK's knob, groove floor D16.6, the shape the saved part was drawn from (docs/cad/KNOB-B-CAD)",
            SCREW: "solved on KNOB-B-CHECK's screw: ISO 10642 head, D5.06 core for the thread, no hex socket"}
    mine = [(e, p) for e, p in F.targets() if p.split("#")[0] in note]
    F.write([F.make_row(e, p, mesh_set=SET, note=note[p.split("#")[0]]) for e, p in mine])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
