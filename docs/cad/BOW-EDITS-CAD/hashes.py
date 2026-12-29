"""Which CAD files differ from the state before this task: python docs/cad/BOW-EDITS-CAD/hashes.py <root>      (hashes_before.txt, 265 files)"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731


def before():
    out = {}
    for ln in (HERE / "hashes_before.txt").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            h, n = ln.split(None, 1)
            out[n.lstrip("*").strip().removeprefix("./")] = h.lstrip("\\")
    return out


def changed(root):
    old, root = before(), Path(root)
    gone = [n for n in old if not (root / n).exists()]
    diff = {n: (old[n], sha(root / n)) for n in sorted(old) if n not in gone and sha(root / n) != old[n]}
    dirs = {n.split("/")[0] for n in old}
    new = sorted(p.relative_to(root).as_posix() for d in dirs for p in (root / d).rglob("*") if p.is_file() and p.relative_to(root).as_posix() not in old and "~$" not in p.name)
    return diff, new, gone


if __name__ == "__main__":
    d, n, g = changed(sys.argv[1])
    print(len(d), "changed:", *d, sep="\n  ")
    print("new:", n, "\ngone:", g)
