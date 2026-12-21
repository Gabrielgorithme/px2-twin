"""CAD backup before a needs_sw dispatch, without duplicate zips (audit 12-21, a07 finding 6).

Run 3 made 146 zips (9.1 GB in OneDrive\\PX2\\_backups, all synced); 85 were byte-identical to another, because the
orchestrator zipped before every needs_sw dispatch (rework rounds, re-dispatches) even when the CAD had not changed.

`backup_cad(settings, tid, fingerprint)` zips as run2.py did (the `cad_backup_folders` plus the top-level SolidWorks
files of `cad_dir`), and writes the CAD fingerprint beside the zip (`<zip>.fp`, JSON). When the newest zip that has a
fingerprint file carries the current fingerprint, it writes nothing and returns that zip's path: the task's
`{CAD_BACKUP}` is then the existing backup of the same CAD state. It never deletes, moves or overwrites a zip (moving
old zips off OneDrive is Gabriel's call). Zips made before this change have no `.fp`, so the first backup after it is
always a real zip.

The fingerprint is run2.py's `cad_fingerprint(settings)` (path, size, mtime of every SolidWorks file in `cad_dir`,
`_backups` and `_archive` left out). It covers at least every file the zip holds, so a CAD change always gives a new
zip; `fingerprint(cad_dir)` below is the same function for use outside run2.py.

    python -I run2/coord/cad_backup.py status       # the current fingerprint and whether a backup would be reused
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import os
import sys
import zipfile

CAD_EXT = (".sldasm", ".sldprt", ".slddrw")


def fingerprint(cad_dir: str) -> str:
    """Same as run2.py cad_fingerprint: SHA-256 of (relative path, size, mtime_ns) of every SolidWorks file."""
    if not cad_dir or not os.path.isdir(cad_dir):
        return ""
    h = hashlib.sha256()
    for dp, ds, fs in os.walk(cad_dir):
        ds[:] = sorted(x for x in ds if not x.lower().startswith(("_backups", "_archive")) and not x.startswith("."))
        for fn in sorted(fs):
            if fn.lower().rsplit(".", 1)[-1].startswith("sld") and not fn.startswith("~$"):
                fp = os.path.join(dp, fn)
                try:
                    stt = os.stat(fp)
                except OSError:
                    continue
                h.update(f"{os.path.relpath(fp, cad_dir)}|{stt.st_size}|{stt.st_mtime_ns}\n".encode("utf-8"))
    return h.hexdigest()


def backup_dir(settings: dict) -> str:
    cad_dir = settings.get("cad_dir") or ""
    return settings.get("cad_backup_dir") or os.path.join(cad_dir, "_backups")


def last_backup(bdir: str) -> tuple[str, dict] | None:
    """The newest zip in bdir that has a readable `.fp` file, with that file's content."""
    best = None
    for fp in glob.glob(os.path.join(bdir, "*.zip.fp")):
        z = fp[:-3]
        try:
            info = json.loads(open(fp, encoding="utf-8").read())
            mt = os.path.getmtime(z)
            if os.path.getsize(z) <= 0:
                continue
        except (OSError, ValueError):
            continue
        if best is None or mt > best[0]:
            best = (mt, z, info)
    return (best[1], best[2]) if best else None


def reusable(bdir: str, fp: str) -> str:
    """Path of an existing zip of exactly this CAD state, or ""."""
    if not fp:
        return ""
    lb = last_backup(bdir)
    return lb[0] if lb and lb[1].get("fingerprint") == fp else ""


def _zip_name(bdir: str, tid: str) -> str:
    day = dt.date.today().isoformat()
    zpath = os.path.join(bdir, f"PX2_backup_{day}_{tid}_run2.zip")
    n = 2
    while os.path.exists(zpath) or os.path.exists(zpath + ".part"):   # never overwrite (rework rounds keep theirs)
        zpath = os.path.join(bdir, f"PX2_backup_{day}_{tid}_run2_round{n}.zip")
        n += 1
    return zpath


def backup_cad(settings: dict, tid: str, fp: str | None = None) -> tuple[bool, str, bool]:
    """(ok, zip path or error text, reused). `fp` is run2.py's cad_fingerprint(settings); computed here when None.
    ok with an empty path = no CAD folder configured (as before)."""
    cad_dir = settings.get("cad_dir") or ""
    if not cad_dir or not os.path.isdir(cad_dir):
        return True, "", False
    bdir = backup_dir(settings)
    os.makedirs(bdir, exist_ok=True)
    fp = fingerprint(cad_dir) if fp is None else fp
    old = reusable(bdir, fp)
    if old:
        return True, old, True
    zpath = _zip_name(bdir, tid)
    part = zpath + ".part"
    try:
        with zipfile.ZipFile(part, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for sub in settings.get("cad_backup_folders") or []:
                sp = os.path.join(cad_dir, sub)
                if os.path.isdir(sp):
                    for root, _, files in os.walk(sp):
                        for fn in files:
                            p = os.path.join(root, fn)
                            zf.write(p, os.path.relpath(p, cad_dir))
                elif os.path.isfile(sp):
                    zf.write(sp, sub)
            for fn in os.listdir(cad_dir):
                p = os.path.join(cad_dir, fn)
                if os.path.isfile(p) and fn.lower().endswith(CAD_EXT):
                    zf.write(p, fn)
        os.replace(part, zpath)
    except Exception as exc:                      # noqa: BLE001
        try:
            os.remove(part)                       # only the partial file this call created
        except OSError:
            pass
        return False, repr(exc), False
    after = fingerprint(cad_dir) if fp else ""
    if fp and after == fp:                        # the CAD did not change while it was zipped: the zip is that state
        with open(zpath + ".fp", "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"fingerprint": fp, "task": tid, "made": dt.datetime.now().isoformat(timespec="seconds")}, fh)
    return True, zpath, False


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] != ["status"]:
        print(__doc__)
        return 2
    here = os.path.dirname(os.path.abspath(__file__))
    q = json.load(open(os.path.join(here, "..", "QUEUE.json"), encoding="utf-8")).get("settings") or {}
    s = {"cad_dir": q.get("cad_dir") or os.environ.get("PX2_ONEDRIVE", ""), "cad_backup_dir": q.get("cad_backup_dir")}
    fp = fingerprint(s["cad_dir"])
    bdir = backup_dir(s)
    lb = last_backup(bdir) if os.path.isdir(bdir) else None
    print(json.dumps({"cad_dir": s["cad_dir"], "fingerprint": fp, "last_backup_with_fp": lb[0] if lb else None,
                      "would_reuse": bool(lb and lb[1].get("fingerprint") == fp)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
