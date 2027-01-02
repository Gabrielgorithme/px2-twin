"""CAD-RESYNC-BAR: accepts of the whole-bow read of 2027-01-02 09:19, and data/cad_sync/derived.json and px2_twin/effort/geometry.json after it. No SolidWorks.

    python docs/cad/CAD-RESYNC-BAR/sync.py accept | derived | latch      (in this order; derived after mesh_set.py and derived_files.py)

accept takes the shapes that changed on purpose, each under the finished task that made and judged it (WHY), and parts that only moved by solver noise against the last
read (compare.json: turn under 1e-5 rad, no more than 0.01 mm anywhere on the part). It stops at anything else.
derived and the Effort rows take the new hash of a re-saved file only when its recorded hash is the last read's (CAD-RESYNC-REAR) and compare.json shows the same shape."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402

TASK, NAME, SET = "CAD-RESYNC-BAR", "2027-01-02_resyncbar", "px2_2027-01-02"
REC = NAME
PEND = ROOT / f"data/cad_sync/pending/{NAME}.json"
WHY = {"TENS-BAR-CAD": ["Tensioner"], "STOP-LIP-CAD": ["StopBlock98A"]}
MEANT = {p for v in WHY.values() for p in v}
CMP = json.loads((ROOT / f"docs/cad/{TASK}/compare.json").read_text(encoding="utf-8"))
base = lambda k: k.split("@")[0]  # noqa: E731
assert {base(k) for k in (*CMP["shape_changes"], *CMP["only_new"], *CMP["only_old"])} == MEANT


def accept():
    ref, reg, rec = cs.load_reference(), cs.load_registry(), cs.read_json(PEND)
    bad = {f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]}
    for k in sorted(k for k in bad if base(k) not in MEANT):
        for i in rec["parts"][k]["instances"]:
            m = CMP["moved"].get(i["name"], {"turn": 0, "largest_move_at_the_part_mm": 0})
            assert m["turn"] < 1e-5 and m["largest_move_at_the_part_mm"] < 0.01, (k, m)
    keys, by = {*rec["parts"], *ref["parts"]}, {p: t for t, v in WHY.items() for p in v}
    done = []
    for k in sorted(keys):                # by exact part, not by registry group: the guard named these
        if k in bad or base(k) in MEANT:
            if k not in rec["parts"]:
                del ref["parts"][k]
            else:
                ref["parts"][k] = dict(rec["parts"][k], source=f"{rec['date']} {rec['tag']} read, accepted by {TASK} (" + (by.get(base(k)) or "solver noise of the re-solved assembly") + ")")
            done.append(k)
    cs.write_json(cs.REFERENCE, ref)
    g = cs.guard(rec["parts"], ref, reg)
    print(len(done), "accepted;", g["verdict"], "| parts", len(ref["parts"]), len(rec["parts"]))
    assert g["verdict"] == "PASS" and set(ref["parts"]) == set(rec["parts"])
    print(cs.close_pending(PEND.with_name(NAME + ".pending.json"), TASK))
    cs.write_json(cs.RECORDS / f"{REC}.json", rec)


def derived():
    rec, old = cs.read_json(cs.RECORDS / f"{REC}.json"), cs.read_json(cs.RECORDS / "2027-01-01_wholebow_rear.json")
    assert cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())["verdict"] == "PASS"
    F, F0, DER, GEO = rec["cad_files"]["files"], old["cad_files"]["files"], ROOT / "data/cad_sync/derived.json", ROOT / "px2_twin/effort/geometry.json"
    d, now = json.loads(DER.read_text(encoding="utf-8")), dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    rows, by = d["rows"], {r["derived"]: r for r in d["rows"]}
    H = f"hashed by the {TASK} cad_sync read (record {REC})"
    when = lambda c: dt.datetime.fromtimestamp(F[c]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M")  # noqa: E731
    shaped = {q["file"].replace("\\", "/") for k, q in rec["parts"].items() if base(k) in MEANT}
    used = {q["file"].replace("\\", "/") for q in rec["parts"].values()}
    fresh = {q["file"].replace("\\", "/") for k, q in rec["parts"].items() if k in CMP["only_new"]}
    src = lambda c, b: {"cad": c, "sha256": F[c]["sha256"], "mtime": when(c), "basis": b}  # noqa: E731

    def cads(o, whole):
        """a whole-bow file's sources: the parts that left go, the new ones come"""
        c = [s["cad"] for s in o["sources"]]
        return sorted({*(x for x in c if x.endswith(".SLDASM") or x in used), *fresh}) if whole else c

    def add(new, was, why, what, basis, whole=False):
        assert new not in by and (ROOT / new).exists(), new
        o = by[was]
        rows.append({"derived": new, "what": what, "task": TASK, "read_on": now, "readers": o["readers"], "sources": [src(c, basis) for c in cads(o, whole)]})
        o["superseded_by"] = f"{new} ({TASK}, 2027-01-02: {why})"

    add(f"data/meshes/{SET}", "data/meshes/px2_2027-01-01_rear", "the new cable bar and the stop block's lip; kept, nothing reads it as a build",
        f"the twin's 3D mesh set and FE part map (p2_sized, front page): Tensioner (TENS-BAR-CAD) and StopBlock98A (STOP-LIP-CAD) from the whole-bow read of 2027-01-02 09:19, the other parts' triangles as in px2_2027-01-01_rear (docs/cad/{TASK}/mesh_set.py)", H, whole=True)
    I = "docs/fe/inputs/Tensioner_{}.step"
    v = json.loads((ROOT / f"docs/cad/{TASK}/derived_files.json").read_text(encoding="utf-8"))["steps"]["Tensioner"]["volume_mm3_old_new"]
    add(I.format("2027-01-02"), I.format("2027-01-01"), "TENS-BAR-CAD's new bar; kept: input of committed FE results",
        f"Tensioner STEP copy exported read-only from the part saved in his CAD ({v[1]} mm3; {v[0]} before), part frame as the old copy", H + f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)")
    E = "docs/cad/CAD-STALE/trigger_zone_envelope_{}.json"
    add(E.format("2027-01-02"), E.format("2027-01-01_rear"), "the new bar's outline", by[E.format("2027-01-01_rear")]["what"], H + f"; silhouette from mesh set {SET}")
    r = by["data/cad_sync/reference.json"]
    r["sources"] = [src(s["cad"], H + "; guard PASS against the reference after the accepts") for s in [{"cad": c} for c in cads(r, True)]]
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
        s["restamped"] = f"2027-01-02 {TASK}: saved again, same shape (docs/cad/{TASK}/compare.json); hash before {h[:12]}"
        s["sha256"] = F[c]["sha256"]
        if "mtime" in s:
            s["mtime"] = when(c)
        n += 1
    g["note"] = g["note"].replace("as read 2027-01-01 21:15", "as read 2027-01-02 09:19")
    for p, x in ((DER, d), (GEO, g)):
        p.write_text(json.dumps(x, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(n, "sources restamped; left:", left)


def latch():
    """The latch export cut again from the new set (build_latch_export.py): only the stop block changed, by its lip."""
    rec, DER = cs.read_json(cs.RECORDS / f"{REC}.json"), ROOT / "data/cad_sync/derived.json"
    d, F, new = json.loads(DER.read_text(encoding="utf-8")), rec["cad_files"]["files"], "data/latch_export/latch_2027-01-02"
    by = {r["derived"]: r for r in d["rows"]}
    assert new not in by and (ROOT / new / "px2.glb").exists()
    o = by["data/latch_export/latch_2027-01-01_rear"]
    row = {k: v for k, v in o.items() if k not in ("sources", "superseded_by")} | {"derived": new, "task": TASK, "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M")}
    row["sources"] = [{"cad": s["cad"], "sha256": F[s["cad"]]["sha256"], "mtime": dt.datetime.fromtimestamp(F[s["cad"]]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                       "why": s.get("why", ""), "basis": f"hashed by the {TASK} cad_sync read (record {REC})"} for s in o["sources"]]
    d["rows"].append(row)
    o.pop("governing")      # goes with its reader (cad_contact.MESH_SET), as at the two earlier exports
    o["superseded_by"] = f"{new} ({TASK}, 2027-01-02: the stop block's lip)"
    DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"accept": accept, "derived": derived, "latch": latch}[sys.argv[1]]()
