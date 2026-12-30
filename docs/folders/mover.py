"""Moves the rows of actions.json, one file at a time, with a log that can put everything back.

    python docs/folders/mover.py check  A09 A11 ...   compare with the size and count in the plan, change nothing
    python docs/folders/mover.py go     A09 ...       move (refuses a row that differs from the plan, --changed-ok "why" to accept)
    python docs/folders/mover.py verify [A09 ...]     every moved file: gone from the old place, hash right in the new one
    python docs/folders/mover.py back   A09           put a row back (also logged)
    python docs/folders/mover.py list                 rows, files, bytes, GB freed

Per file: log "start", copy (or rename on the same disk), hash source and result, compare, check that the source did not
change meanwhile, log "copied", remove the source by its one full path, log "done". Folders are only removed when empty
(os.rmdir). Links and junctions are refused, never followed. Nothing is ever overwritten.
The log (paths, sizes, SHA-256) stays out of the repository: LOG below, with a copy on C: (LOG_COPY).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOTS = {"PX2": "C:/Users/gabri/OneDrive/PX2", "PX2work": "C:/PX2work"}
ARCHIVE = "D:/PX2_archive/2026-12_cleanup"
LOG = ARCHIVE + "/moves.jsonl"
LOG_COPY = "C:/PX2work/_archive/2026-12_cleanup_moves.jsonl"
CHUNK = 1 << 20
KEEP_FOR_GOOD = ("unsaved_2026-12-03", "dirty_copies_20261205_2128")      # CAD that was open and unsaved: never moved
PROFILE = re.compile(r"px2[a-z0-9]*_[a-z0-9_]{8}")                        # as in run2/coord/clean_profiles.py
# Copies of the program that were live when the plan was made and are merged now: not in actions.json.
EXTRA = [{"id": "X1", "from": ["PX2work/wt2/" + n for n in ("coord_motion", "hand_CAM-FACTOR-TEST", "hand_PARTS-RING",
                                                           "hand_POST-SWING", "hand_RISER-CORNER-CAD", "hand_TENSIONER-EDGE-CAD")],
          "to": ARCHIVE + "/PX2work/wt2/", "files": 0, "bytes": 0}]
ONLINE_ONLY = 0x1000 | 0x400000                    # offline, recall on data access (0x40000 alone only means extended attributes)


def real(p: str) -> str:
    """Plan path ("PX2/STEP") to full path."""
    top, _, rest = p.partition("/")
    return p if ":" in top else ROOTS[top] + ("/" + rest if rest else "")


def lp(p: str) -> str:
    """Long-path form, so names over 260 characters work."""
    return "\\\\?\\" + os.path.abspath(p).replace("/", "\\")


def sha(p: str) -> str:
    h = hashlib.sha256()
    with open(lp(p), "rb") as f:
        while b := f.read(CHUNK):
            h.update(b)
    return h.hexdigest()


def is_link(p: str) -> bool:
    return os.path.islink(lp(p)) or os.path.isjunction(lp(p))


def walk(top: str) -> tuple[list[str], list[str], list[str]]:
    """(files, folders, links) under top, top included as a folder. Links are listed, not entered."""
    files, dirs, links = [], [top], []
    stack = [top]
    while stack:
        d = stack.pop()
        with os.scandir(lp(d)) as it:
            for e in it:
                p = d + "/" + e.name
                if e.is_symlink() or e.is_junction():
                    links.append(p)
                elif e.is_dir(follow_symlinks=False):
                    dirs.append(p)
                    stack.append(p)
                else:
                    files.append(p)
    return files, dirs, links


def entries(row: dict) -> list[tuple[str, str]]:
    """(source, destination) of each entry of a row: a file or a whole folder."""
    rid, to = row["id"], real(row["to"]).rstrip("/")
    src = row["from"] if isinstance(row["from"], list) else [row["from"]]
    src = [real(s) for s in src]
    bk = ROOTS["PX2"] + "/_backups"
    if rid == "A13":                                # the .fp files of the zips that move
        rows = {a["id"]: a for a in plan()["actions"]}
        zips = [real(z) for r in ("A11", "A12") for z in rows[r]["from"]]
        src = [z + ".fp" for z in zips]
    elif rid == "A14":
        src = [bk + "/" + n for n in sorted(os.listdir(bk)) if n.startswith("SHOPPING_LIST") and n.endswith(".xlsx")]
    elif rid == "A21":
        top = src[0]
        keep = {"STYLE.md", "Instagram picks", "Night picks 25 Dec", "Prototype vs CAD", "To post", "Older rounds"}
        src = [top + "/" + n for n in sorted(os.listdir(top)) if n not in keep]
    elif rid == "A61":
        src = [src[0] + "/" + n for n in sorted(os.listdir(src[0])) if n.startswith("cad_backup_") and n.endswith(".zip")]
    elif rid in ("A34", "A44", "A45", "A46", "A47", "A48", "A49", "A59"):      # the contents of the folder
        if not os.path.isdir(src[0]):
            return []
        src = [src[0] + "/" + n for n in sorted(os.listdir(src[0])) if n not in KEEP_FOR_GOOD]
    elif rid in ("A38", "A39", "A40"):              # inside each tree's scratch: test profiles, twin builds, the rest
        out = []
        for tree in src:
            sc = tree + "/scratch"
            for n in sorted(os.listdir(sc)) if os.path.isdir(sc) else []:
                kind = "A39" if n == "twin_cache" else "A38" if PROFILE.fullmatch(n) else "A40"
                if kind == rid:
                    out.append((sc + "/" + n, f"{ARCHIVE}/PX2work/wt2/{os.path.basename(tree)}/scratch/{n}"))
        return out
    elif rid in ("A23", "A24", "A28"):              # the folder takes the new name
        return [(src[0], to)] if os.path.exists(src[0]) else []
    return [(s, to + "/" + os.path.basename(s)) for s in src if os.path.lexists(lp(s))]


def plan() -> dict:
    with open(HERE + "/actions.json", encoding="utf-8") as f:
        return json.load(f)


def size_up(ents: list[tuple[str, str]]) -> dict:
    n = b = 0
    links, online, newest = [], [], 0.0
    for s, _ in ents:
        if is_link(s):
            links.append(s)
            continue
        fs, _, ls = walk(s) if os.path.isdir(lp(s)) else ([s], [], [])
        links += ls
        for f in fs:
            st = os.stat(lp(f))
            n += 1
            b += st.st_size
            newest = max(newest, st.st_mtime)
            if st.st_file_attributes & ONLINE_ONLY:
                online.append(f)
    return {"files": n, "bytes": b, "links": links, "online_only": online,
            "newest": time.strftime("%m-%d %H:%M", time.localtime(newest)) if n else ""}


class Log:
    def __init__(self) -> None:
        os.makedirs(ARCHIVE, exist_ok=True)
        self.f = [open(p, "a", encoding="utf-8", newline="\n") for p in (LOG, LOG_COPY)]

    def __call__(self, **kw) -> None:
        kw = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), **kw}
        for f in self.f:
            f.write(json.dumps(kw, ensure_ascii=False) + "\n")
            f.flush()


def move_file(log: Log, rid: str, src: str, dst: str) -> int:
    s, d = lp(src), lp(dst)
    st = os.stat(s)
    if os.path.lexists(d):
        raise RuntimeError(f"already there: {dst}")
    os.makedirs(os.path.dirname(d), exist_ok=True)
    log(ev="start", row=rid, src=src, dst=dst, bytes=st.st_size, mtime=st.st_mtime)
    h = sha(src)
    same_disk = src[:2].lower() == dst[:2].lower()
    if not same_disk:
        shutil.copy2(s, d)
        if os.stat(d).st_size != st.st_size or sha(dst) != h:
            raise RuntimeError(f"hash differs after the copy, source kept: {src}")
    now = os.stat(s)
    if (now.st_size, now.st_mtime_ns) != (st.st_size, st.st_mtime_ns):
        raise RuntimeError(f"changed during the copy, source kept: {src}")
    log(ev="copied" if not same_disk else "rename", row=rid, src=src, dst=dst, sha256=h)
    if same_disk:
        os.rename(s, d)
        if sha(dst) != h:
            raise RuntimeError(f"hash differs after the rename: {dst}")
    else:
        if st.st_file_attributes & stat.FILE_ATTRIBUTE_READONLY:
            os.chmod(s, stat.S_IWRITE)
        os.remove(s)
    log(ev="done", row=rid, src=src, dst=dst, bytes=st.st_size, sha256=h)
    return st.st_size


def move_entry(log: Log, rid: str, src: str, dst: str) -> tuple[int, int]:
    if not os.path.isdir(lp(src)):
        return 1, move_file(log, rid, src, dst)
    files, dirs, links = walk(src)
    if links:
        raise RuntimeError(f"holds a link, skipped: {links[0]}")
    n = b = 0
    for d in dirs:
        os.makedirs(lp(dst + d[len(src):]), exist_ok=True)
    for f in files:
        b += move_file(log, rid, f, dst + f[len(src):])
        n += 1
    for d in sorted(dirs, key=len, reverse=True):   # deepest first; os.rmdir fails on anything not empty
        log(ev="rmdir", row=rid, src=d)
        if os.stat(lp(d)).st_file_attributes & stat.FILE_ATTRIBUTE_READONLY:
            os.chmod(lp(d), stat.S_IWRITE)
        os.rmdir(lp(d))
    return n, b


def done_rows() -> dict[str, dict]:
    """dst -> last "done" line, for files that are in their new place now."""
    out: dict[str, dict] = {}
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["ev"] == "done":
                    out[r["dst"]] = r
                elif r["ev"] == "back":
                    out.pop(r["dst"], None)
                elif r["ev"] == "edited" and r["dst"] in out:       # a moved note whose own path had to be corrected
                    out[r["dst"]]["sha256"] = r["sha256"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "go", "verify", "back", "list"])
    ap.add_argument("rows", nargs="*")
    ap.add_argument("--changed-ok", default="", help="why a row that differs from the plan may still go")
    ap.add_argument("--only", nargs="*", help="only these entry names of the row")
    ap.add_argument("--skip", nargs="*", default=[], help="leave these entry names of the row")
    ap.add_argument("--first", type=int, default=0, help="only the first N entries still there (small batches)")
    a = ap.parse_args()
    rows = {r["id"]: r for r in plan()["actions"] + EXTRA}
    bad = 0
    if a.cmd in ("check", "go"):
        for rid in a.rows:
            row = rows[rid]
            ents = entries(row)
            if a.only is not None:
                ents = [e for e in ents if os.path.basename(e[0]) in a.only]
            ents = [e for e in ents if os.path.basename(e[0]) not in a.skip]
            now = size_up(ents)
            moved = [r for r in done_rows().values() if r["row"] == rid]
            same = (now["files"] + len(moved), now["bytes"] + sum(r["bytes"] for r in moved)) == (row["files"], row["bytes"])
            print(f"{rid} {'as planned' if same else 'DIFFERS'}: now {now['files']} files {now['bytes']} B newest {now['newest']}, "
                  f"moved {len(moved)}, plan {row['files']} files {row['bytes']} B; links {now['links'][:3]}, "
                  f"online-only {len(now['online_only'])}", flush=True)
            if a.cmd == "check":
                continue
            if now["online_only"] or not (same or a.changed_ok):
                print("  not moved")
                bad += 1
                continue
            log = Log()
            if not same:
                log(ev="note", row=rid, why=a.changed_ok)
            for s, d in ents[:a.first or None]:
                try:
                    n, b = move_entry(log, rid, s, d)
                    print(f"  {n} files {b / 1e6:.1f} MB  {s}", flush=True)
                except (OSError, RuntimeError) as e:
                    log(ev="error", row=rid, src=s, dst=d, error=str(e))
                    print(f"  ERROR {s}: {e}", flush=True)
                    bad += 1
    elif a.cmd == "verify":
        n = b = 0
        for dst, r in done_rows().items():
            if a.rows and r["row"] not in a.rows:
                continue
            if os.path.lexists(lp(r["src"])) or not os.path.exists(lp(dst)) or sha(dst) != r["sha256"]:
                print("BAD", r["src"], "->", dst)
                bad += 1
            n += 1
            b += r["bytes"]
        print(f"checked {n} files, {b / 1e9:.2f} GB, bad {bad}")
    elif a.cmd == "back":
        log = Log()
        for dst, r in done_rows().items():
            if r["row"] not in a.rows:
                continue
            if sha(dst) != r["sha256"] or os.path.lexists(lp(r["src"])):
                print("left as it is (changed, or the old place is taken):", dst)
                bad += 1
                continue
            os.makedirs(os.path.dirname(lp(r["src"])), exist_ok=True)
            shutil.copy2(lp(dst), lp(r["src"]))
            if sha(r["src"]) != r["sha256"]:
                raise RuntimeError(f"hash differs after the copy back: {r['src']}")
            log(ev="back", row=r["row"], src=r["src"], dst=dst, sha256=r["sha256"])
            os.remove(lp(dst))
    else:
        tot: dict[str, list] = {}
        for r in done_rows().values():
            t = tot.setdefault(r["row"], [0, 0, 0])
            t[0] += 1
            t[1] += r["bytes"]
            t[2] += r["bytes"] if r["dst"][:2].lower() != "c:" else 0
        for k in sorted(tot):
            print(f"{k}: {tot[k][0]} files {tot[k][1]} B, off C: {tot[k][2] / 1e9:.2f} GB")
        print(f"all: {sum(t[0] for t in tot.values())} files, off C: {sum(t[2] for t in tot.values()) / 1e9:.2f} GB")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
