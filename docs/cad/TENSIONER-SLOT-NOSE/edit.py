"""TENSIONER-SLOT-NOSE: the edit, run inside SolidWorks (sw_run_script) on an open Tensioner document (a copy, then his).
Sketch10's own dimensions change (D2 = outer radius round the knob slot's end; D7 = where the forward leg starts, along X).
Turning the leg makes Chamfer1 lose 4 of its 68 edges and Fillet_RearCornerEdge its chain with them: each gets its recorded
edges back, once, whole set (fillet_reapply's edge-by-edge fallback took 14 min on the first copy and crashed SolidWorks on
the second). Nothing is saved here."""
import cad_tools as ct


def drive(d, dims):
    m = cast(d, "IModelDoc2")
    rec = {r["feature"]: r for r in fillet_record(d)}
    for k, v in dims.items():
        cast(m.Parameter(f"{k}@Sketch10"), "IDimension").SetSystemValue3(v / 1e3, 1, None)
    m.ForceRebuild3(False)
    log = []
    for n in ("Chamfer1", "Fillet_RearCornerEdge"):
        f = feature(d, n)
        if not f.GetErrorCode2()[0]:
            log.append((n, "no error"))
            continue
        t = time.time()
        data, cur, new = ct._access_and_match(d, f, rec[n], 5e-3)
        ok = ct._modify(d, f, data, new)
        m.ForceRebuild3(False)
        log.append((n, "kept", len(cur), "given", len(new), "modify", ok, "error now", f.GetErrorCode2(), round(time.time() - t, 1)))
    return log


def edge_counts(d):
    m = cast(d, "IModelDoc2")
    out = {}
    for n, i in (("Chamfer1", "IChamferFeatureData2"), ("Fillet_RearCornerEdge", "ISimpleFilletFeatureData2")):
        fd = cast(feature(d, n).GetDefinition(), i)
        fd.AccessSelections(m, None)
        try:
            e = list(fd.Edges or [])
            out[n] = [len(e), sum(x is None for x in e)]
        finally:
            fd.ReleaseSelectionAccess()
    return out
