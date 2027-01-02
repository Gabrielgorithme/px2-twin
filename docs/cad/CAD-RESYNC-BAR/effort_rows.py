"""CAD-RESYNC-BAR: px2_twin/effort/rows.json and geometry.json on the bar saved 2 January (TENS-BAR-CAD) and the stop block with its lip (STOP-LIP-CAD).

    python docs/cad/CAD-RESYNC-BAR/effort_rows.py source | rows      (source reads the solves -> effort_src.json; rows writes the tables; idempotent, no solve)

Bar, from TENS-TOPO's own solves of the same shape (docs/tens_topo/judge.json), ringing counted in the arm's rows: the knob hole's upper edge in a dry fire (tip, three meshes), corner at the mount (ring, two
meshes), 30 shots (shot). Two things TENS-TOPO did not solve come from this task's contact solves of the saved bar (bar_solve.py contact): the screw's squeeze alone, and the design shot with the squeeze in it.
The screw's rows move too: the new, softer bar bends it more (its worst node at the sharp corner under its head, 539 MPa on the bar before). The knob's stay: 1.5 % on the same mesh. Simulated on assumed inputs."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
TASK, H = "CAD-RESYNC-BAR", "docs/cad/CAD-RESYNC-BAR"
SRC = f"{H}/effort_src.json"
ROWS, GEOM = (REPO / f"px2_twin/effort/{n}.json" for n in ("rows", "geometry"))
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
W = lambda p, d, **k: Path(p).write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")  # noqa: E731
SY, SA, SU, SCREW_SY, SCREW_AMP = 460.0, 338.0, 529.0, 940.0, 256.0
TIP = ("bridge~r6h2.5@bridge:0.3", "bridge~r6h2.5@bridge:0.15:279", "bridge~r6h2.5@bridge:0.075:287")      # the hole's upper edge with the flare the saved part has
SWING = 1.358                                                                                            # the arm's ringing on the cable's swing at the hole, KNOB-B-MESH (docs/dryfire/knob_mesh/judge.json "swing x"); the new bar rings x 1.01 there


def line(name, Ts):
    a, b = J(SRC)["joint"][name]["at_N_MPa"]
    return a[1] + (b[1] - a[1]) * (Ts - a[0]) / (b[0] - a[0])


def goodman():
    """Goodman u at every node of the hole: the squeeze steady, the cable's pull cycling (and that swing times SWING), from the solves' own stresses; CAD-RESYNC-KNOB's fatigue() on this bar."""
    import numpy as np

    from docs.dryfire.knob_b import model as K
    from tools import fe
    from tools.fe import ccx, twin
    F = {n: K.T.sc.increments(fe.load(J(f"{H}/bar_contact_{n}.json")["key"]))[-1][1] for n in ("clamp", "shot", "dry")}
    c, out = F["clamp"], {}
    cb = c["tets"][c["body"] == 0]
    for n in ("shot", "dry"):
        q = F[n]
        i = np.unique(q["tets"][q["body"] == 0])
        i = i[np.linalg.norm(q["nodes"][i, :2] - K.S, axis=1) <= 13]
        a, off = twin.interpolate(c["nodes"], cb, c["stress"].astype(float), q["nodes"][i])
        assert float(np.max(off)) < 0.3, off.max()
        for what, k in (("", 1.0), (", ringing", SWING)):
            e = a + (q["stress"][i] - a) * k
            amp, mean = ccx.von_mises(e - a) / 2, ccx.von_mises((a + e) / 2)
            u = amp / ((SA / 2) / (1 - SA / 2 / SU)) + mean / SU
            j = int(u.argmax())
            out[n + what] = dict(u=round(float(u[j]), 4), half_swing_MPa=round(float(amp[j]), 1), mean_MPa=round(float(mean[j]), 1), at=q["nodes"][i][j].round(2).tolist())
    return out


