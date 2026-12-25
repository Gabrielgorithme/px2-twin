"""CAD-RESYNC-LAST: data/cad_sync/derived.json rows after this read (record 2026-12-25_resynclast). A newer extraction goes beside
the old file, which gets superseded_by; nothing is deleted. Run once. The reference row waits for the coordinator's accepts.

    python docs/cad/CAD-RESYNC-LAST/derived_update.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402

DER, TASK, DAY = REPO / "data/cad_sync/derived.json", "CAD-RESYNC-LAST", "2026-12-25"
d = json.loads(DER.read_text(encoding="utf-8"))
rows, by = d["rows"], {r["derived"]: r for r in d["rows"]}
F = json.loads((REPO / "data/cad_sync/pending/2026-12-25_resynclast.json").read_text(encoding="utf-8"))["cad_files"]["files"]
now = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
H = f"hashed by the {TASK} cad_sync read (record 2026-12-25_resynclast)"


def src(cad, basis):
    return {"cad": cad, "sha256": F[cad]["sha256"], "mtime": dt.datetime.fromtimestamp(F[cad]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}


def add(new, old, why, sources=None, basis=H, **kw):
    assert new not in by and (REPO / new).exists(), new
    o = by[old]
    row = {"derived": new, "what": o["what"], "task": TASK, "read_on": now, "readers": o["readers"],
           "sources": sources or [src(s["cad"], basis) for s in o["sources"]], **kw}
    rows.append(row)
    by[new] = row
    o["superseded_by"] = f"{new} ({TASK}, {DAY}: {why})"
    print(new, "<-", old)


STEP = H + f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)"
add(f"data/meshes/px2_{DAY}", "data/meshes/px2_2026-12-22",
    "p2_sized moved onto the 12-25 set, FE fields re-mapped; this set holds the cam of 12-13, the old limb clamps, axles, cable knob, Sear and cushions; kept, nothing reads it as a build",
    [src(f, H) for f in sorted(F)], what=f"the twin's 3D mesh set and FE part map (p2_sized, front page) from the 12-25 read (docs/cad/{TASK}/read_cad.py)")
add(f"data/cad_exports/{DAY}_{TASK}_cam", "data/cad_exports/2026-12-14_TWIN-MESH_cam",
    "CAM-FLOW-CAD's stronger cam; kept: p2_pick, the comparison build, still reads the 12-13 cam", what="cam mass properties of the cam saved 12-24")
by[f"data/cad_exports/{DAY}_{TASK}_cam"]["readers"] = ["px2_twin/twin/build.py (p2_sized's cam_mass_properties)"]
W = "same shape: only sketch upkeep since (CAD-SKETCH-SWEEP), STEP difference 0 mm3"
add(f"docs/fe/inputs/SliderBody_MidPlate2_frameB_{DAY}.step", "docs/fe/inputs/SliderBody_MidPlate2_frameB_2026-12-20.step", W, basis=STEP)
add(f"docs/fe/inputs/SliderBody_OutPlateV2_frameB_{DAY}.step", "docs/fe/inputs/SliderBody_OutPlateV2_frameB_2026-12-20.step", W, basis=STEP)
add(f"docs/fe/inputs/TriggerRight_{DAY}.step", "docs/fe/inputs/TriggerRight_2026-12-22.step", W, basis=STEP)
add(f"docs/cad/CAD-STALE/trigR_faces_{DAY}.json", "docs/cad/CAD-STALE/trigR_faces_2026-12-22.json", "same faces (0.000 mm2 apart)", basis=STEP)
P = "SAFE-POCKET-CAD's safety pocket (-2.09 / +0.17 mm3)"
add(f"docs/fe/inputs/TriggerLeft_{DAY}.step", "docs/fe/inputs/TriggerLeft_2026-12-22.step", P, basis=STEP)
add(f"docs/cad/CAD-STALE/trigL_faces_{DAY}.json", "docs/cad/CAD-STALE/trigL_faces_2026-12-22.json", P, basis=STEP)
add(f"docs/fe/inputs/Tensioner_{DAY}.step", "docs/fe/inputs/Tensioner_2026-12-22_nose.step",
    "DRYFIRE-GAINS' slot edge (+1.95 mm3); kept: input of committed FE results", basis=STEP, readers=["new FE studies (the old copy's reader docs/tens_resolve/slot_nose/cases.py still names the old file)"])
S = "SEAR-ROUNDS-CAD's nose corner R1.5 and axle lugs R2.2"
add(f"docs/cad/CAD-STALE/sear_rest_{DAY}.json", "docs/cad/CAD-STALE/sear_rest_2026-12-21.json", S, basis=STEP)
for n in ("sear_cad_profiles", "sear_vs_nut"):
    add(f"docs/cad/{TASK}/{n}_{DAY}.json", f"docs/cad/CAD-RESYNC-1220/{n}_2026-12-21.json", S, basis=STEP)
o = by["docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-22.json"]
add(f"docs/cad/CAD-STALE/trigger_zone_envelope_{DAY}.json", o["derived"], "DRYFIRE-GAINS' Tensioner; the plates' outlines are the same",
    [src(s["cad"], H + ("; silhouette from the 12-25 mesh set" if s["cad"].endswith("/Tensioner.SLDPRT") else
                        "; file unchanged since the 12-22 silhouette" if F[s["cad"]]["sha256"] == s["sha256"] else
                        "; silhouette the same on the 12-22 and 12-25 mesh sets (0.000 mm2)")) for s in o["sources"]])
o = by["data/latch_export/latch_2026-12-24"]
new = f"data/latch_export/{CC.MESH_SET}"
assert new == f"data/latch_export/latch_{DAY}" and len(o["governing"]) == 1
got = json.loads((REPO / new / "parts.json").read_text(encoding="utf-8"))["sources"]
assert all(F[s["cad"]]["sha256"] == got.get(s["cad"], F[s["cad"]]["sha256"]) for s in o["sources"])
typed = lambda s: s.get("why", "").startswith("not read as geometry")  # noqa: E731
MIR = "Bearings/Mirror2x1 Oblong Slider Trimmed.SLDPRT"           # the second closer bushing, its own part, now in the export too
assert set(got) == {s["cad"] for s in o["sources"] if not typed(s)} | {MIR}
add(new, o["derived"], "CLOSER-CLEAR-CAD's trimmed closer bushing", [{**{k: v for k, v in src(s["cad"], "").items() if k != "basis"}, "why": s["why"]}
     for s in [*o["sources"], {"cad": MIR, "why": "read by build_latch_export.py"}]],
    governing=o.pop("governing"))
r = by["docs/sear_bush/searbush_asbuilt_spec.json"]
for s in r["sources"]:
    if F[s["cad"]]["sha256"] != s["sha256"]:
        assert s["cad"] in ("Components/TriggerLeft.SLDPRT", "Components/Sear.SLDPRT"), s["cad"]
        s.update(src(s["cad"], f"re-read 12-25 (docs/cad/{TASK}/searbush_reread_2026-12-25.json): pivots, holes, poses as on 12-22, only the volume moved ("
                     + ("SAFE-POCKET-CAD: the safety pocket" if "Trigger" in s["cad"] else "SEAR-ROUNDS-CAD: nose corner and axle-lug rounds") + ", shapes the spec does not hold)"))
r["task"], r["read_on"] = f"SEAR-BUSH (checked CAD-RESYNC-1219, CAD-RESYNC-1220, CAD-RESYNC-NEXT, {TASK})", now
for r in rows:
    if not r.get("superseded_by") and not r.get("pinned") and r["derived"] != "data/cad_sync/reference.json":
        off = [s["cad"] for s in r["sources"] if s["cad"] in F and F[s["cad"]]["sha256"] != s["sha256"]]
        if off:
            print("STILL BEHIND:", r["derived"], off)
DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
