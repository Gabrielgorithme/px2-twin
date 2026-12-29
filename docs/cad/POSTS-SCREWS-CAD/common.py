"""Run 28-29 December, on a copy, then on his files. Shared by the scripts of POSTS-SCREWS-CAD: the numbers of docs/handoffs/POST-ONE-KIND.md (28 December, 21:52) once, and small readers. Not a script of its own."""
import math

REPO_DIR = "docs/cad/POSTS-SCREWS-CAD/"
# post frame: n towards the limb, s along it (+ = limb's tip), from the post's axis
PIN_S, PIN_N, PIN_DEEP, FLOOR_R, MOUTH, PIN_HOLE = 7.5, 2.0, 4.6, 0.5, 0.3, 5.03       # both holes alike, 5.02 to 5.035; left and right posts are the same part
FLAT_N, FLAT_R, POCKET_N, POCKET_R = 9.5, 3.0, 9.65, 2.5


def close(got, want, tol, what):
    assert abs(got - want) < tol, (what, "got", got, "expected", want)


def vol(d):
    return mass(d)["volume_mm3"]


def clean(d, what):
    assert not rebuild(d), (what, whats_wrong(d))
    assert len(body_list(d)) == 1, (what, "bodies", len(body_list(d)))


def read(d, name):
    """Segments of a sketch in part mm: [{name, kind, constr, r, pc, p0, p1}]; status (3 = fully defined)."""
    import sketch_intent as SI
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)

    def xyz(i):
        return tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in range(3))
    return [{"name": s["name"], "kind": s["kind"], "constr": s["constr"], "r": (s.get("r") or 0) * 1e3,
             **{k: xyz(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw], sk.GetConstrainedStatus()


def delete(d, names):
    for n in names:
        f = feature(d, n)
        if f is None:                                                      # a sketch may go with its cut
            continue
        d.ClearSelection2(True)
        assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), n
        assert feature(d, n) is None, n


def bar(d, before=None):
    assert cast(d.FeatureManager, "IFeatureManager").EditRollback(3 if before else 1, before or ""), before


def chamfer(d, name, near, mm, dim_name, tangent=True):
    import sketch_intent as SI
    d.ClearSelection2(True)
    for i, p in enumerate(near):
        assert SI._nearest_edge(d, p).select(i > 0), p
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(4 if tangent else 0, 1, mm / 1e3, math.pi / 4, 0, 0, 0, 0)       # 4 = along tangent edges
    assert f is not None, name
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, dim_name)


def holes(d, r, tol=0.004):
    """Hole centres of radius r, part mm."""
    return [[round(v * 1e3, 4) for v in i["origin"]] for _, i in find_faces(d, type="cylinder", radius_mm=r, tol_mm=tol) if i["concave"]]


def tree(d):
    return [(f.Name, f.GetTypeName2()) for f in features(d) if not f.GetTypeName2().endswith("Folder")]


def report(d, sketches, dims):
    out = {"file": d.GetTitle(), "volume": vol(d), "errors": whats_wrong(d), "tree": tree(d), "fillets": fillet_record(d), "dims": {}}
    for k in dims:
        try:
            out["dims"][k] = dim(d, k)["value_mm"]
        except Exception as e:                                             # noqa: BLE001   a wrong guess is an answer
            out["dims"][k] = "none: %s" % e
    for s in sketches:
        out[s] = {"describe": sketch_describe(d, s), "segments": read(d, s)} if feature(d, s) is not None else "none"
    return out


def flats(d, normal):
    """Flat faces looking along `normal`: [(face, a point on it, part mm)] (face_info gives planes no point)."""
    return [(f, [v * 1e3 for v in f.GetClosestPointOn(0, 0, 0)[:3]]) for f, _ in find_faces(d, type="plane", normal=normal)]


def unlink(d, sketch, pick, types):
    """Takes relations out of an existing sketch, geometry unmoved: pick(ISketch) -> the segment or point whose relations of these types go."""
    d.ClearSelection2(True)
    assert feature(d, sketch).Select2(False, 0)
    d.EditSketch()
    try:
        sk = cast(cast(d.SketchManager, "ISketchManager").ActiveSketch, "ISketch")
        rel = [cast(x, "ISketchRelation") for x in pick(sk).GetRelations() or ()]
        print(sketch, "relations there", [x.GetRelationType() for x in rel])
        go = [x for x in rel if types is None or x.GetRelationType() in types]
        assert len(go) == 1 and cast(sk.RelationManager, "ISketchRelationManager").DeleteRelation(go[0]), (sketch, "one link expected")
    finally:
        cast(d.SketchManager, "ISketchManager").InsertSketch(True)


def merging():
    """sketch_edit keeps handles of points that grew together and dies on them: drop the dead ones before and after each relation."""
    import sketch_intent as SI
    if getattr(SI._Draw, "_drops", False):
        return
    old = SI._Draw.relate

    def relate(self, kind, names):
        prune(self)
        r = old(self, kind, names)
        prune(self)
        return r

    def prune(self):
        for n in list(self.pts):
            try:
                self.pts[n].X, self.pts[n].Status
            except Exception:                                              # noqa: BLE001   merged away
                self.pts.pop(n)
    SI._Draw.relate, SI._Draw._drops = relate, True
