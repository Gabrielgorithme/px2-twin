"""CAD-RESYNC-KNOB: px2_twin/effort/rows.json and geometry.json on the bar, knob and screw of KNOB-B-CAD (saved 2026-12-31), each number read from a finished solve of that shape.

Since KNOB-B-MESH the fatigue of the bar's hole and the screw come from its reading, with the arm's ringing counted (docs/dryfire/knob_mesh/judge.json).

    python docs/cad/CAD-RESYNC-KNOB/effort_rows.py [rows]     (effort_src.json, then the rows; "rows": only the rows; idempotent; no solve; after knob_solve.py and corner_check.py)

Yield rows are a straight line from the screw's squeeze alone to the dry fire at 5050 N, raised where the shot's own solve lies above it. Fatigue rows are Goodman at every node, the squeeze steady and the shot's pull cycling,
from the solves at 1 N and 1520 N (beside it, as a bound, 5050 N every shot). Simulated on assumed inputs."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
TASK = "CAD-RESYNC-KNOB"
SRC = f"docs/cad/{TASK}/effort_src.json"
ROWS, GEOM = (REPO / f"px2_twin/effort/{n}.json" for n in ("rows", "geometry"))
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
W = lambda p, d, **k: Path(p).write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")  # noqa: E731
SA, SU, SCREW_SY, SCREW_AMP = 338.0, 529.0, 940.0, 256.0
NAMES = {"hole_edge": "arm round the knob", "knob": "knob", "screw": "screw"}


def line(name, Ts):
    """The straight line through a spot's two points: the screw's squeeze is a constant, the cable adds to it."""
    a, b = J(SRC)["joint"][name]["at_N_MPa"]
    return a[1] + (b[1] - a[1]) * (Ts - a[0]) / (b[0] - a[0])


def fatigue(S, KB, gap=0.2):
    """Goodman u at every node of the hole's edge and knob, and the screw's half swing, from the solves' own stresses."""
    import numpy as np

    from docs.dryfire.parts import tens as T
    from tools import fe
    from tools.fe import ccx, twin
    f = {k: T.sc.increments(fe.load(S[k]["key"]))[-1][1] for k in ("clamp", "shot", "dry")}
    bodies = {"hole_edge": 0, "knob": 1, "screw": 2}
    c = f["clamp"]

    def pair(n, k):
        """Stress of the squeeze alone and of event k at k's own nodes of a spot: the meshes differ by a few nodes, so the first is interpolated inside its elements."""
        q, b = f[k], bodies[n]
        i = np.unique(q["tets"][q["body"] == b])
        if n == "hole_edge":
            i = i[np.linalg.norm(q["nodes"][i, :2] - KB.S, axis=1) <= 13]
        a, off = twin.interpolate(c["nodes"], c["tets"][c["body"] == b], c["stress"].astype(float), q["nodes"][i])
        assert float(np.max(off)) < gap, (n, k, float(np.max(off)))
        return q["nodes"][i], a, q["stress"][i]

    out = {}
    for n in ("hole_edge", "knob"):
        out[n] = {}
        for k in ("shot", "dry"):
            X, a, e = pair(n, k)
            amp, mean = ccx.von_mises(e - a) / 2, ccx.von_mises((a + e) / 2)
            u = amp / ((SA / 2) / (1 - SA / 2 / SU)) + mean / SU
            j = int(u.argmax())
            out[n][k] = dict(u=round(float(u[j]), 4), half_swing_MPa=round(float(amp[j]), 1), mean_MPa=round(float(mean[j]), 1), at=X[j].round(2).tolist())
    out["screw"] = {k: round(float((ccx.von_mises(np.subtract(*pair("screw", k)[:0:-1])) / 2).max()), 1) for k in ("shot", "dry")}
    return out


