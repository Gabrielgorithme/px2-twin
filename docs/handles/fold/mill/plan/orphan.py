"""HANDLE-MILL-PLAN: finish a solve whose client ended: the same case, the mesh read back from its deck, Winder's finished .frd read instead of a new run -> fe.json. Refuses if the deck written again differs by more than 1e-4.
TREE is the worktree the solve was sent from: its path is part of the cache key, so its scratch/mill_plan must still be there. Run from any worktree's root: python docs/handles/fold/mill/plan/orphan.py <fe|links> <case> [--fine|--third]"""
import sys, hashlib
from pathlib import Path
sys.path[:0] = [str(Path.cwd())]
TREE = "C:/PX2work/wt2/w1"
from tools.fe import ccx, api
which = sys.argv.pop(1)
import importlib
import re, numpy as np
from tools.fe import mesh as MM
def from_deck(p):
    X, T, B, mode, b = [], [], [], None, 0
    for ln in open(p, encoding="ascii"):
        if ln[0] == "*":
            if ln.startswith("*NODE, NSET=NALL"): mode = "X"
            elif ln.startswith("*ELEMENT"): mode, b = "T", int(re.search(r"ELSET=B(\d+)", ln)[1])
            else:
                if mode == "T": break
                mode = None
        elif mode == "X": X.append([float(q) for q in ln.split(",")[1:]])
        elif mode == "T": T.append([int(q) for q in ln.split(",")]); B.append(b)
    T = np.array(T); o = np.argsort(T[:, 0])
    assert (T[o, 0] == np.arange(1, len(T)+1)).all()
    return MM.finish(np.array(X), (T[o, 1:] - 1).astype(np.int32), np.array(B)[o])
def differ(a, b):
    """nodal loads compared node by node (a load of 1e-17 N may be written in one and left out in the other), the rest line by line"""
    cut = lambda t: (t[:t.index(b"*CLOAD")] + t[t.index(b"*NODE FILE"):], {tuple(q.split(b",")[:2]): float(q.split(b",")[2]) for q in t[t.index(b"*CLOAD"):t.index(b"*NODE FILE")].split(b"\n") if q[:1].isdigit()})
    (a, la), (b, lb) = cut(a), cut(b)
    w = max(abs(la.get(k, 0) - lb.get(k, 0)) for k in {*la, *lb})
    print("loads: largest difference on a node", w, "N", flush=True)
    r = rest(a, b)
    return None if r is None else max(w, r)
def rest(a, b):
    """largest relative difference of any number, or None if the text differs otherwise"""
    A, C, w = a.split(b"\n"), b.split(b"\n"), 0.0
    if len(A) != len(C): return None
    for x, y in zip(A, C):
        if x != y:
            x, y = x.split(b","), y.split(b",")
            if len(x) != len(y): return None
            for p, q in zip(x, y):
                if p != q:
                    try: w = max(w, min(abs(float(p) - float(q)), abs(float(p) - float(q)) / max(abs(float(p)), 1e-12)))
                    except ValueError: return None
    return w
from tools.fe.case import normalise, settings
DECK = {}
def build(c, h, balls):
    d = settings()["cache"] / api.result_key(c); p = d / (c["name"] + ".inp")
    if not p.with_suffix(".frd").exists(): raise ccx.FEError(f"no .frd yet in {d}")
    print("mesh read from", p, flush=True)
    return from_deck(p), h
api.build_mesh = build
old = ccx.write_inp
def write(path, mesh, c):
    path = Path(path); data = path.read_bytes()
    try: r = old(path, mesh, c); new = path.read_bytes()
    finally: path.write_bytes(data)
    w = differ(data, new)
    print("deck written again: same bytes", data == new, "| largest difference of a number (the smaller of absolute and relative)", w, flush=True)
    if w is None or w > 1e-4: raise ccx.FEError("the deck differs")
    return r
ccx.write_inp = write
ccx.run_ccx = lambda inp, where, timeout_s, hint=None: dict(secs=float("nan"), mem_GB=float("nan"), where=where)
sys.path[:0]=[str(Path("docs/handles/fold/mill/rest").resolve())] if which=="links" else []
import types, os
f = Path("docs/handles/fold/mill/plan/"+which+".py").resolve()
src = f.read_text(encoding="utf-8")
if which=="links": src=src.replace('OUT = HERE.parents[4] / "scratch/mill_plan"','OUT = Path("' + TREE + '/scratch/mill_plan")')
else: src=src.replace('WORK = HERE.parents[4] / "scratch/mill_plan"','WORK = Path("' + TREE + '/scratch/mill_plan")')
assert TREE in src
sys.argv[0]=str(f)
import __main__; __main__.__file__=str(f)
exec(compile(src,str(f),"exec"), dict(__name__="__main__", __file__=str(f)))
