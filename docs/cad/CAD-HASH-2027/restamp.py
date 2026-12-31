"""Step 4: give the recorded CAD sources the hash of the files saved by SolidWorks 2027, one by one, only where the shape was shown equal.

A source of data/cad_sync/derived.json or a part of px2_twin/effort/geometry.json changes only if
  (a) its recorded hash is the one of the 30 December read,
  (b) the file on disk now is the one the 31 December read saw,
  (c) evidence.json (compare.py) says "same" for exactly these two files.
Everything else is refused and listed with its reason. Only the hash, the time and a `restamped` note change; FROZEN_CAD is not touched.

    python docs/cad/CAD-HASH-2027/restamp.py            # check only, writes nothing
    python docs/cad/CAD-HASH-2027/restamp.py --write
"""
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import cad_dir, sha256  # noqa: E402

DER, GEO = REPO / "data/cad_sync/derived.json", REPO / "px2_twin/effort/geometry.json"
REC = REPO / "data/cad_sync/records"
WHY = "2026-12-31 CAD-HASH-2027: saved by SolidWorks 2027, shape shown equal (docs/cad/CAD-HASH-2027/evidence.json); hash before "


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def verdict(src, f30, f31, disk, ev):
    """None when the source may take today's hash, else why not."""
    cad, h = src["cad"], src.get("sha256", "unknown")
    if h == "unknown":
        return "no hash was recorded at the read"
    if cad in f31 and h == f31[cad]["sha256"] == disk(cad):
        return "already the hash of today"
    if h != f30.get(cad, {}).get("sha256"):
        return "(a) read from an older or other file than the one of 30 December"
    if cad not in f31 or disk(cad) != f31[cad]["sha256"]:
        return "(b) the file on disk is not the one read on 31 December"
    e = ev.get(cad)
    if not e or e.get("same") is not True or e.get("differences") or e["sha256_before"] != h or e["sha256_today"] != f31[cad]["sha256"]:
        return "(c) shape not shown equal"
    return None


def main(argv, der_path=DER, geo_path=GEO, root=None, evidence=None):
    f30, f31 = (read(REC / n)["cad_files"]["files"] for n in ("2026-12-30_resyncriser.json", "2026-12-31_sw2027.json"))
    ev, root, cache = evidence or read(HERE / "evidence.json")["files"], root or cad_dir(), {}

    def disk(cad):
        if cad not in cache:
            cache[cad] = sha256(root / cad) if (root / cad).is_file() else None
        return cache[cad]

    der, geo = read(der_path), read(geo_path)
    todo = [("derived", r["derived"], s) for r in der["rows"] for s in r.get("sources", [])]
    todo += [("effort", k, s) for k, r in geo["rows"].items() for s in r["parts"]]
    n, refused = Counter(), []
    for table, row, s in todo:
        why = verdict(s, f30, f31, disk, ev)
        if why:
            refused.append(dict(table=table, row=row, cad=s["cad"], why=why))
            continue
        old, new = s["sha256"], f31[s["cad"]]
        s["sha256"] = new["sha256"]
        if "mtime" in s:
            s["mtime"] = dt.datetime.fromtimestamp(new["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M")
        s["restamped"] = WHY + old[:12]
        n[table] += 1
    write = "--write" in argv
    print(f"{'re-stamped' if write else 'would re-stamp'}: {dict(n)}; refused: {dict(Counter((r['table'], r['why']) for r in refused))}")
    if write and n:
        for p, d in ((der_path, der), (geo_path, geo)):
            Path(p).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        (HERE / "refused.json").write_text(json.dumps(refused, indent=1) + "\n", encoding="utf-8", newline="\n")
    return n, refused


def refusals():
    """The rule against made-up cases: only the untouched one may pass."""
    f30, f31 = {"a": dict(sha256="old")}, {"a": dict(sha256="new")}
    good = dict(same=True, differences=[], sha256_before="old", sha256_today="new")
    src, now = dict(cad="a", sha256="old"), lambda cad: "new"
    cases = {"all three hold": (src, now, {"a": good}), "recorded hash older": (dict(src, sha256="older"), now, {"a": good}),
             "no recorded hash": (dict(cad="a", sha256="unknown"), now, {"a": good}), "file saved since the read": (src, lambda cad: "newer", {"a": good}),
             "file gone": (src, lambda cad: None, {"a": good}), "no evidence": (src, now, {}), "evidence says different": (src, now, {"a": dict(good, same=False)}),
             "evidence lists a difference": (src, now, {"a": dict(good, differences=["x"])}),
             "evidence of another file": (src, now, {"a": dict(good, sha256_today="else")})}
    got = {k: verdict(s, f30, f31, d, e) for k, (s, d, e) in cases.items()}
    assert [k for k, v in got.items() if v is None] == ["all three hold"], got
    return got


if __name__ == "__main__":
    refusals()
    main(sys.argv[1:])