def source():
    from docs.dryfire.knob_b import model as KB
    S, R, C = J(f"docs/cad/{TASK}/knob_solve.json"), J("docs/dryfire/knob_b/results.json"), J(f"docs/cad/{TASK}/corner_check.json")
    peak = lambda r, k: r["spots_MPa"][NAMES[k]][0][0]  # noqa: E731
    sizes = {"smallest, coarse": R["P"], "smallest, fine": R["P_fine"], "largest, coarse": R["P_big"], "largest, fine": R["P_big_fine"]}
    dry = {k: {n: peak(r, k) for n, r in sizes.items()} for k in NAMES}
    clamp = {k: [peak(R["P_clamp"], k), peak(S["clamp"], k)] for k in NAMES}
    shot = {k: max(peak(S["shot"], k), peak(S["shot_coarse"], k)) for k in NAMES}
    fine = fatigue(S, KB)
    coarse = fatigue({"clamp": S["clamp_coarse"], "shot": S["shot_coarse"], "dry": R["P"]}, KB, 0.3)
    fat = {n: {k: max(fine[n][k], coarse[n][k], key=lambda q: q["u"]) for k in ("shot", "dry")} for n in ("hole_edge", "knob")}        # the worse of the two meshes
    fat["screw"] = {k: max(fine["screw"][k], coarse["screw"][k]) for k in ("shot", "dry")}
    both = lambda n: dict(coarse=coarse[n], fine=fine[n])  # noqa: E731
    grow = max(1.0, max(dry["knob"].values()) / dry["knob"]["smallest, fine"])                 # the largest knob was solved in the dry fire only
    x = 1520.0 / 5050.0

    def start(k):
        """The line's value at no cable: the squeeze alone, or higher where the shot's own solve lies above the straight line (the knob's first thread), so the line never reads under a solve."""
        return round(max(*clamp[k], (shot[k] - max(dry[k].values()) * x) / (1 - x)), 1)

    joint = {k: dict(at_N_MPa=[[0.0, start(k)], [5050.0, max(dry[k].values())]], clamp_coarse_fine_MPa=clamp[k], dry_MPa=dry[k], shot_1520N_MPa=shot[k]) for k in NAMES}
    joint["hole_edge_fatigue"] = dict(at_N_MPa=[[1520.0, round(fat["hole_edge"]["shot"]["u"] * SA, 1)], [5050.0, round(fat["hole_edge"]["dry"]["u"] * SA, 1)]], nodes=both("hole_edge"), note="Goodman u times 338 MPa")
    joint["knob_fatigue"] = dict(at_N_MPa=[[1520.0, round(fat["knob"]["shot"]["u"] * grow * SA, 1)], [5050.0, round(fat["knob"]["dry"]["u"] * grow * SA, 1)]], nodes=both("knob"), largest_knob_factor=round(grow, 3), note="Goodman u times 338 MPa, raised by the largest knob's dry fire over the smallest's")
    joint["screw_swing"] = dict(Ts_N=5050.0, half_swing_MPa=round(max(fat["screw"]["dry"], fat["screw"]["shot"] / x), 1), half_swing_1520N_MPa=fat["screw"]["shot"], meshes=both("screw"), note="largest half difference to the squeeze alone (the higher per newton of the two events), screw's core with its thread glued to the knob")
    V = J("docs/dryfire/knob_mesh/judge.json")["verdict"]                                       # KNOB-B-MESH: finer meshes, ringing counted; `nodes` and `meshes` above stay as the whole solves read
    hole, sw = V["bar's hole, shots with ringing"], V["screw, shots with ringing"]
    joint["hole_edge_fatigue"] |= dict(at_N_MPa=[[1520.0, round(max(hole[m]["u"] for m in ("coarse", "fine")) * SA, 1)], joint["hole_edge_fatigue"]["at_N_MPa"][1]], note="Goodman u times 338 MPa; at 1520 N with ringing counted (docs/dryfire/knob_mesh/judge.json); worst node at the screw's seat")
    joint["screw_swing"] |= dict(Ts_N=sw["Ts_N"], half_swing_MPa=sw["half_swing_MPa"], note="nominal stress of the thread's stress area, as its limit is meant, ringing counted (docs/dryfire/knob_mesh/judge.json); before, the highest node of the glued core: 310.3 MPa per 5050 N")
    joint["screw_swing"].pop("half_swing_1520N_MPa")
    rear = {**{n: r["spots_MPa"]["rear corner, top"][0] for n, r in sizes.items()}, "cut-out 0.25 mm": C["P_fine"]["rear_top"][0]}
    low = {**{n: r["spots_MPa"]["low rear edge"][0] for n, r in sizes.items()}, "cut-out 0.25 mm": C["P_fine"]["low_edge"][0]}
    bar = dict(Ts_N=5050.0, rear=rear, rear_MPa=max(rear.values()), low_edge=low, low_edge_MPa=max(low.values()), before_MPa=dict(rear=357.1, low_edge=260.5))
    s = dict(label="simulated on assumed inputs (play 0.02, clamp about 4.2 kN, friction 0.2); MPa, N per side", joint=joint, bar=bar, **{"from": "docs/dryfire/knob_b/results.json P, P_fine, P_big, P_big_fine, P_clamp; knob_solve.json; corner_check.json; docs/dryfire/knob_mesh/judge.json"})
    at = lambda k, N: joint[k]["at_N_MPa"][0][1] + (joint[k]["at_N_MPa"][1][1] - joint[k]["at_N_MPa"][0][1]) * (N - joint[k]["at_N_MPa"][0][0]) / (joint[k]["at_N_MPa"][1][0] - joint[k]["at_N_MPa"][0][0])  # noqa: E731
    swing = joint["screw_swing"]["half_swing_MPa"] / joint["screw_swing"]["Ts_N"]
    s["table"] = {"tensioner": dict(shot=round(max(at("hole_edge_fatigue", 1520) / SA, at("hole_edge", 1520) / 460, bar["rear_MPa"] * 1520 / 5050 / SA), 3), dry_fire=round(max(at("hole_edge", 5050), bar["rear_MPa"]) / 460, 3)),
                  "cable_anchor": dict(shot=round(max(at("knob_fatigue", 1520) / SA, at("knob", 1520) / 460), 3), dry_fire=round(at("knob", 5050) / 460, 3)),
                  "knob_screw": dict(shot=round(max(at("screw", 1520) / SCREW_SY, swing * 1520 / SCREW_AMP), 3), dry_fire=round(at("screw", 5050) / SCREW_SY, 3))}
    W(HERE / "effort_src.json", s)
    print(json.dumps(s, indent=1))


