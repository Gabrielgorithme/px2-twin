"""CAD-RESYNC-KNOB: registry, accepts of the whole-bow read of 2027-01-01, and data/cad_sync/derived.json after it. No SolidWorks.

    python docs/cad/CAD-RESYNC-KNOB/sync.py registry | accept | derived      (in this order, once each; derived after mesh_set.py, derived_files.py and cord_files.py)

Every refused part is a change of KNOB-B-CAD's, asked for by Gabriel on 31 December and audited; KNOB-B-CHECK solved the shape. accept stops at any other refused part."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402

TASK, DAY, NAME = "CAD-RESYNC-KNOB", "2027-01-01", "2027-01-01_resyncknob"
PEND = ROOT / f"data/cad_sync/pending/{NAME}.json"
MEANT = {"CableKnob", "Tensioner", "LoadCableM_ext", "LoadCableP_ext", "M8 Nut", "M8 Washer", "M8x12 Shoulder"}
NEW = "M6x10 Countersunk"


def registry():
    d = cs.read_json(cs.REGISTRY)
    k, t = d["parts"]["CableKnob"], d["parts"]["Tensioner"]
    k["used_by"][0] = "KNOB-B-CHECK's contact solve (docs/dryfire/knob_b/results.json), the knob's Effort rows and pictures (docs/cad/CAD-RESYNC-KNOB/knob_solve.json)"
    k["recipe"]["todo"] = "re-run docs/dryfire/knob_b/model.py on the new geometry (and docs/cad/CAD-RESYNC-KNOB/knob_solve.py for the rows), and re-read the anchor positions for drift"
    t["used_by"][-1] = "effort rows (px2_twin/effort/rows.json: docs/dryfire/knob_b/results.json, joint in contact; ringing docs/dryfire/knob_b/ring.json) and the twin's part map (static)"
    cs.write_json(cs.REGISTRY, d)
    print("in neither list:", cs.coverage(cs.load_registry(), cs.read_json(PEND)["parts"])["missing"])


def accept():
    ref, reg, rec = cs.load_reference(), cs.load_registry(), cs.read_json(PEND)
    bad = {f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]}
    assert bad == MEANT, bad ^ MEANT
    print(cs.accept_parts(ref, rec, sorted(MEANT | {NEW}), f"{TASK} (judged by KNOB-B-CHECK, drawn by KNOB-B-CAD)", reg))
    cs.write_json(cs.REFERENCE, ref)
    g = cs.guard(rec["parts"], ref, reg)
    print(g["verdict"], "| parts", len(ref["parts"]), len(rec["parts"]))
    assert g["verdict"] == "PASS" and set(ref["parts"]) == set(rec["parts"])
    print(cs.close_pending(PEND.with_name(NAME + ".pending.json"), TASK))
    cs.write_json(cs.RECORDS / PEND.name, rec)


def derived():
    rec = cs.read_json(cs.RECORDS / f"{NAME}.json")
    n = len(rec["parts"])
    assert cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())["verdict"] == "PASS"
    F, DER = rec["cad_files"]["files"], ROOT / "data/cad_sync/derived.json"
    d = json.loads(DER.read_text(encoding="utf-8"))
    rows, by, now = d["rows"], {r["derived"]: r for r in d["rows"]}, dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    H = f"hashed by the {TASK} cad_sync read (record {NAME})"

    def src(cad, basis=H):
        return {"cad": cad, "sha256": F[cad]["sha256"], "mtime": dt.datetime.fromtimestamp(F[cad]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}

    def cads(o):
        """A row's CAD files as the bow has them now: the M8 screw, washer and nut out, the M6x10 in."""
        c = [s["cad"] for s in o["sources"]]
        return [q for q in c if not q.startswith("Fasteners/M8/")] + (["Fasteners/M6/M6x10 Countersunk.SLDPRT"] if any(q.startswith("Fasteners/M8/") for q in c) else [])

    def add(new, old, why, what, basis=H):
        assert new not in by and (ROOT / new).exists(), new
        o = by[old]
        rows.append({"derived": new, "what": what, "task": TASK, "read_on": now, "readers": o["readers"], "sources": [src(c, basis) for c in cads(o)]})
        o["superseded_by"] = f"{new} ({TASK}, {DAY}: {why})"

    add(f"data/meshes/px2_{DAY}", "data/meshes/px2_2026-12-30", "p2_sized moved onto the 2027-01-01 set; kept, nothing reads it as a build",
        f"the twin's 3D mesh set and FE part map (p2_sized, front page): bar, cable knobs, their M6x10 screws and the drawn cables from the whole-bow read of {DAY}, the other parts' triangles as on 12-30 (docs/cad/{TASK}/mesh_set.py)")
    v = json.loads((ROOT / f"docs/cad/{TASK}/derived_files.json").read_text(encoding="utf-8"))["steps"]["Tensioner"]["volume_mm3_old_new"]
    add(f"docs/fe/inputs/Tensioner_{DAY}.step", "docs/fe/inputs/Tensioner_2026-12-30.step", "KNOB-B-CAD's round hole and screw seat; kept: input of committed FE results",
        f"Tensioner STEP copy exported read-only from the part saved in his CAD ({v[1]} mm3; {v[0]} before), part frame as the old copy", H + f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)")
    E = "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json"
    add(E.format(DAY), E.format("2026-12-30"), "KNOB-B-CAD's bar", by[E.format("2026-12-30")]["what"], H + f"; silhouette from mesh set px2_{DAY}")
    for name, how in (("data/cad_sync/reference.json", f"; guard PASS {n}/{n} parts against the reference after the accepts"),
                      ("data/string_spec.json", f"; the cables' eye round the new knob read in the saved cable parts (docs/cad/{TASK}/cord_files.json)"),
                      ("docs/cad/CAD-STR/string_geometry.json", f"; regenerated by string_geometry.py for the new knob and compared with the saved cable (docs/cad/{TASK}/cord_files.json)")):
        r = by[name]
        r["sources"] = [src(c, H + how) for c in (sorted(F) if name.endswith("reference.json") else cads(r))]
        r["task"], r["read_on"] = r["task"] + f", {TASK}", now
    for r in rows:
        if not r.get("superseded_by") and not r.get("pinned"):
            off = [s["cad"] for s in r["sources"] if s["cad"] not in F or F[s["cad"]]["sha256"] != s["sha256"]]
            if off:
                print("STILL BEHIND:", r["derived"], off)
    DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"registry": registry, "accept": accept, "derived": derived}[sys.argv[1]]()
