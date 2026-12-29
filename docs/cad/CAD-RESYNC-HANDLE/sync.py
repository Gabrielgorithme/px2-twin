"""CAD-RESYNC-HANDLE: the handle's record, the accepts, and the rows of data/cad_sync/derived.json. No SolidWorks: everything comes from saved reads and exports.

    python docs/cad/CAD-RESYNC-HANDLE/sync.py record | accept | envelope | rows        (in this order, once each)

record   data/cad_sync/records/2026-12-28_resynchandle.json: the 12-27 read with the handle's parts replaced by the final ones. Volumes: SolidWorks (HANDLE-EASY-CAD's change log);
         masses: volume x the material's density; places: SolidWorks, 12-28 21:01; centres and boxes: from the STEP exports. Every other part is the 12-27 read, unchanged, and says so.
accept   the 12-27 refusal's handle parts, which closes that file; then this record's, so the reference ends on the final handle.
"""
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(HERE), str(ROOT / "docs/cad/CAD-RESYNC-MOUNT")]
import mesh_set as MS  # noqa: E402
from px2_twin import cad_stale as CS  # noqa: E402
from tools import cad_sync as cs  # noqa: E402

TASK, TAG, DAY = "CAD-RESYNC-HANDLE", "resynchandle", "2026-12-28"
OLD = ROOT / "data/cad_sync/pending/2026-12-27_resyncmount.json"
REC = cs.RECORDS / f"{DAY}_{TAG}.json"
LOG = json.loads((ROOT / "data/cad_snapshots/2026-12-28_HANDLE-EASY-CAD.json").read_text(encoding="utf-8"))
AFTER = {k: v["after"] for k, v in {**LOG["changed_files"], **LOG["new_files"]}.items()}
NEWFILE = {"M2.5x3 SetScrew": "Fasteners/M2.5/M2.5x3 SetScrew.SLDPRT", "M2.5x4 SetScrew": "Fasteners/M2.5/M2.5x4 SetScrew.SLDPRT", "M3x4 SetScrew": "Fasteners/M3/M3x4 SetScrew.SLDPRT", "M6x20": "Fasteners/M6/M6x20.SLDPRT"}
GONE = ["TopHandle", "HandleSwivel"]
ASM = ("Assemblies/A. Handles.SLDASM", "Assemblies/PX2.SLDASM")
CONF = MS.CONF
r6 = lambda v, n=6: [round(float(x), n) for x in v]  # noqa: E731


def key(c):
    return CONF.get(c, c.rsplit("-", 1)[0])


def record():
    old = cs.read_json(OLD)
    P = json.loads((MS.EXP / "places.json").read_text(encoding="utf-8"))["load_B"]["places"]
    M = MS.meshes()
    files, parts = dict(old["cad_files"]["files"]), dict(old["parts"])
    handle = sorted({key(c) for c in M} | {"HandleStock"})
    for f in {parts[k]["file"] if k in parts else NEWFILE[k] for k in handle}:   # his files are still the ones the shapes came from
        p = CS.cad_dir() / f
        h = cs.sha256(p)
        want = AFTER.get(f) or old["cad_files"]["files"][f]["sha256"]
        assert h == want, (f, "is not the file the shape came from")
        files[f] = {"size": p.stat().st_size, "mtime_ns": p.stat().st_mtime_ns, "sha256": h}
    for f in ("Fasteners/M6/M6x16.SLDPRT", "Fasteners/M3/M3x5 SetScrew.SLDPRT"):
        files.pop(f, None)                                             # no part of PX2 any more
    for k in ("M6x16", "M3x5 SetScrew"):
        parts.pop(k)
    for k in handle:
        q = dict(parts.get(k) or {"file": NEWFILE[k], "config": "Default", "material": "Alloy Steel", "density_g_cm3": 7.7,
                                  "note": "material and density as every other screw (assumed); volume from SolidWorks' triangles"})
        q.pop("read_s", None)
        mine = [c for c in M if key(c) == k]
        vol = LOG["volumes_mm3"].get(k.split("@")[0], {}).get("after")
        if mine:
            T, m = MS.mat(P[mine[0]]), M[mine[0]].copy()
            m.apply_transform(np.linalg.inv(T))
            if vol or k in NEWFILE:
                q["volume_mm3"] = vol or round(abs(float(m.volume)), 1)
                q["com_mm"], q["box_mm"] = r6(m.center_mass, 3), [r6(b, 3) for b in m.bounds]
                assert abs(abs(m.volume) / q["volume_mm3"] - 1) < 0.01, k
            inst = [{"name": f"A. Handles-1/{c}", "transform": r6(P[c][:9], 8) + r6(np.array(P[c][9:12]) * 1e3, 5)} for c in mine]
            here = {i["name"] for i in inst}
            q["instances"] = inst + [i for i in q.get("instances", []) if k == "M4x30" and i["name"].endswith("M4x30-7") and i["name"] not in here]
        else:
            q["volume_mm3"], q["com_mm"], q["box_mm"] = vol, None, None         # the blank the two halves are cut from: not drawn, volume from the change log
        q["mass_g"] = round(q["volume_mm3"] * q["density_g_cm3"] / 1e3, 4)
        q["read_from"] = f"{TASK}: SolidWorks' volume and places, centre and box from the STEP export"
        parts[k] = q
    rec = {**old, "date": DAY, "tag": TAG, "label": "handle: measured (CAD, saved SolidWorks reads and STEP exports of 12-28); every other part: the 12-27 read, unchanged",
           "handle_parts": handle, "taken_from": OLD.relative_to(ROOT).as_posix(), "parts": parts}
    rec["cad_files"] = {"n": len(files), "sha256": hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(), "files": files,
                        "note": "hash of the two assemblies and of every bow part: the 12-27 read's"}
    cs.write_json(REC, rec)
    reg = cs.load_registry()
    print(REC.name, len(parts), "parts; not registered:", cs.coverage(reg, parts)["missing"])
    print({k: parts[k]["mass_g"] for k in handle})