def screw():
    """The screw of this bar: its worst node (the squeeze, 1520 N, 5050 N; at 5050 N also in the tip's three cut-outs) and the nominal half swing of a shot, read like docs/dryfire/knob_mesh/judge.py screw()."""
    import numpy as np

    from docs.dryfire.knob_b import model as K
    from tools import fe
    T, core = J("docs/tens_topo/judge.json")["tip"], K.M.CORE
    top = lambda q: round(float(q["vm"][np.unique(q["tets"][q["body"] == 2])].max()), 1)  # noqa: E731
    F = {n: K.T.sc.increments(fe.load(J(f"{H}/bar_contact_{n}.json")["key"]))[-1][1] for n in ("clamp", "shot", "dry")}

    def section(q):
        P = q["nodes"][q["tets"][:, :4]]
        c, vol, sig = P.mean(1), np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, q["stress"][q["tets"][:, :4]].mean(1)
        m = (q["body"] == 2) & (c[:, 2] > 14.2) & (c[:, 2] < 14.95)
        w, A = vol[m] / vol[m].sum(), np.pi * core**2
        return np.array([w @ sig[m, 2] * A, *[(w * sig[m, 2]) @ (c[m][:, i] - K.S[i]) * A for i in (0, 1)]])

    def mean_top(q):
        return round(float(q["vm"][q["tets"][q["body"] == 2][:, :4]].mean(1).max()), 1)

    N = {n: section(q) for n, q in F.items()}
    d = N["shot"] - N["clamp"]
    half = (abs(d[0]) / (np.pi * core**2) + np.hypot(d[1], d[2]) / (np.pi * core**3 / 4)) / 2
    dry = {"whole joint": top(F["dry"]), **{t.rsplit("@", 1)[1]: top(fe.load(T[t]["key"]).fields()) for t in TIP}}
    return dict(dry_MPa=dry, clamp_MPa=top(F["clamp"]), shot_1520N_MPa=top(F["shot"]), highest_element_mean_MPa={n: mean_top(q) for n, q in F.items()},
                pull_N_bending_Nmm={n: [round(float(v[0])), round(float(np.hypot(v[1], v[2])))] for n, v in N.items()}, half_swing_1520N_MPa=round(float(half), 1), half_swing_ringing_MPa=round(float(half * SWING), 1))


