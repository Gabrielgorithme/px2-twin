"""What clear_his.py's arm sweep leaves out, merged into clearances.json:
the middle arm, its screws and both pins against the folded handle and the parts fixed to the bow, over the arm's whole way; and the arm angle at which the arm reaches the handle when it is DOWN
(cocking is done with the handle folded). The middle arm is placed from the crank pin and its length (125.4), its front pin at height -5, 5 and 15 (the slots lie between), so the result is a bound."""
from clear import *

P0, L = np.array([-229.8867, 6.0]), 125.4
C0 = np.array([-144.13, -4.55])
MID = re.compile(r"A\. Arm-1/(PlateMidarm|M3x8-|3x27)")
ARM = re.compile(r"A\. Arm-1/(PlateArm|ArmSpacer|M3x25|3x33|3x27)")
parts = {b: PLACE["Preload"][b] for b in PLACE["Preload"] if b.startswith("A. Arm-1/")}
k0 = {b: solid(bow["Preload"]["parts"][b]["mesh"]).transform(T[:3]) for b, T in parts.items()}
v = np.asarray(k0["A. Arm-1/PlateMidarmV2-2"].to_mesh().vert_properties)[:, [0, 2]] - C0
far = v[np.argmax(np.hypot(*v.T))]
A0 = np.arctan2(far[1], far[0])                                    # the way from the crank pin to the front pin, at rest


def turn(t):
    a = -np.radians(t)
    return P0 + np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ (C0 - P0)


def rot(da, c, to):
    R = trimesh.transformations.rotation_matrix(-da, [0, 1, 0], [c[0], 0, c[1]])
    R[0, 3] += to[0] - c[0]
    R[2, 3] += to[1] - c[1]
    return R[:3]


def job(j):
    t, which, pose = j
    fixed = tuple(["HandleCheek", "M6x16", "HandleBowPiece", "HandlePinShort-1", "HandlePinLong-1"])
    hand = [solid(mesh[a]).transform((THandles["Load"] @ M(pose["places"][a]))[:3]) for a in new]
    best = [40.0, None, None, t]
    moves = [(b, rot(-np.radians(t), P0, P0)) for b in parts if ARM.match(b)] if which == "arm" else \
        [(b, rot(np.arcsin(np.clip((z - turn(t)[1]) / L, -1, 1)) - A0, C0, turn(t))) for b in parts if MID.match(b) for z in (-5, 5, 15)]
    for b, T in moves:
        k = k0[b].transform(T)
        for a, h in zip(new, hand):
            if near(k, h, best[0]):
                if near(k, h, 0) and (k ^ h).volume() > .02:
                    return [0.0, a, b, t]
                g = k.min_gap(h, best[0])
                if g < best[0]:
                    best = [round(g, 2), a, b, t]
    return best


if __name__ == "__main__":
    fo, dn = (next(r for r in poses if WAY(r) == w) for w in ("folded", "down"))
    way = [float(t) for t in np.r_[0:132.7:4, 132.7]]
    print("rest angle of the middle arm", np.degrees(A0), "crank pin at the end", turn(132.7))
    with Pool(3) as p:
        mid = min(p.map(job, [(t, "mid", fo) for t in way]), key=lambda r: r[0])
        arm = min(p.map(job, [(t, "arm", fo) for t in way]), key=lambda r: r[0])
        down = p.map(job, [(float(t), "arm", dn) for t in range(0, 133, 3)])
        middown = p.map(job, [(float(t), "mid", dn) for t in range(0, 133, 3)])
    f = Path(__file__).parent / "clearances.json"
    out = json.loads(f.read_text(encoding="utf-8"))
    out["middle_arm_to_folded_handle_or_bow_piece_or_cheeks_mm"] = mid
    out["whole_arm_with_its_pins_to_the_same_mm"] = arm
    out["handle_DOWN_arm_reaches_it"] = {"note": "cocking is done with the handle folded; down, the arm must stay near its rest", "arm_first_touch": next((r for r in down if r[0] == 0), None),
                                         "middle_arm_first_touch": next((r for r in middown if r[0] == 0), None)}
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(mid, arm, out["handle_DOWN_arm_reaches_it"], sep="\n")
    print([r[:1] + r[3:] for r in down][:45])
