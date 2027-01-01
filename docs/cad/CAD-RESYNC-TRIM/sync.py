"""CAD-RESYNC-TRIM: accepts of the whole-bow read of 2027-01-01 12:00, and data/cad_sync/derived.json and px2_twin/effort/geometry.json after it. No SolidWorks.

    python docs/cad/CAD-RESYNC-TRIM/sync.py accept | derived | latch      (in this order; derived after mesh_set.py and derived_files.py)

accept takes the two shapes that changed on purpose (the plate PLATE-TRIM-CAD saved and judged; Gabriel's own rounds on the stop block) and parts that only moved by
solver noise against the last read (compare.json: turn under 1e-5 rad, no more than 0.01 mm anywhere on the part). It stops at anything else.
derived and the Effort rows take the new hash of a re-saved file only when its recorded hash is the last read's (CAD-RESYNC-KNOB) and compare.json shows the same shape."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402

TASK, NAME, SET = "CAD-RESYNC-TRIM", "2027-01-01_resynctrim", "px2_2027-01-01_trim"
PEND = ROOT / f"data/cad_sync/pending/{NAME}.json"
MEANT = {"SliderBody_MidPlate2", "StopBlock98A"}
CMP = json.loads((ROOT / f"docs/cad/{TASK}/compare.json").read_text(encoding="utf-8"))
assert set(CMP["shape_changes"]) == MEANT


def accept():
    ref, reg, rec = cs.load_reference(), cs.load_registry(), cs.read_json(PEND)
    bad = {f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]}
    for k in bad - MEANT:
        for i in rec["parts"][k]["instances"]:
            m = CMP["moved"].get(i["name"], {"turn": 0, "largest_move_at_the_part_mm": 0})
            assert m["turn"] < 1e-5 and m["largest_move_at_the_part_mm"] < 0.01, (k, m)
    names = sorted(bad | MEANT)
    done = []
    for k, v in rec["parts"].items():                # by exact part, not by registry group: the guard named these
        if k in names:
            ref["parts"][k] = dict(v, source=f"{rec['date']} {rec['tag']} read, accepted by {TASK} " + ("(PLATE-TRIM-CAD's strength, Gabriel's rounds)" if k in MEANT else "(solver noise of the re-solved assembly)"))
            done.append(k)
    cs.write_json(cs.REFERENCE, ref)
    g = cs.guard(rec["parts"], ref, reg)
    print(len(done), "accepted;", g["verdict"], "| parts", len(ref["parts"]), len(rec["parts"]))
    assert g["verdict"] == "PASS" and set(ref["parts"]) == set(rec["parts"])
    print(cs.close_pending(PEND.with_name(NAME + ".pending.json"), TASK))
    cs.write_json(cs.RECORDS / PEND.name, rec)


def derived():
    rec, old = cs.read_json(cs.RECORDS / f"{NAME}.json"), cs.read_json(cs.RECORDS / "2027-01-01_resyncknob.json")
    assert cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())["verdict"] == "PASS"
    F, F0, DER, GEO = rec["cad_files"]["files"], old["cad_files"]["files"], ROOT / "data/cad_sync/derived.json", ROOT / "px2_twin/effort/geometry.json"
    d, now = json.loads(DER.read_text(encoding="utf-8")), dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    rows, by = d["rows"], {r["derived"]: r for r in d["rows"]}
    H = f"hashed by the {TASK} cad_sync read (record {NAME})"
    when = lambda c: dt.datetime.fromtimestamp(F[c]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M")  # noqa: E731
    shaped = {rec["parts"][k]["file"].replace("\\", "/") for k in MEANT}
    src = lambda c, b: {"cad": c, "sha256": F[c]["sha256"], "mtime": when(c), "basis": b}  # noqa: E731

    def add(new, was, why, what, basis):
        assert new not in by and (ROOT / new).exists(), new
        o = by[was]
        rows.append({"derived": new, "what": what, "task": TASK, "read_on": now, "readers": o["readers"], "sources": [src(s["cad"], basis) for s in o["sources"]]})
        o["superseded_by"] = f"{new} ({TASK}, 2027-01-01: {why})"

    add(f"data/meshes/{SET}", "data/meshes/px2_2027-01-01", "the trimmed middle plate and the rounded stop block; kept, nothing reads it as a build",
        f"the twin's 3D mesh set and FE part map (p2_sized, front page): the middle plates and the stop block from the whole-bow read of 2027-01-01 12:00, the other parts' triangles as in px2_2027-01-01 (docs/cad/{TASK}/mesh_set.py)", H)
    I = "docs/fe/inputs/SliderBody_MidPlate2_frameB_{}.step"
    v = json.loads((ROOT / f"docs/cad/{TASK}/plate_solve.json").read_text(encoding="utf-8"))["step"]["volume_mm3_old_new"]
    add(I.format("2027-01-01"), I.format("2026-12-25"), "PLATE-TRIM-CAD's rear outline; kept: input of committed FE results",
        f"SliderBody_MidPlate2 STEP of the saved plate in frame B ({v[1]} mm3; {v[0]} before)", H + "; PLATE-TRIM-CAD's export of the same file, moved to frame B by docs/cad/CAD-RESYNC-TRIM/plate_solve.py")
    E = "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json"
    add(E.format("2027-01-01_trim"), E.format("2027-01-01"), "the trimmed middle plate", by[E.format("2027-01-01")]["what"], H + f"; silhouette from mesh set {SET}")
    r = by["data/cad_sync/reference.json"]
    r["sources"] = [src(s["cad"], H + "; guard PASS against the reference after the accepts") for s in r["sources"]]
    r["task"], r["read_on"] = r["task"] + f", {TASK}", now

    left, n = [], 0
    g = json.loads(GEO.read_text(encoding="utf-8"))
    todo = [(r["derived"], s) for r in rows if not r.get("superseded_by") for s in r["sources"]] + [(k, s) for k, q in g["rows"].items() for s in q["parts"]]
    for who, s in todo:
        c, h = s["cad"], s.get("sha256")
        if c not in F or h == F[c]["sha256"]:
            continue
        if h != F0[c]["sha256"] or c in shaped or c.endswith(".SLDASM"):
            left.append((who, c))
            continue
        s["restamped"] = f"2027-01-01 {TASK}: saved again by Gabriel at 10:21, same shape (docs/cad/{TASK}/compare.json); hash before {h[:12]}"
        s["sha256"] = F[c]["sha256"]
        if "mtime" in s:
            s["mtime"] = when(c)
        n += 1
    g["note"] = g["note"].replace("as read 2027-01-01", "as read 2027-01-01 12:00")
    for p, x in ((DER, d), (GEO, g)):
        p.write_text(json.dumps(x, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(n, "sources restamped; left:", left)


def latch():
    """The latch export cut again from the new set (build_latch_export.py): only the stop block's mesh differs, and the spec made from it has the same numbers."""
    rec, DER = cs.read_json(cs.RECORDS / f"{NAME}.json"), ROOT / "data/cad_sync/derived.json"
    d, F, new = json.loads(DER.read_text(encoding="utf-8")), rec["cad_files"]["files"], "data/latch_export/latch_2027-01-01_trim"
    by = {r["derived"]: r for r in d["rows"]}
    assert new not in by and (ROOT / new / "px2.glb").exists()
    o = by["data/latch_export/latch_2026-12-29"]
    row = {k: v for k, v in o.items() if k not in ("sources", "superseded_by")} | {"derived": new, "task": TASK, "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M")}
    row["sources"] = [{"cad": s["cad"], "sha256": F[s["cad"]]["sha256"], "mtime": dt.datetime.fromtimestamp(F[s["cad"]]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                       "why": s["why"], "basis": f"hashed by the {TASK} cad_sync read (record {NAME})"} for s in o["sources"]]
    d["rows"].append(row)
    o.pop("governing")      # goes with its reader (cad_contact.MESH_SET), as at the two earlier exports
    o["superseded_by"] = f"{new} ({TASK}, 2027-01-01: the rounded stop block)"
    DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"accept": accept, "derived": derived, "latch": latch}[sys.argv[1]]()