def source():
    T, c = J("docs/tens_topo/judge.json"), {n: J(f"{H}/bar_contact_{n}.json") for n in ("clamp", "shot", "dry")}
    old = J("docs/cad/CAD-RESYNC-KNOB/effort_src.json")["joint"]
    near = {n: c[n]["places"]["round the knob"][0] for n in c}
    edge = {t.rsplit("@", 1)[1]: T["tip"][t]["whole_mouth"] for t in TIP}
    dry, x = max(q[0] for q in edge.values()), 1520.0 / 5050.0
    start = round(max(near["clamp"][0], *old["hole_edge"]["clamp_coarse_fine_MPa"], (near["shot"][0] - dry * x) / (1 - x)), 1)      # the seat is the one of the bar before: its finer mesh counts too. Never under the shot's own solve
    g = goodman()
    seat = old["hole_edge_fatigue"]["at_N_MPa"]
    fat = [[1520.0, round(max(g["shot, ringing"]["u"] * SA, seat[0][1]), 1)], [5050.0, round(max(g["dry"]["u"] * SA, seat[1][1]), 1)]]
    ring = {p: [max(v[p]["u"] for k, v in T["ring"][m].items() if isinstance(v, dict) and p in v and "x0" not in k and "x1" not in k) for m in ("final", "final_fine")] for p in ("corner, low", "corner, top", "middle")}
    off = {p: [max(v[p]["u"] for k, v in T["ring"][m].items() if isinstance(v, dict) and p in v) for m in ("final", "final_fine")] for p in ring}
    shots = [max(q["u_at_1520_N"] for k, q in T["shot"][m]["the bar"].items() if isinstance(q, dict)) for m in ("final", "final_fine")]
    shots_off = [max(q["u_at_1520_N"] for w, v in T["shot"][m].items() if w.startswith("the bar") for q in v.values() if isinstance(q, dict)) for m in ("final", "final_fine")]
    top = [c["dry"]["places"]["corner, top"][0][0], *(T["contact"][k]["places"]["corner, top"][0][0] for k in ("bridge", "bridge_wall", "bridge_spot"))]
    bar = dict(Ts_N=5050.0, ring_low_u=max(ring["corner, low"]), ring_top_u=max(ring["corner, top"]), ring_u=ring, ring_u_frequencies_3pct_off=off, low_edge_MPa=round(max(ring["corner, low"]) * SY, 1), rear_MPa=round(max(max(ring["corner, top"]) * SY, *top), 1),
               at_once_low_MPa=[T["ring"][m]["2 %, level"]["corner, low"]["at_once"] for m in ("final", "final_fine")], contact_top_MPa=c["dry"]["places"]["corner, top"][0][0], contact_top_all_MPa=top,
               shots=dict(Ts_N=1520.0, u=max(shots), u_two_meshes=shots, u_frequencies_3pct_off=max(shots_off), eq_MPa=round(max(shots) * SA, 1)))
    s = dict(label="simulated on assumed inputs (play 0.02, clamp about 4.2 kN, friction 0.2, 2 % damping); MPa, N per side", step_sha256=c["dry"]["step_sha256"],
             joint=dict(hole_edge=dict(at_N_MPa=[[0.0, start], [5050.0, dry]], dry_MPa_three_meshes=edge, clamp_MPa=near["clamp"], shot_1520N_MPa=near["shot"], dry_whole_solve_MPa=near["dry"]),
                        hole_edge_fatigue=dict(at_N_MPa=fat, nodes=g, note="Goodman u times 338 MPa; at 1520 N with the swing x 1.358 for ringing, never under the bar before (same seat, two meshes and a cut-out)")),
             bar=bar, screw_and_knob={n: dict(knob=c[n]["knob"][0], screw=c[n]["screw_all"][0]) for n in c},
             **{"from": "docs/tens_topo/judge.json tip, ring, shot, contact; " + ", ".join(f"bar_contact_{n}.json" for n in c)})
    w, was = screw(), old["screw_swing"]
    top5 = max(w["dry_MPa"].values())
    s["joint"]["screw"] = dict(at_N_MPa=[[0.0, round(max(w["clamp_MPa"], *old["screw"]["clamp_coarse_fine_MPa"], (w["shot_1520N_MPa"] - top5 * x) / (1 - x)), 1)], [5050.0, top5]], **w)
    s["joint"]["screw_swing"] = dict(Ts_N=1520.0, half_swing_MPa=max(w["half_swing_ringing_MPa"], was["half_swing_MPa"]), this_bar_MPa=w["half_swing_ringing_MPa"], bar_before_MPa=was["half_swing_MPa"], note="nominal stress of the thread's section, swing x 1.358 for ringing; never under the bar before")
    at = lambda q, N: q[0][1] + (q[1][1] - q[0][1]) * (N - q[0][0]) / (q[1][0] - q[0][0])  # noqa: E731
    h = s["joint"]["hole_edge"]["at_N_MPa"]
    s["table"] = {"tensioner": dict(shot=round(max(at(h, 1520) / SY, fat[0][1] / SA, max(shots), bar["rear_MPa"] * x / SA), 3), dry_fire=round(max(dry, bar["rear_MPa"], bar["low_edge_MPa"]) / SY, 3)),
                  "knob_screw": dict(shot=round(max(at(s["joint"]["screw"]["at_N_MPa"], 1520) / SCREW_SY, s["joint"]["screw_swing"]["half_swing_MPa"] / SCREW_AMP), 3), dry_fire=round(top5 / SCREW_SY, 3))}
    W(HERE / "effort_src.json", s)
    print(json.dumps(s, indent=1))


