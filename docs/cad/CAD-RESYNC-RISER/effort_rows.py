"""CAD-RESYNC-RISER: px2_twin/effort/rows.json and geometry.json on the risers and the Tensioner saved 12-30, each number read from a finished solve of the saved shape (effort_src.json, written here).

    python docs/cad/CAD-RESYNC-RISER/effort_rows.py      (idempotent; no solve; after riser_solve.py)

Rows show the part following its load at once, as every row does; what ringing adds is in the row's note. Simulated on assumed inputs."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TASK, SRC = "CAD-RESYNC-RISER", "docs/cad/CAD-RESYNC-RISER/effort_src.json"
ROWS, GEOM = (REPO / f"px2_twin/effort/{n}.json" for n in ("rows", "geometry"))
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
W = lambda p, d, **k: Path(p).write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")  # noqa: E731
BODY, NEXT = "window corner by the body", "neighbour window's corner"


def source():
    c, post, ring = J("docs/cad/CAD-RESYNC-RISER/riser_solve.json")["cases"], J("docs/dryfire/swing/posts/effort_src.json")["riser"], J("docs/ballistics/shot_ring/effort_src.json")["riser"]
    still, edge = J("docs/ballistics/shot_ring/root.json")["riser"]["190stiff, still"], J("docs/cad/TENSIONER-EDGE-CAD/fe.json")["joint_contact_5050N_new_shape"]["sub"]
    dry = {BODY: [c[f"dry_{m}"]["spots_MPa"][BODY][0] for m in "ab"], NEXT: [c[f"dry_{m}"]["spots_MPa"][NEXT][0] for m in "ad"]}
    shot = {n: [still[f"{n}, R6, mesh {m}"]["peak_MPa"]["p90"] for m in ms] for n, ms in ((BODY, "ab"), (NEXT, "ad"))}
    top = lambda d: max(max(v) for v in d.values())  # noqa: E731
    rear, low = ([v[0] for v in edge[k].values()] for k in ("rear_top", "low_edge"))
    r = dict(label="simulated on assumed inputs; MPa, N per side; two meshes each (coarse, fine)",
             riser=dict(dry_clamp_N=post["dry_clamp_N"], dry_root_push_N=post["root_push_N"], dry_corners=dry, dry_MPa=top(dry), dry_from="riser_solve.json dry_a, dry_b, dry_d (the saved part, the pull alone)",
                        shot_clamp_N=ring["shot_clamp_N"], shot_root_push_N=ring["root_push_N"], shot_corners=shot, shot_MPa=top(shot), shot_from="docs/ballistics/shot_ring/root.json, R6, '190stiff, still' (RISER-CORNER-CAD's unit solves, the same solid)"),
             tensioner=dict(Ts_N=5050.0, rear=rear, rear_MPa=max(rear), low_edge=low, low_edge_MPa=max(low), **{"from": "docs/cad/TENSIONER-EDGE-CAD/fe.json, joint in contact"}))
    r["table"] = dict(riser=dict(shot=round(r["riser"]["shot_MPa"] / ring["shot_clamp_N"] * 1720.0 / 338, 3), dry_fire=round(r["riser"]["dry_MPa"] / 460, 3)), tensioner=dict(dry_fire=round(max(rear) / 460, 3)))
    W(HERE / "effort_src.json", r)
    return r


def point(part, stress, load):
    return dict(kind="json_point", stress=[SRC, [part, stress]], load=[SRC, [part, load]])


def main():
    s = source()
    a, b = s["riser"], s["tensioner"]
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in t["rows"]}
    two = lambda d: "; ".join(f"{k} {v[0]:.0f} / {v[1]:.0f}" for k, v in d.items())  # noqa: E731

    r = by["riser_window_end"]
    r.update(check="window corner by the body and the neighbour window's corner, yield", k=round(a["dry_MPa"] / a["dry_clamp_N"], 9), source_file=SRC, source_key="riser.dry_MPa / riser.dry_clamp_N", derive=point("riser", "dry_MPa", "dry_clamp_N"),
             tag=f"simulated (his RiserLeft of 12-30 alone, linear; two densities, MPa: {two(a['dry_corners'])}; pushes from 30 dry fires on assumed inputs)")
    r["note"] = (f"{TASK}: u {s['table']['riser']['dry_fire']:.2f} at both corners in nine dry fires of ten (0.91 before the corner by the body went from R3 to R6 on 12-30); 0.74 in the highest of 30. The string's pull alone: the post's push comes at another instant (POST-SWING). "
         "The riser taken as following at once. If it rings on its own stiffness with the bow's body held still, 0.80, 0.82 with less damping, about 0.88 at the stiffest assumed (scaled); a bow in the hands is freer, probably lower. "
         "The corner by the body is pressed, its neighbour is in tension. The 10 mm pin's hole reads 0.77 with the pin as a smooth push, which reads high there: 0.55 in contact on the shape before")
    r = by["riser_window_end_fatigue"]
    r.update(check="window corner by the body and the neighbour window's corner, fatigue over 25 000 shots", k=round(a["shot_MPa"] / a["shot_clamp_N"], 9), source_file=SRC, source_key="riser.shot_MPa / riser.shot_clamp_N", derive=point("riser", "shot_MPa", "shot_clamp_N"),
             tag=f"simulated (RISER-CORNER-CAD's four unit solves of the R6 shape in his CAD, two densities, MPa: {two(a['shot_corners'])}; pushes from 30 shots of 190 gr at the stiff cord, assumed inputs)")
    r["note"] = (f"{TASK}: u {s['table']['riser']['shot']:.2f} at the design case (0.48 with the R3 corner), judged at the push of the limbs' root, 1.10 times the limb end's (SHOT-RING). A shot does not make the riser ring up: on its own spring it gets less than held still. "
         "Every swing of a shot counted: 0.42 at the likely 2 % damping, 0.41 at 5 %, 0.49 on a riser that does not give. The front 5 mm pin's hole, pushed by the post at another instant, has no row: 0.52, counted 0.53. Bow's body held still; weight and damping assumed")

    r = by["tensioner_rear_corner"]
    new = dict(k=round(b["rear_MPa"] / b["Ts_N"], 9), source_file=SRC, source_key="tensioner.rear_MPa / tensioner.Ts_N", derive=point("tensioner", "rear_MPa", "Ts_N"), tag=f"simulated (his Tensioner of 12-30, joint in contact, two meshes, {b['rear'][0]:.0f} / {b['rear'][1]:.0f} MPa)")
    r.update(new, note=f"{TASK}: u {s['table']['tensioner']['dry_fire']:.2f} at 5050 N on the shape of 12-30 (359 MPa before). The arm rings at 467 Hz: this spot 0.75 in nine dry fires of ten at 2 % damping, 0.78 with the cable 0.5 degree low (arm glued to its knob). The low edge of the same corner has its own row")
    by["tensioner_rear_corner_fatigue"].update(new, note=f"{TASK}: u 0.32 at 1520 N; the knob hole's edge governs in a shot. Every swing of the ringing arm counted: 0.38 at 2 % damping, 0.34 at 5 % (TENSIONER-EDGE-CAD). The low edge of the same corner has its own row")

    low = dict(k=round(b["low_edge_MPa"] / b["Ts_N"], 9), source_file=SRC, source_key="tensioner.low_edge_MPa / tensioner.Ts_N", derive=point("tensioner", "low_edge_MPa", "Ts_N"),
               tag=f"simulated (his Tensioner of 12-30, joint in contact, two meshes, {b['low_edge'][0]:.0f} / {b['low_edge'][1]:.0f} MPa; ringing: docs/dryfire/ring_parts, docs/ballistics/shot_ring/arm.py, assumed weight and damping)")
    dry = ("Dry fire, the arm ringing at 467 Hz, cable level, 2 % damping: 0.97 in nine of ten, 1.01 in the highest; 2 of 30 dry fires pass yield. With the cable 0.5 degree low, 15 of 30 do (1.09 in nine of ten). "
           "A hidden mark, no bend: known, left as is (coordinator, 12-30). 0.95 at 5 % damping")
    shot = "25 000 shots with every swing counted, at 1520 N: 0.73 at 2 % damping, 0.57 at 5 %, 0.77 with the cable 0.5 degree low"
    a_, u = by["tensioner_rear_corner"], b["low_edge_MPa"] / 460
    rows = [{**a_, **low, "id": "tensioner_low_edge", "check": "low edge of the arm's rear corner, yield", "note": f"{TASK}: u {u:.2f} at 5050 N following at once; ringing makes it the arm's worst spot. {dry}. {shot}. Before 12-30: 1.45 ringing"},
            {**by["tensioner_rear_corner_fatigue"], **low, "id": "tensioner_low_edge_fatigue", "check": "low edge of the arm's rear corner, fatigue over 25 000 shots",
             "note": f"{TASK}: u {b['low_edge_MPa'] / 5050 * 1520 / 338:.2f} at 1520 N following at once; ringing makes it the arm's worst spot. {shot} (1.03 before 12-30)"}]
    for q in rows:
        if q["id"] in by:
            by[q["id"]].clear()
            by[q["id"]].update(q)
        else:
            t["rows"].append(q)

    by["cam_h1_hole_wall_cf"]["note"] = ("CAD-RESYNC-LAST: beside the governing round. u 0.995 at rule 28's 5050 N, 1.02 at the 5162 N of nine dry fires in ten (SHOT-SWING): the small permanent mark Gabriel accepted on the cams; "
                                         "rule 28's cable stays 5050 N (coordinator, 12-30)")
    r = by["cam_post_neck_fatigue"]
    r["note"] = r["note"].split(". Every swing")[0] + (". Every swing of a shot counted: margin 1.35; with ringing 1.18 (2 % damping) to 1.25 (5 %) against Gabriel's 1.3, not settled: the string's short spikes may be the bow model's own (SHOT-RING)")
    W(ROWS, t, ensure_ascii=False)

    F = J("data/cad_sync/records/2026-12-30_resyncriser.json")["cad_files"]["files"]
    g = json.loads(GEOM.read_text(encoding="utf-8"))
    q = g["rows"]
    part = lambda *n: [{"cad": f"Components/{x}.SLDPRT", "sha256": F[f"Components/{x}.SLDPRT"]["sha256"]} for x in n]  # noqa: E731
    for k in ("riser_window_end", "riser_window_end_fatigue"):
        q[k] = {"parts": part("RiserLeft", "RiserRight"), "basis": "solved on this save's shape (docs/cad/CAD-RESYNC-RISER/steps/RiserLeft.step; the shot on RISER-CORNER-CAD's export, the same solid); the right half is its mirror image"}
    for k in ("tensioner_rear_corner", "tensioner_rear_corner_fatigue", "tensioner_low_edge", "tensioner_low_edge_fatigue"):
        q[k] = {"parts": part("Tensioner"), "basis": "solved on this shape (docs/cad/TENSIONER-EDGE-CAD/fe.json, joint in contact)"}
    k = "tensioner_hole_edge_fatigue"
    q[k]["parts"] = part("Tensioner")
    if TASK not in q[k]["basis"]:
        q[k]["basis"] += f". {TASK}: the rib and low edge of 12-30 are 25 mm from the knob hole; the ringing runs read the same round it on the old and the new shape (278 MPa both, docs/cad/TENSIONER-EDGE-CAD/fe.json)"
    g["note"] = g["note"].replace("as read 2026-12-29", "as read 2026-12-30")
    W(GEOM, g)
    print(json.dumps(s["table"]), {k: by[k]["k"] for k in by if k.startswith(("riser_w", "tensioner_rear", "tensioner_low"))})
    off = [k for k, v in q.items() if any(F.get(p["cad"], {}).get("sha256") != p["sha256"] for p in v["parts"])]
    print("rows on an older save:", off)


if __name__ == "__main__":
    main()
