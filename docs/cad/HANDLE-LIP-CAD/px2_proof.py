"""PX2 with the new Preload cam mates: state["px2_save"] saves (then the file is closed), a reopening, ten changes of configuration, each cam pushed far off and rebuilt -> state["px2_proof_out"] (json).
Run after px2_cams.py, PX2 still open. The left cam is read against its place before the task, the right one against its own place when first saved and against the left one's mirror image. Pushes are never saved."""
_s = open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-LIP-CAD/px2_cams.py", encoding="utf-8").read()
_s = _s[:_s.index("def twin_face(")]
exec(_s)
outside = [x.GetPathName() for x in docs() if not x.GetPathName().lower().startswith(R_.lower()) and not x.IsOpenedReadOnly()]
assert not outside, outside
MU = cast(swApp.GetMathUtility(), "IMathUtility")
where = lambda n: [float(q) for q in cast(comp(n).Transform2, "IMathTransform").ArrayData]
import sys
import types
sys.path.insert(0, r"C:/PX2work/wt2/w6/tools/sw")
import save_watch
HW = types.SimpleNamespace(components=components, cast=cast, save_verified=save_verified)
O = {"places": {}, "rows": []}


def row(what):
    o, right, rest = off()
    c = now()
    here = {n: place(n) for n in CAMS}
    O["places"].setdefault(c, here)
    r = {"what": what, "configuration": c, "cams_from_first_mm_deg": [[round(v, 5) for v in far(here[n], O["places"][c][n])] for n in CAMS], "left_from_before": o["LeftCam-1"], "right_from_before": o["MirrorLeftCam-1"], "right_assembly": right, "rest": rest, "mirror": mirrored(), "errors": wrong()}
    O["rows"].append(r)
    print(what, c, r["cams_from_first_mm_deg"], o["LeftCam-1"], rest[0], r["mirror"][0], r["errors"], flush=True)
    return max(max(v) for v in r["cams_from_first_mm_deg"]) < 1e-3 and rest[0] < 1e-3 and not r["errors"] and r["mirror"][0] < 1e-3


def go(c):
    d.ShowConfiguration2(c)
    d.EditRebuild3()


with quiet():
    for c in ("Load", "Preload"):
        go(c)
        assert row("before saving")
    ref = save_watch.places(d, HW)
    for k in range(state["px2_save"]):
        r = save_watch.save(d, HW, ref)
        assert r["ok"] and row("save %d" % (k + 1)), r
        for c in ("Load", "Preload"):
            go(c)
            assert row("after save %d" % (k + 1))
    changed = [x.GetPathName() for x in docs() if x.GetSaveFlag()]
swApp.CloseAllDocuments(True)
exec(_s)
with quiet():
    row("reopened")
    for k in range(10):
        go("Load" if now() == "Preload" else "Preload")
        row("change %d" % (k + 1))
    if state.get("px2_push", True):
        for c in ("Preload", "Load"):
            go(c)
            for n in CAMS:
                for a in (60, 85.502, 175, -110):
                    v = where(n)
                    comp(n).Transform2 = MU.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(q) for q in rotate_about(v, v[9:12], (0, 0, 1), math.radians(a))]))
                    d.EditRebuild3()
                    row("%s pushed %s deg" % (n.split("/")[1], a))
O["worst_cam_from_first"] = max(max(max(v) for v in r["cams_from_first_mm_deg"]) for r in O["rows"])
json.dump(O, open(state["px2_proof_out"], "w"))
print("worst", O["worst_cam_from_first"], "errors", [r["what"] for r in O["rows"] if r["errors"]], "left marked changed in memory after the last look", len(changed))
swApp.CloseAllDocuments(True)
