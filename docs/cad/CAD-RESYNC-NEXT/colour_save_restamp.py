"""Colour save of 2026-12-23 00:37: name the current hash of the five re-saved assemblies as the source of the accepted read.

Only the hash, size and time fields change: the two rows of data/cad_sync/derived.json made from that read (reference.json,
the px2_2026-12-22 mesh set) and the record's cad_files (the values at the read are kept under "before_colour_save").
Evidence: colour_save_2026-12-23.json. It refuses when any CAD file differs from what that evidence was taken on.

    python docs/cad/CAD-RESYNC-NEXT/colour_save_restamp.py            # check only, writes nothing
    python docs/cad/CAD-RESYNC-NEXT/colour_save_restamp.py --write
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import sha256  # noqa: E402
from tools import cad_sync as cs  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

REC = REPO / "data/cad_sync/records/2026-12-22_resyncnext.json"
DER = REPO / "data/cad_sync/derived.json"
ROWS = ("data/cad_sync/reference.json", "data/meshes/px2_2026-12-22")
NOTE = ("; hash re-stamped 2026-12-23 after Gabriel's save of 00:37: parts byte-identical, mates and dimensions unchanged, Load solves to "
        "the same places but the free-rolling sear needles, stop block fault as before (docs/cad/CAD-RESYNC-NEXT/colour_save_2026-12-23.json)")


def main() -> int:
    ev = json.loads((Path(__file__).parent / "colour_save_2026-12-23.json").read_text(encoding="utf-8"))["cad_files"]["changed"]
    rec, der = cs.read_json(REC), cs.read_json(DER)
    files, now = rec["cad_files"]["files"], S.cad_file_list()
    if "before_colour_save" in rec["cad_files"]:
        print("already re-stamped")
        return 1
    h = {k: sha256(S.PX2_DIR / k) for k in now}
    bad = [k for k in set(files) | set(now) if h.get(k) != (ev[k]["now"] if k in ev else files.get(k, {}).get("sha256"))]
    if bad:
        print("REFUSED, the CAD is not the one the evidence was taken on:", sorted(bad))
        return 1
    n = 0
    for row in der["rows"]:
        if row["derived"] in ROWS:
            for s in row["sources"]:
                if s["cad"] in ev:
                    assert s["sha256"] == ev[s["cad"]]["read"], (row["derived"], s["cad"])
                    s.update(sha256=h[s["cad"]], mtime=dt.datetime.fromtimestamp(now[s["cad"]][1] / 1e9).strftime("%Y-%m-%d %H:%M"),
                             basis=s["basis"] + NOTE)
                    n += 1
    assert n == len(ROWS) * len(ev), n
    rec["cad_files"]["before_colour_save"] = {k: files[k] for k in ev}
    for k in ev:
        files[k] = dict(size=now[k][0], mtime_ns=now[k][1], sha256=h[k])
    print(f"{n} sources in {len(ROWS)} rows, {len(ev)} files in the record")
    if "--write" in sys.argv:
        cs.write_json(REC, rec)
        DER.write_text(json.dumps(der, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
