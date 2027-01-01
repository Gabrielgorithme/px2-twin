"""CAD-RESYNC-REAR: px2_twin/effort/rows.json and geometry.json on the parts saved 1 January: riser halves, rear limb holders, outer body plates; the handle's entry. Numbers read from finished solves of the saved
shapes (effort_src.json, written here).

    python docs/cad/CAD-RESYNC-REAR/effort_rows.py      (idempotent; no solve; after riser_solve.py, holder_import.py, handle_solve.py)

Simulated on assumed inputs."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TASK, H = "CAD-RESYNC-REAR", "docs/cad/CAD-RESYNC-REAR"
SRC = f"{H}/effort_src.json"
ROWS, GEOM = (REPO / f"px2_twin/effort/{n}.json" for n in ("rows", "geometry"))
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
W = lambda p, d, **k: Path(p).write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")  # noqa: E731
BODY, NEXT = "window corner by the body", "neighbour window's corner"


def source():
    c, old = J(f"{H}/riser_solve.json")["cases"], J("docs/cad/CAD-RESYNC-RISER/riser_solve.json")["cases"]
    post = J("docs/dryfire/swing/posts/effort_src.json")
    was = J("docs/cad/CAD-RESYNC-RISER/effort_src.json")["riser"]
    spot = lambda q, n, s: q[n]["spots_MPa"][s][0]  # noqa: E731
    corners = {BODY: [spot(c, f"dry_{m}", BODY) for m in "ab"], NEXT: [spot(c, f"dry_{m}", NEXT) for m in "ad"]}
    change = {f"{n}, {s}": [spot(old, n, s), spot(c, n, s)] for n in ("latched", "shot", "dry_a") for s in (BODY, NEXT)}
    assert max(abs(b - a) for a, b in change.values()) <= 1.05, change             # MPa. The shot row's unit solves (the shape before) are kept only while the corners read the same: 1.0 of 32.9 at the body's corner, 0.2 at the neighbour's, which governs; with all 3 % the row would read 0.39 for 0.38
    i, rf = J(f"{H}/holder_import.json")["states"], J("docs/screws/rear_flush.json")
    shots = max(rf[f"shotnow:2600:{m}:low1"]["shots_25000"]["u"] for m in ("60LR20", "100LR30"))
    push = next(c["axial_N"] for c in J(f"{H}/holder_solve.json")["cases"].values())
    r = dict(label="simulated on assumed inputs; MPa, N per side",
             riser=dict(dry_clamp_N=post["riser"]["dry_clamp_N"], dry_root_push_N=post["riser"]["root_push_N"], dry_corners=corners, dry_MPa=max(max(v) for v in corners.values()), dry_from="riser_solve.json dry_a, dry_b, dry_d (the saved part, the pull alone)",
                        shot_clamp_N=was["shot_clamp_N"], shot_root_push_N=was["shot_root_push_N"], shot_corners=was["shot_corners"], shot_MPa=was["shot_MPa"],
                        shot_from="docs/cad/CAD-RESYNC-RISER/effort_src.json: unit solves of the riser before its front holes went from 3.3 to 2.5; the corners read within 1.0 MPa on both, the governing one within 0.2 in the shot (corners_before_after_MPa)", corners_before_after_MPa=change),
             holder=dict(dry_clamp_N=post["holder"]["dry_clamp_N"], dry_root_push_N=2 * push, dry_MPa=i["dry"]["peak_MPa"], dry_from=f"holder_solve.json {i['dry']['case']}",
                         shot_clamp_N=1720.0, shot_root_push_N=round(2 * J("docs/ballistics/shot_ring/loads.json")["hole_cases"]["shot_design"][0], 1), shot_fatigue_u=shots, shot_fatigue_eq_MPa=round(shots * 338, 1), shot_from="docs/screws/rear_flush.json shotnow, Goodman, the higher of two meshes, given as u times 338 MPa; loads: docs/ballistics/shot_ring/loads.json shot_design"))
    r["table"] = dict(riser=dict(shot=round(r["riser"]["shot_MPa"] / r["riser"]["shot_clamp_N"] * 1720.0 / 338, 3), dry_fire=round(r["riser"]["dry_MPa"] / 460, 3)),
                      rear_holder=dict(shot=shots, dry_fire=round(i["dry"]["peak_MPa"] / 460, 3)))
    W(HERE / "effort_src.json", r)
    return r


def point(part, stress):
    return dict(kind="json_point", stress=[SRC, [part, stress]], load=[SRC, [part, "dry_clamp_N" if stress == "dry_MPa" else "shot_clamp_N"]])


def main():
    s = source()
    a, h = s["riser"], s["holder"]
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in t["rows"]}
    two = lambda d: "; ".join(f"{k} {v[0]:.0f} / {v[1]:.0f}" for k, v in d.items())  # noqa: E731
    swap = lambda x: x.replace("CAD-RESYNC-RISER: ", f"{TASK}: his riser of 2027-01-01, front holes 2.5 for M3; the corners read within 1 MPa of before. ", 1) if not x.startswith(TASK) else x  # noqa: E731
    r = by["riser_window_end"]
    r.update(k=round(a["dry_MPa"] / a["dry_clamp_N"], 9), source_file=SRC, source_key="riser.dry_MPa / riser.dry_clamp_N", derive=point("riser", "dry_MPa"), note=swap(r["note"]),
             tag=f"simulated (his RiserLeft of 2027-01-01 alone, linear; two densities, MPa: {two(a['dry_corners'])}; pushes from 30 dry fires on assumed inputs)")
    r = by["riser_window_end_fatigue"]
    r.update(k=round(a["shot_MPa"] / a["shot_clamp_N"], 9), source_file=SRC, source_key="riser.shot_MPa / riser.shot_clamp_N", derive=point("riser", "shot_MPa"), note=swap(r["note"]))

    r = by["rear_holder_dry"]
    r.update(k=round(h["dry_MPa"] / h["dry_clamp_N"], 9), source_file=SRC, source_key="holder.dry_MPa / holder.dry_clamp_N", derive=point("holder", "dry_MPa"),
             tag=f"simulated (his holder of 2027-01-01, joint that can slip, solved at this push, {h['dry_MPa']:.0f} MPa on one density; two densities 1.4 % apart in the ringing dry fire; friction and screw pull assumed)",
             note=f"{TASK}: u {s['table']['rear_holder']['dry_fire']:.2f} in nine dry fires of ten on the holder with sunk low heads, face 1.0 further out (0.66 before, carried on from a smaller push; here solved at it). If the riser rings: 0.72, solved at 5378 N on two densities (332 / 327 MPa, SCREW-HEADS), 0.76 before")
    r = by["rear_holder_fatigue"]
    r.update(k=round(h["shot_fatigue_eq_MPa"] / h["shot_clamp_N"], 9), source_file=SRC, source_key="holder.shot_fatigue_eq_MPa / holder.shot_clamp_N", derive=point("holder", "shot_fatigue_eq_MPa"),
             tag="simulated (his holder of 2027-01-01, joint that can slip, two densities 0.2 % apart; friction and screw pull assumed; solved at the design shot's own push, 1898 N along the limbs' root)",
             valid_for="bolt shots, 25 000 cycles, at or above the design case's 1720 N of limb end, where the root pushes with the solved 1898 N; below, the screws' steady part makes it read low",
             note=f"{TASK}: u {h['shot_fatigue_u']:.2f} at the design case on the holder with sunk low heads (0.73 before, carried on from a smaller push), Goodman, shown as u times 338 MPa; judged at the push of the limbs' root, 1.10 times the limb end's. A shot does not make it ring up. "
                  "Every swing counted, on the holder before: 2 % more at the likely damping, 18 % more on a riser that does not give (SHOT-RING); not solved again on this one")

    bow, half = J(f"{H}/handle_bow.json"), J(f"{H}/handle_halves.json")
    top = max(v["MPa_all"] for k, v in bow.items() if isinstance(v, dict)) / 460
    U = {}
    for k, v in half.items():
        if isinstance(v, dict) and v.get("not_used"):
            continue
        for p, q in (v.get("parts") or {}).items() if isinstance(v, dict) else ():
            U[p] = max(U.get(p, 0), q["u_knock"])
    g = next(g for g in t["no_model"] if g["part"].startswith("Folding handle"))
    g["cad_products"][0] = "^Handle(Bone(Left|Right)|Wood(Left|Middle|Right)|Cheek(Left|Right)|BowPiece|Key|LinkLong|LinkShort|Lever|PinLong|PinShort|Spacer|Spring|Seal)$"
    g["part"] = "Folding handle (grip halves, wood, hinge links, pins, key, lever, cheeks, soft strip)"
    g["reason"] = (f"loaded by the hand, not by the shot, so the shot's loads cannot scale it. Solved on the parts saved 2027-01-01, an assumed 400 N knock at the toe (simulated): bow piece u {top:.2f}, "
                   f"left half {U['left half']:.2f}, right half {U['right half']:.2f}, key {U['key']:.2f} ({H}/handle_bow.json, handle_halves.json); the rest in docs/handoffs/HANDLE-EASY-CAD.md. The printed strip carries nothing")
    W(ROWS, t, ensure_ascii=False)

    F = J("data/cad_sync/records/2027-01-01_wholebow_rear.json")["cad_files"]["files"]
    geo = json.loads(GEOM.read_text(encoding="utf-8"))
    q = geo["rows"]
    part = lambda *n: [{"cad": f"Components/{x}.SLDPRT", "sha256": F[f"Components/{x}.SLDPRT"]["sha256"]} for x in n]  # noqa: E731
    q["riser_window_end"] = {"parts": part("RiserLeft", "RiserRight"), "basis": f"solved on this save's shape ({H}/steps/RiserLeft.step); the right half is its mirror image"}
    q["riser_window_end_fatigue"] = {"parts": part("RiserLeft", "RiserRight"), "basis": f"unit solves of the riser before its four front holes went from 3.3 to 2.5 (2027-01-01); the two corners read within 1.0 MPa on this save, the governing one within 0.2 in the shot ({SRC} riser.corners_before_after_MPa)"}
    for k in ("rear_holder_dry", "rear_holder_fatigue"):
        q[k] = {"parts": part("RearLimbHolder"), "basis": f"SCREW-HEADS' solved shape against this save: {H}/holder_shape.json, 99.6 % of its skin within 0.05 mm, one recess edge 0.41 off that carries 35 MPa"}
    for k in ("body_plate_pivot_bore_bearing", "slot_flank_front", "slot_flank_rear"):
        for p in q[k]["parts"]:
            if "OutPlateV2" in p["cad"]:
                p["sha256"] = F[p["cad"]]["sha256"]
        if TASK not in q[k]["basis"]:
            q[k]["basis"] += f". {TASK}: the save of 2027-01-01 only changes the front screw's hole (countersink left, 2.5 thread right), which this row does not read"
    W(GEOM, geo)
    print(json.dumps(s["table"]), {k: by[k]["k"] for k in by if k.startswith(("riser_w", "rear_holder"))}, "\n", g["reason"])
    print("rows on an older save:", [k for k, v in q.items() if any(F.get(p["cad"], {}).get("sha256") != p["sha256"] for p in v["parts"])])


if __name__ == "__main__":
    main()
