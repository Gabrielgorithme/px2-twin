"""DRAFT, NEVER RUN. Cocking arms: BODY-PINS' pivot_arms_edit.py (closed hinge hole, hub R5.0 -> R5.7, 0.3 mouth), then R2.0 in every sharp inside corner the bigger hub leaves, in one run,
so the arm is never saved with one. Run THIS file instead of pivot_arms_edit.py, after pivot_pin_edit.py and before pivot_asm_edit.py.
Afterwards, not here: docs/cad/BODY-PINS/stop_cover.py on the edited arms (0.85 over the stop bolt is a sum), a full lever swing, one cocking solve of the arm as drawn."""
exec(compile(open(REPO + "docs/cad/BODY-PINS/pivot_arms_edit.py", encoding="utf-8").read(), "pivot_arms_edit.py", "exec"), globals())
_hub_edit = edit
CORNER = 2.0


def sharp(d):
    """Upright edges where the hub's round meets another wall in an inside corner: [(point mm, angle between the walls' normals)]"""
    got = []
    for e, _ in find_edges(d, kind="line", along="z"):
        two = [cast(f, "IFace2") for f in cast(e, "IEdge").GetTwoAdjacentFaces2()]
        s = [cast(f.GetSurface(), "ISurface") for f in two]
        hub = [q.IsCylinder() and abs(q.CylinderParams[6] * 1e3 - HUB[1]) < 1e-3 and math.dist([v * 1e3 for v in q.CylinderParams[:2]], (C_X, 0)) < 0.01 for q in s]
        if sum(hub) != 1:
            continue
        a, b = cast(e, "IEdge").GetStartVertex(), cast(e, "IEdge").GetEndVertex()
        p = [(u + v) / 2 for u, v in zip(cast(a, "IVertex").GetPoint(), cast(b, "IVertex").GetPoint())]
        n = []
        for q in s:
            n.append(q.EvaluateAtPoint(*p)[:3])
        turn = math.degrees(math.acos(min(1, abs(sum(x * y for x, y in zip(*n))))))      # the surfaces' normals may point either way
        if turn < 1:
            continue                                                    # tangent: nothing to do
        c = [v * 1e3 for v in p]
        got.append((c, round(turn, 2)))
    return got


def edit(root):
    out = _hub_edit(root)
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    activate(left)
    todo = sharp(left)
    print("corners at the hub:", todo)
    assert len(todo) <= 2, ("two at most, one per straight edge: look at the arm", todo)
    out["sharp corners found"] = todo
    v0 = [mass(d)["volume_mm3"] for d in (left, right)]
    if todo:
        r = fillet_named(left, "HubCorners", CORNER, near=[p for p, _ in todo], radius_name="HubCorner_R")
        assert not r["errors"], r
        assert not sharp(left), sharp(left)
        activate(right)
        assert not rebuild(right), whats_wrong(right)
    v1 = [mass(d)["volume_mm3"] for d in (left, right)]
    gain = [b - a for a, b in zip(v0, v1)]
    assert all(-0.01 <= g < 40 for g in gain) and abs(gain[0] - gain[1]) < 0.5, ("an inside corner's round adds metal; less metal means it was an outside corner", gain)
    out["rounds add mm3"], out["volume_mm3 with rounds"] = gain, v1
    return out
