"""CAD-RESYNC-NEXT: data/cad_sync/derived.json rows after this read (record 2026-12-22_resyncnext). A newer extraction goes
beside the old file, which gets superseded_by; nothing is deleted. Run once.

    python docs/cad/CAD-RESYNC-NEXT/derived_update.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
DER = REPO / "data/cad_sync/derived.json"
TASK = "CAD-RESYNC-NEXT"
d = json.loads(DER.read_text(encoding="utf-8"))
rows, by = d["rows"], {r["derived"]: r for r in d["rows"]}
rec = json.loads((REPO / "data/cad_sync/pending/2026-12-22_resyncnext.json").read_text(encoding="utf-8"))
F = rec["cad_files"]["files"]
now = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")


def src(cad, basis):
    return {"cad": cad, "sha256": F[cad]["sha256"], "mtime": dt.datetime.fromtimestamp(F[cad]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
            "basis": basis}


def add(new, old, why, sources, readers, what=None, **kw):
    assert new not in by, new
    assert (REPO / new).exists(), new
    row = {"derived": new, "what": what or by[old]["what"], "task": TASK, "read_on": now, "readers": readers, "sources": sources, **kw}
    rows.append(row)
    by[new] = row
    by[old]["superseded_by"] = f"{new} ({TASK}, {now[:10]}: {why})"
    print(new, "<-", old)


H = f"hashed by the {TASK} cad_sync read (record 2026-12-22_resyncnext)"
old = by["data/meshes/px2_2026-12-21"]
add("data/meshes/px2_2026-12-22", "data/meshes/px2_2026-12-21",
    "p2_sized moved onto the 12-22 set, FE fields re-mapped, latch outlines re-cut; this set holds the R6 release block, the old stop window, "
    "Tensioner, BoltGuide and M6x16; kept, nothing reads it as a build",
    [src(f, H) for f in sorted(F)], old["readers"],
    what="the twin's 3D mesh set and FE part map (p2_sized, front page) from the 12-22 read (STEP PX2_2026-12-22_as_saved: StopBlock98A "
         "and BackerFlatHSS2x4 at the places PX2.SLDASM stores, docs/cad/CAD-RESYNC-NEXT/step_as_saved.py)",
    governing=old["governing"])
W = "TRIG-STOP-TRIM's stop-window trim"
for s, n in (("L", "Left"), ("R", "Right")):
    f = f"Components/Trigger{n}.SLDPRT"
    o = f"docs/cad/CAD-STALE/trig{s}_faces_2026-12-19.json"
    add(o.replace("12-19", "12-22"), o, W, [src(f, H + "; faces read from TRIG-STOP-TRIM's STEP of the saved part")], by[o]["readers"])
    o = f"docs/fe/inputs/Trigger{n}_2026-12-20.step"
    add(o.replace("12-20", "12-22"), o, W + "; kept: input of committed FE results",
        [src(f, H + "; STEP exported by TRIG-STOP-TRIM after its save, same part hash")], by[o]["readers"])
o = "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json"
add(o.replace("12-21", "12-22"), o, "TENSIONER-SLOT-NOSE's Tensioner and TENSIONER-CORNER's HandleLeft",
    [src(s["cad"], H + ("; silhouette re-cut from the 12-22 mesh set" if s["cad"].split("/")[-1][:-7] in ("Tensioner", "HandleLeft")
                        else "; file unchanged since the 12-21 silhouette")) for s in by[o]["sources"]], by[o]["readers"])
r = by["docs/sear_bush/searbush_asbuilt_spec.json"]
for s in r["sources"]:
    if F[s["cad"]]["sha256"] != s["sha256"]:
        assert s["cad"] in ("Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"), s["cad"]
        s.update(src(s["cad"], "re-read 12-22 (docs/cad/CAD-RESYNC-NEXT/searbush_reread_2026-12-22.json): every check as on 12-21 but the "
                               "volume (TRIG-STOP-TRIM: only the stop-bolt window changed, a feature the spec does not hold)"))
r["task"], r["read_on"] = "SEAR-BUSH (checked CAD-RESYNC-1219, CAD-RESYNC-1220, CAD-RESYNC-NEXT)", now
for r in rows:  # anything else this read shows as changed is printed, never re-hashed silently
    if not r.get("superseded_by") and not r.get("pinned") and r["derived"] != "data/cad_sync/reference.json":
        off = [s["cad"] for s in r["sources"] if s["cad"] in F and F[s["cad"]]["sha256"] != s["sha256"]]
        if off:
            print("STILL BEHIND:", r["derived"], off)
DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")

# the latch outlines are cut from the new set (cad_contact.MESH_SET, p2_pick_latch_spec.json cad_contact.mesh_set), so the governing
# reader left the old set with them; first shown by cad_stale after the rows above were written
from px2_twin.sims.latch_contact import cad_contact  # noqa: E402

spec = json.loads((REPO / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
assert cad_contact.MESH_SET == spec["cad_contact"]["mesh_set"] == "px2_2026-12-22"
by["data/meshes/px2_2026-12-21"].pop("governing", None)
DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