def accept():
    ref, reg, old, rec = cs.load_reference(), cs.load_registry(), cs.read_json(OLD), cs.read_json(REC)
    before = {k: v.get("mass_g") for k, v in ref["parts"].items()}
    wait = cs.read_json(OLD.with_name("2026-12-27_resyncmount.pending.json"))["waits_for"]["parts"]
    names = sorted({*wait, *GONE, "M6x16", "M4x30", "M2x4 SetScrew"})
    print("12-27:", cs.accept_parts(ref, old, names, TASK, reg))
    left = sorted({f["part"] for f in cs.guard(old["parts"], ref, reg)["findings"] if f["refuse"]})
    print("still refused:", left)
    assert not left
    cs.write_json(cs.REFERENCE, ref)
    pend = OLD.with_name("2026-12-27_resyncmount.pending.json")
    d = cs.read_json(pend)
    d.pop("waits_for")
    d["accepted"] = sorted({*d["accepted"], *wait})
    cs.write_json(pend, d)
    print("closed:", cs.close_pending(pend, TASK))
    print("12-28:", cs.accept_parts(ref, rec, [*rec["handle_parts"], "M6x16", "M3x5 SetScrew"], TASK, reg))
    g = cs.guard(rec["parts"], ref, reg)
    print("guard on the final record:", g["verdict"], [f["message"] for f in g["findings"] if f["refuse"]])
    assert g["verdict"] == "PASS"
    cs.write_json(cs.REFERENCE, ref)
    json.dump({"before": before, "after": {k: v.get("mass_g") for k, v in ref["parts"].items()}}, open(ROOT / "scratch/handle_ref_mass.json", "w"))


def envelope():
    import derived_files as DF
    import trigger_files as T
    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    f = ROOT / DF.ENV.format("2026-12-27")
    d = json.loads(f.read_text(encoding="utf-8"))
    m = CC._mesh(CC._scene(MS.SET), "HandleLeft#1")
    g = CO._project_y(m.vertices, m.faces).intersection(T.CLIP)
    for n in d["neighbours"]:
        if n["name"].startswith("HandleLeft"):
            was = n["area_in_clip_mm2"]
            g = g.simplify(0.005)
            n["silhouette_B_clipped"] = [{"exterior": [[round(x, 4), round(y, 4)] for x, y in q.exterior.coords], "interiors": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in q.interiors]}
                                         for q in getattr(g, "geoms", [g]) if q.area > 1e-3]
            n.update(area_in_clip_mm2=round(g.area, 3), y_range_B=r6(m.bounds[:, 1], 4))
            print("HandleLeft in the zone, mm2:", was, "->", n["area_in_clip_mm2"], "y", n["y_range_B"])
    for s in d["source"]["files"]:
        if s["cad"] == "Components/HandleLeft.SLDPRT":
            s.update(sha256=AFTER[s["cad"]], basis=f"silhouette from mesh set {MS.SET}, handle by {TASK} (STEP of 12-28)")
    f.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


def rows():
    der = ROOT / "data/cad_sync/derived.json"
    d, rec = json.loads(der.read_text(encoding="utf-8")), cs.read_json(REC)
    F = rec["cad_files"]["files"]
    mine = sorted({rec["parts"][k]["file"] for k in rec["handle_parts"]})
    day = lambda f: dt.datetime.fromtimestamp(F[f]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M")  # noqa: E731
    basis = f"the file whose shape and place {TASK} took ({REC.relative_to(ROOT).as_posix()})"
    for r in d["rows"]:
        name = r["derived"]
        if name not in ("data/cad_sync/reference.json", "data/meshes/px2_2026-12-27", "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-27.json"):
            continue
        r.pop("waits_for", None)
        take = ["Components/HandleLeft.SLDPRT"] if "envelope" in name else mine
        src = {s["cad"]: s for s in r["sources"] if not s["cad"].endswith(("TopHandle.SLDPRT", "HandleSwivel.SLDPRT", "M6x16.SLDPRT", "M3x5 SetScrew.SLDPRT"))}
        for f in take:
            src[f] = {"cad": f, "sha256": F[f]["sha256"], "mtime": day(f), "basis": basis}
        r["sources"] = [src[k] for k in sorted(src)]
        r["read_on"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
        if "meshes" in name:
            r["what"] = "the twin's 3D mesh set and FE part map (p2_sized, front page): the 12-27 read, with the folding handle's final parts of 12-28 (docs/cad/CAD-RESYNC-HANDLE/mesh_set.py)"
        if "reference" in name:
            r["task"] = "CAD-SYNC .. CAD-RESYNC-MOUNT, CAD-RESYNC-HANDLE"
        elif TASK not in r["task"]:
            r["task"] += f", {TASK}"
        print(name, len(r["sources"]), "sources")
    der.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"record": record, "accept": accept, "envelope": envelope, "rows": rows}[sys.argv[1]]()