def rows():
    s = J(SRC)
    jt, b, tab = s["joint"], s["bar"], s["table"]["tensioner"]
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in t["rows"]}
    LIMIT = "over the 0.85 target and under yield: accepted by Gabriel on 2 January 2027 for this shape"

    def on(id, name, **k):
        (x0, y0), (x1, y1) = jt[name]["at_N_MPa"]
        g = (y1 - y0) / (x1 - x0)
        by[id].update(k=round(g, 12), offset=round(y0 - g * x0, 4), source_file=SRC, source_key=f"joint.{name}.at_N_MPa", derive=dict(kind="py_line", module=f"docs.cad.{TASK}.effort_rows", fn="line", pre=[name], post=[], at=[x0, x1]), **k)

    def point(id, path, load, **k):
        v, n = b, b
        for q in path:
            v = v[q]
        for q in load:
            n = n[q]
        by[id].update(k=round(v / n, 9), source_file=SRC, source_key=f"bar.{'.'.join(path)} / bar.{'.'.join(load)}", derive=dict(kind="json_point", stress=[SRC, ["bar", *path]], load=[SRC, ["bar", *load]]), **k)

    e, g = jt["hole_edge"], jt["hole_edge_fatigue"]
    three = " / ".join(f"{q[0]:.0f}" for q in e["dry_MPa_three_meshes"].values())
    on("tensioner_hole_edge", "hole_edge",
       tag=f"simulated (the new bar; arm's tip, knob and screw in contact under 5050 N, three meshes: {three} MPa; play 0.02, clamp about 4.2 kN and friction 0.2 assumed; squeeze and shot: whole joint, one density)",
       note=f"{TASK}: u {e['at_N_MPa'][1][1] / SY:.2f} at 5050 N, {LIMIT}; about 0.96 with the cable at its band's top, 5350 N, by scaling, not solved (TENS-TOPO). 0.78 on the bar before. Hidden under the knob. In a shot the worst place of the hole is the screw's seat: {e['shot_1520N_MPa'][0]:.0f} MPa in the solve at 1520 N, u {e['shot_1520N_MPa'][0] / SY:.2f}; the straight line reads higher there")
    on("tensioner_hole_edge_fatigue", "hole_edge_fatigue",
       tag=f"simulated (the new bar, joint in contact, squeeze alone and 1520 N, one density: u {g['nodes']['shot']['u']:.2f}, {g['nodes']['shot, ringing']['u']:.2f} with the swing x {SWING} for ringing; never under the bar before, whose screw seat it has)",
       note=f"{TASK}: u {g['at_N_MPa'][0][1] / SA:.2f} at the design case, {g['at_N_MPa'][1][1] / SA:.2f} if every shot pulled 5050 N (Goodman, shown as u times 338 MPa)")
    two = lambda q: " / ".join(f"{v:.2f}" for v in q)  # noqa: E731
    how = "the new bar with knob glued, 30 natural shapes, 29 dry fires, nine in ten are lower; 2 % damping and cable within 0.5 degree assumed"
    point("tensioner_rear_corner", ["rear_MPa"], ["Ts_N"], check="top edge of the corner at the mount, yield, ringing counted",
          tag=f"simulated ({how}; two meshes, u {two(b['ring_u']['corner, top'])}; pulled at once, joint in contact: {' / '.join(f'{v:.0f}' for v in b['contact_top_all_MPa'])} MPa)",
          note=f"{TASK}: u {b['rear_MPa'] / SY:.2f} at 5050 N; 0.70 on the bar before, ringing not counted there")
    point("tensioner_low_edge", ["low_edge_MPa"], ["Ts_N"], check="lower edge of the corner at the mount, yield, ringing counted",
          tag=f"simulated ({how}; two meshes, u {two(b['ring_u']['corner, low'])}, {two(b['ring_u_frequencies_3pct_off']['corner, low'])} with the arm's frequencies 3 % off)",
          note=f"{TASK}: u {b['low_edge_MPa'] / SY:.2f} at 5050 N, at the 0.85 target, the finer mesh just over; up to {max(b['ring_u_frequencies_3pct_off']['corner, low']):.2f} with the arm's frequencies 3 % off (0.92 and 1.02 on the bar before). Following at once it reads {max(b['at_once_low_MPa']):.0f} MPa, so while the bow is drawn this row reads high")
    point("tensioner_rear_corner_fatigue", ["rear_MPa"], ["Ts_N"], check="top edge of the corner at the mount, fatigue over 25 000 shots", tag=by["tensioner_rear_corner"]["tag"],
          note=f"{TASK}: u {b['rear_MPa'] / 5050 * 1520 / SA:.2f} at 1520 N, the dry fire's row scaled. Every swing of 30 shots counted: the row of the bar's worst place")
    sh = b["shots"]
    point("tensioner_low_edge_fatigue", ["shots", "eq_MPa"], ["shots", "Ts_N"], check="the bar's worst place away from the knob, fatigue over 25 000 shots, every swing counted",
          tag=f"simulated ({how.replace('29 dry fires, nine in ten are lower', '30 shots')}; two meshes, u {two(sh['u_two_meshes'])})",
          note=f"{TASK}: u {sh['u']:.2f} at 1520 N, {sh['u_frequencies_3pct_off']:.2f} with the arm's frequencies 3 % off (0.66 and 0.71 on the bar before); shown as u times 338 MPa")

    w, sw = jt["screw"], jt["screw_swing"]
    u5 = w["at_N_MPa"][1][1] / SCREW_SY
    on("knob_screw_b_core", "screw",
       tag=f"simulated (contact solves of the new bar with knob and screw, play 0.02, clamp about 4.2 kN and friction 0.2 assumed; one screw mesh, its worst node, the sharp corner under the head, four solves: {' / '.join(f'{v:.0f}' for v in w['dry_MPa'].values())} MPa)",
       note=f"{TASK}: u {u5:.2f} at 5050 N, 0.57 on the bar before, which bent the screw less. That node is a sharp corner of the model, its value changes with the mesh; averaged over the worst element {w['highest_element_mean_MPa']['dry']:.0f} MPa, u {w['highest_element_mean_MPa']['dry'] / SCREW_SY:.2f}. In the shot's own solve {w['shot_1520N_MPa']:.0f} MPa, u {w['shot_1520N_MPa'] / SCREW_SY:.2f}, under the line. The model's thread is glued and its hex socket left out (KNOB-B-CHECK)")
    by["knob_screw_b_fatigue"].update(k=round(sw["half_swing_MPa"] / sw["Ts_N"], 9), source_file=SRC, source_key="joint.screw_swing.half_swing_MPa / joint.screw_swing.Ts_N",
        derive=dict(kind="json_point", stress=[SRC, ["joint", "screw_swing", "half_swing_MPa"]], load=[SRC, ["joint", "screw_swing", "Ts_N"]]),
        note=f"{TASK}: half swing of nominal stress at 1520 N, ringing counted: {sw['this_bar_MPa']:.0f} MPa on the new bar (one density), {sw['bar_before_MPa']:.0f} on the bar before; the higher is shown. Nominal, as the limit is meant: the rolled thread's own notch is in it. Loosening over many shots is not solved")

    lip = J("docs/fe/stop_block/lip.json")["table"]
    for load in ("408", "600"):
        r = by[f"sear_stop_block_strain_{load}"]
        q = {m: lip[next(k for k in lip if k.startswith(m))]["dry"][load]["squash"] for m in ("lip_25", "lip_20", "lip_15")}
        add = (f" {TASK}: the block has its lip since 2027-01-02 (STOP-LIP-CAD), on its back; the landing face did not change, so the row stands. Solved with the lip, nominal rubber, friction 0.25 / 0.20 / 0.15: "
               + " / ".join(f"{v:.2f}" for v in q.values()) + ", under the value shown.")
        assert max(q.values()) < max(r["cases"].values()), q
        if TASK not in r["note"]:
            r["note"] += add
    W(ROWS, t, ensure_ascii=False)

    F = J("data/cad_sync/records/2027-01-02_resyncbar.json")["cad_files"]["files"]
    geo = json.loads(GEOM.read_text(encoding="utf-8"))
    part = lambda n: [{"cad": f"Components/{n}.SLDPRT", "sha256": F[f"Components/{n}.SLDPRT"]["sha256"]}]  # noqa: E731
    for k in by:
        if k in geo["rows"] and k.startswith("tensioner_"):
            geo["rows"][k] = {"parts": part("Tensioner"), "basis": f"TENS-TOPO's solves of Tensioner_final.step (ringing, shots) and of the same tip (hole); the saved bar is within 0.021 mm of it, but for the knob holes' hidden floor corner, 0.22 mm, R0.5 where the target is sharp and the solved model has the R0.5 (docs/cad/TENS-BAR-CAD/compare.json); squeeze and shot solved on this save ({H}/steps/Tensioner.step)"}
    for load in ("408", "600"):
        geo["rows"][f"sear_stop_block_strain_{load}"] = {"parts": part("StopBlock98A"), "basis": "landing face 3.35 x 8.1 mm flat plus the rounds, unchanged by the lip STOP-LIP-CAD added on the block's back (sketch Sketch_Block); solved in docs/cad/CAD-RESYNC-TRIM/block_strain.json, checked against docs/fe/stop_block/lip.json"}
    W(GEOM, geo)
    assert {"knob_screw_b_core", "knob_screw_b_fatigue"} <= set(geo["rows"])
    print(json.dumps(tab), {k: (by[k]["k"], by[k].get("offset")) for k in by if k.startswith("tensioner_") and by[k]["active"]})
    print("rows on an older save:", [k for k, v in geo["rows"].items() if any(F.get(p["cad"], {}).get("sha256") != p["sha256"] for p in v["parts"])])


if __name__ == "__main__":
    globals()[sys.argv[1]]()
