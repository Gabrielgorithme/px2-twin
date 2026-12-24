"""tools/cad_sync_sw.py on the COPIES of PX2 on Winder: one read with a window, one without, then compared as numbers.
Runs there as a subprocess: sync_on_winder.py <job folder> (which holds cad_sync_sw.py). Nothing is saved; the STEP is a copy."""
import json
import os
import sys
import time

job = sys.argv[1].replace("\\", "/").rstrip("/")
assert "/sw_jobs/" in job, "copies only"
os.environ["PX2_ONEDRIVE"] = job
sys.path.insert(0, job)
import cad_sync_sw as S  # noqa: E402

sw = S.connect()
assert not S.open_documents(sw), "a document is open: not mine, stop"
out, files = {}, S.cad_file_list()
for mode in ("window", "hidden"):
    os.environ["PX2_SW_HIDDEN_OPEN"] = "0" if mode == "window" else "1"
    t = time.time()
    with S.no_redraw(sw):
        doc, err, warn, ok = S.open_px2(sw)
        t_open = time.time() - t
        vis = [d.GetTitle() for d in (S.cast(x, "IModelDoc2") for x in sw.GetDocuments()) if d.Visible]
        step = f"{job}/out/sync_{mode}_{int(t)}.step"
        r = dict(open=[err, ok], wrong=S.whats_wrong(doc), parts=S.read_parts(doc, {k: {} for k in ("Sear", "LeftCam", "NutV2")}, log=lambda *a: None),
                 axle=S.axle_reference(doc), step_ok=S.export_step(sw, doc, step))
        outside = [d for d in (S.cast(x, "IModelDoc2").GetPathName() for x in sw.GetDocuments()) if "SW-CRASH-2" not in d]
        S.close_doc(sw, doc)
    for p in r["parts"].values():
        p.pop("read_s")                       # a time, not a value
    out[mode] = json.loads(json.dumps(r, default=str))
    print(mode, "open", round(t_open, 1), "s, all", round(time.time() - t, 1), "s, windows", vis, "outside", outside,
          "left open", len(S.open_documents(sw)), "step bytes", os.path.getsize(step), "parts", len(r["parts"]), flush=True)


def differences(a, b, at=""):
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted(set(a) | set(b)) for d in differences(a.get(k), b.get(k), f"{at}/{k}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{at}[{i}]")]
    return [] if a == b else [(at, a, b)]


d = differences(out["window"], out["hidden"])
print("differences", len(d), d[:10])
print("whats_wrong", len(out["hidden"]["wrong"]), "step", out["window"]["step_ok"], out["hidden"]["step_ok"])
print("CAD copies untouched:", S.cad_file_list() == files)