def rows():
    s = J(SRC)
    jt, bar, tab = s["joint"], s["bar"], s["table"]
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in t["rows"]}
    YIELD, FAT = by["tensioner_rear_corner"]["allowable_basis"], by["tensioner_rear_corner_fatigue"]["allowable_basis"]
    BOTH, SHOTS = "shots 154 / 250 / 400 gr and dry fire", "bolt shots, 25 000 cycles"
    Vb = J("docs/dryfire/knob_mesh/judge.json")["verdict, screw's end bevelled"]
    how = "contact solves of bar, knob and screw on this shape, play 0.02, clamp about 4.2 kN and friction 0.2 assumed"

    def on_line(id, part, product, check, name, allowable, basis, material, tag, note, fatigue=False):
        (x0, y0), (x1, y1) = jt[name]["at_N_MPa"]
        k = (y1 - y0) / (x1 - x0)
        r = dict(id=id, part=part, contract_parts=[], cad_products=[product], check=check, load="Ts_N", mode="scaled", k=round(k, 12), offset=round(y0 - k * x0, 4), n=1.0, stress_unit="MPa", allowable=allowable, allowable_basis=basis,
                 material=material, source_file=SRC, source_key=f"joint.{name}.at_N_MPa", tag=tag, valid_for=(SHOTS + ": line through 1520 N and 5050 N per shot") if fatigue else BOTH + ": straight line from the screw's squeeze (raised where the solve at 1520 N lies above the line) to the solve at 5050 N of cable", active=True)
        if fatigue:
            r["bolt_only"] = True
        return {**r, "note": note, "derive": dict(kind="py_line", module=f"docs.cad.{TASK}.effort_rows", fn="line", pre=[name], post=[], at=[x0, x1])}

    d, h, kf = jt["knob"]["dry_MPa"], jt["hole_edge"]["dry_MPa"], jt["knob_fatigue"]["nodes"]["fine"]["shot"]
    two = lambda q, a: f"{q[a + ', coarse']:.0f} / {q[a + ', fine']:.0f}"  # noqa: E731
    swing = jt["screw_swing"]
    um = lambda q: " / ".join(f"{jt[q]['nodes'][m]['shot']['u']:.2f}" for m in ("coarse", "fine"))  # noqa: E731
    new = [
        on_line("cableknob_b", "cable_anchor", "^CableKnob$", "the flush-screw knob at its first and last thread, screw clamped, yield", "knob", 460.0, YIELD, "7075-T6",
                f"simulated ({how}; two densities, MPa: smallest knob {two(d, 'smallest')}, largest {two(d, 'largest')})",
                f"{TASK}: u {tab['cable_anchor']['dry_fire']:.2f} at 5050 N, the largest knob's (smallest 0.77), one node of a place that never settles; read by KNOB-B-MESH's method {max(q['u'] for q in Vb['dry fire'].values()):.2f}, so the row stays on the safe side. The rope groove itself reads 179 MPa. The fit decides: at 0.03 play the largest knob reads 0.91, at 0.06 it yields; fit it to 0.01 to 0.02 and tighten to 4 N.m (KNOB-B-CHECK)"),
        on_line("cableknob_b_fatigue", "cable_anchor", "^CableKnob$", "the flush-screw knob at its threads, the screw's steady squeeze and the cable's swing, fatigue over 25 000 shots", "knob_fatigue", 338.0, FAT, "7075-T6",
                f"simulated ({how}; thread cut out on three meshes and a real M6 profile beside the glued one, docs/dryfire/knob_mesh)",
                f"u {jt['knob_fatigue']['at_N_MPa'][0][1] / SA:.2f} at the design case, mostly the screw's steady squeeze. KNOB-B-MESH: {max(q['u_largest'] for q in Vb['shots with ringing'].values()):.2f} with the arm's ringing counted, so the row stands. The thread's sharp edge never settles in the model: that figure is read 0.13 mm into the metal (theory of critical distances, length assumed)", True),
        on_line("knob_screw_b_core", "knob_screw", "^M6x10 Countersunk$", "countersunk screw M6 x 10, class 10.9: core, clamp and bending", "screw", SCREW_SY, "10.9 yield 940 MPa (ISO 898-1; docs/dryfire/knob_b, assumed)", "10.9 steel",
                f"simulated ({how}; two densities, MPa: {two(jt['screw']['dry_MPa'], 'smallest')}, largest knob {two(jt['screw']['dry_MPa'], 'largest')})",
                f"{TASK}: u {tab['knob_screw']['dry_fire']:.2f} at 5050 N, mostly its own tightening. The model's thread is glued and its hex socket left out (KNOB-B-CHECK)"),
        {**{k: v for k, v in on_line("knob_screw_b_fatigue", "knob_screw", "^M6x10 Countersunk$", "countersunk screw M6 10.9: core, half its swing from 0 to full, fatigue over 25 000 shots", "screw", SCREW_AMP,
                                     "rolled thread, +-256 MPa at 25 000 cycles, the same for 10.9 and 12.9 (docs/ballistics/free_tip/parts.py FAT_THREAD, VDI 2230; assumed)", "10.9 steel",
                                     f"simulated ({how}; half difference to the squeeze alone, nominal stress of the thread's section, arm's ringing counted: docs/dryfire/knob_mesh)",
                                     f"KNOB-B-MESH: half swing {swing['half_swing_MPa']:.0f} MPa of nominal stress at 1520 N, as the limit is meant: the rolled thread's own notch is in it. Before, u 0.36 from the glued model's highest node, 93 MPa. Loosening over many shots is not solved", True).items() if k != "offset"},
         "k": round(swing["half_swing_MPa"] / swing["Ts_N"], 9), "source_key": "joint.screw_swing.half_swing_MPa / joint.screw_swing.Ts_N", "valid_for": SHOTS + ": linear in the cable load",
         "derive": dict(kind="json_point", stress=[SRC, ["joint", "screw_swing", "half_swing_MPa"]], load=[SRC, ["joint", "screw_swing", "Ts_N"]])},
        on_line("tensioner_hole_edge", "tensioner", "^Tensioner$", "upper edge of the knob's hole, screw clamped, yield", "hole_edge", 460.0, YIELD, "7075-T6",
                f"simulated ({how}; two densities, MPa: smallest knob {two(h, 'smallest')}, largest {two(h, 'largest')})",
                f"{TASK}: u {jt['hole_edge']['at_N_MPa'][1][1] / 460:.2f} at 5050 N at one node of the whole model. Cut out and meshed finer the edge settles at 263 MPa, u 0.57 (KNOB-B-MESH): the row stays on the safe side. In a shot the worst place of the hole is the screw's seat"),
        on_line("tensioner_hole_edge_fatigue", "tensioner", "^Tensioner$", "edge of the knob's hole, the screw's steady squeeze and the cable's swing, fatigue over 25 000 shots", "hole_edge_fatigue", 338.0, FAT, "7075-T6",
                f"simulated ({how}; squeeze alone and 1520 N; two densities, without ringing u {um('hole_edge_fatigue')}; ringing docs/dryfire/knob_mesh)",
                f"{TASK}: u {jt['hole_edge_fatigue']['at_N_MPa'][0][1] / SA:.2f} at the design case, {jt['hole_edge_fatigue']['at_N_MPa'][1][1] / SA:.2f} if every shot pulled 5050 N (Goodman, shown as u times 338 MPa); 0.44 on the old mount. At the screw's seat, ringing counted (KNOB-B-MESH); 0.52 without", True)]

    def point(key):
        return dict(k=round(bar[key + "_MPa"] / bar["Ts_N"], 9), source_file=SRC, source_key=f"bar.{key}_MPa / bar.Ts_N", derive=dict(kind="json_point", stress=[SRC, ["bar", key + "_MPa"]], load=[SRC, ["bar", "Ts_N"]]))

    rear, low = bar["rear_MPa"], bar["low_edge_MPa"]
    v = f"simulated (the bar with the flush-screw knob, joint in contact, MPa: %s / %s on two meshes, largest knob %s / %s, cut-out at 0.25 mm %s%s)"  # noqa: F541
    nums = lambda q: tuple(f"{x:.0f}" for x in q.values())  # noqa: E731
    shot = "25 000 shots with every swing counted, at 1520 N: 0.59 at 2 % damping, 0.42 at 5 %, 0.67 with the cable 0.5 degree low, up to 0.72 with the arm's frequencies 3 % higher as well"
    why = "357 MPa with the knob before, whose model also pulled about 30 N down at the arm's end; the same cut-out on this knob's solve reads 321, the arm alone under a level cable 320 and 337 with the 30 N (corner_check.json, docs/dryfire/parts/chamfer.json)"
    by["tensioner_rear_corner"].update(point("rear"), tag=v % (*nums(bar["rear"]), ""), note=f"{TASK}: u {rear / 460:.2f} at 5050 N ({why}). With ringing 0.75 or less everywhere on the bar but the low edge (KNOB-B-CHECK)")
    by["tensioner_rear_corner_fatigue"].update(point("rear"), tag=v % (*nums(bar["rear"]), ""), note=f"{TASK}: u {rear / 5050 * 1520 / SA:.2f} at 1520 N; the knob hole's edge governs in a shot. Ringing counted on the knob before: 0.38 at 2 % damping, 0.34 at 5 % (TENSIONER-EDGE-CAD). The low edge has its own row")
    ring = "; ringing: docs/dryfire/knob_b/ring.json and shot.json, assumed weight and damping"
    by["tensioner_low_edge"].update(point("low_edge"), tag=v % (*nums(bar["low_edge"]), ring),
                                    note=f"{TASK}: u {low / 460:.2f} at 5050 N following at once; ringing makes it the arm's worst spot. Nine dry fires of ten, arm ringing, two meshes: 0.87 / 0.88 at 2 % damping (1.00 in the same runs with the knob before), 0.87 at 5 %, 0.84 with the cable 0.5 degree low; "
                                         f"with the arm's frequencies up to 3 % off, 0.83 to 1.02: just over yield at the worst. A hidden mark, no bend: known, left as is (coordinator, 12-30); a bar 0.5 mm thicker would read 0.75 to 0.80. {shot}")
    by["tensioner_low_edge_fatigue"].update(point("low_edge"), tag=v % (*nums(bar["low_edge"]), ring), note=f"{TASK}: u {low / 5050 * 1520 / SA:.2f} at 1520 N following at once; ringing makes it the arm's worst spot. {shot} (0.75 in the same runs with the knob before)")

    t["rows"] = [r for r in t["rows"] if not r["id"].startswith("knob_screw_m8_")]              # the shoulder screw has left the bow
    for k in ("cableknob_m8", "cableknob_m8_fatigue"):
        r = by[k]
        r["active"] = False
        if "Reference only" not in r["note"]:
            r["note"] = f"Reference only since {TASK}: the D18 knob on the shoulder screw, before 12-31; replaced by {k.replace('m8', 'b')}. " + r["note"]
    have = {r["id"]: r for r in t["rows"]}
    for r in new:
        if r["id"] in have:
            have[r["id"]].clear()
            have[r["id"]].update(r)
        else:
            t["rows"].append(r)
    W(ROWS, t, ensure_ascii=False)

    F = J("data/cad_sync/records/2027-01-01_resyncknob.json")["cad_files"]["files"]
    g = json.loads(GEOM.read_text(encoding="utf-8"))
    q = g["rows"]
    screw = next(k for k in F if k.endswith("M6x10 Countersunk.SLDPRT"))
    part = lambda f: [{"cad": f, "sha256": F[f]["sha256"]}]  # noqa: E731
    for k in ("knob_screw_m8_core", "knob_screw_m8_fatigue", "cableknob_m8", "cableknob_m8_fatigue"):
        q.pop(k, None)
    for k in ("cableknob_b", "cableknob_b_fatigue"):
        q[k] = {"parts": part("Components/CableKnob.SLDPRT"), "basis": "solved on this shape, KNOB-B-CHECK's model the CAD was drawn from (groove floors D16.6, the saved one, and D19.0); volumes and sections compared in docs/cad/KNOB-B-CAD"}
    for k in ("knob_screw_b_core", "knob_screw_b_fatigue"):
        q[k] = {"parts": part(screw), "basis": "ISO 10642 M6 x 10 as KNOB-B-CHECK solved it: D5.06 core, hex socket not in the model"}
    for k in ("tensioner_hole_edge", "tensioner_hole_edge_fatigue", "tensioner_rear_corner", "tensioner_rear_corner_fatigue", "tensioner_low_edge", "tensioner_low_edge_fatigue"):
        q[k] = {"parts": part("Components/Tensioner.SLDPRT"), "basis": "solved on the bar of 12-30 with KNOB-B-CHECK's hole, seat and spigot bore cut in it, the shape this save has (docs/dryfire/knob_b/model.py; docs/cad/KNOB-B-CAD)"}
    g["note"] = g["note"].replace("as read 2026-12-30", "as read 2027-01-01")
    W(GEOM, g)
    print("rows on an older save:", [k for k, x in q.items() if any(F.get(p["cad"], {}).get("sha256") != p["sha256"] for p in x["parts"])])


if __name__ == "__main__":
    if sys.argv[1:] != ["rows"]:
        source()
    rows()
