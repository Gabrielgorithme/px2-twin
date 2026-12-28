"""Does the pressed-in strip at the pin's end stop growing? Load, unload (the M5's clamp stays), load again, with yielding.
python -m docs.retainer_flat.cycle run KEY   takes the deck of a finished or queued `plastic=1` solve of run_post and adds the two steps (Winder)
python -m docs.retainer_flat.cycle read KEY  permanent strain after each step: largest, how deep and how long the strip is, the wall's lasting dent
python -m docs.retainer_flat.cycle read1 KEY  the same for the single load of a run_post `plastic=1` solve, straight from its cache folder (its waiting script may be gone)
Labels: simulated; the yield curve is assumed (276 MPa, 310 at 8 %)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from tools.fe import ccx
from tools.fe.case import settings

PIN, PR, FLOOR = (7.5, 2.0), 2.5, 6.6          # the loaded pin; where the hole's straight wall ends (4.6 deep, R0.5)


def folder(key: str) -> Path:
    return Path(settings()["cache"]) / f"{key}_cycle"


def write(key: str) -> tuple[Path, int]:
    src = next((Path(settings()["cache"]) / key).glob("*.inp"))
    L = src.read_text(encoding="ascii").split("\n")
    a = next(i for i, l in enumerate(L) if l.startswith("*STEP"))
    c = next(i for i, l in enumerate(L) if i > a and l.startswith("*CLOAD"))
    e = next(i for i, l in enumerate(L) if i > c and l.startswith("*"))
    z = next(i for i, l in enumerate(L) if i > e and l.startswith("*END STEP"))
    clamp = [l for l in L[c + 1:e] if l.split(",")[1].strip() == "3"]      # the push acts along n only, the clamp along z only
    if not clamp or len(clamp) == e - c - 1:
        raise SystemExit("push and clamp not found in the deck")

    def step(loads):
        return [*L[a:c], "*CLOAD, OP=NEW", *loads, *L[e:z + 1]]
    full = L[c + 1:e]
    d = folder(key)
    d.mkdir(exist_ok=True)
    out = d / "retflat_cycle.inp"
    out.write_text("\n".join([*L[:z + 1], *step(clamp), *step(full), ""]), encoding="ascii", newline="\n")
    return out, len(nodes_tets(out)[0])


def nodes_tets(inp: Path):
    X, T, B, mode, body = [], [], [], "", -1
    for l in inp.read_text(encoding="ascii").split("\n"):
        if l.startswith("*"):
            if l.startswith("*STEP"):
                break
            mode = "n" if l.strip() == "*NODE" or l.startswith("*NODE,") else "e" if l.startswith("*ELEMENT,") else ""
            body += mode == "e"
        elif mode == "n" and l:
            X.append([float(v) for v in l.split(",")[1:4]])
        elif mode == "e" and l:
            T.append([int(v) - 1 for v in l.strip(", ").split(",")[1:11]])
            B.append(body)
    return np.array(X), np.array(T), np.array(B)


def blocks(frd: Path, n: int) -> dict:
    """The last DISP and PEEQ block of each step: {step: {name: (n, comps)}}. Steps end at total time 1, 2, 3."""
    out, t, name = {}, 0.0, None
    for l in frd.open("rb"):
        if l.startswith(b"  100C"):
            t = float(l[12:24])
        elif l.startswith(b" -4"):
            name = l[3:].split()[0].decode()
            a = np.zeros((n, 6))
        elif l.startswith(b" -1") and name in ("DISP", "PE", "PEEQ"):
            v = [float(l[13 + 12 * k:25 + 12 * k]) for k in range((len(l.rstrip()) - 13) // 12)]
            a[int(l[3:13]) - 1, :len(v)] = v
        elif l.startswith(b" -3") and name in ("DISP", "PE", "PEEQ"):
            if abs(t - round(t)) < 1e-6:
                out.setdefault(round(t), {})["DISP" if name == "DISP" else "PEEQ"] = a
            name = None
    return out


def read(key: str, single: bool = False) -> None:
    d, job = (Path(settings()["cache"]) / key, "retflat_new") if single else (folder(key), "retflat_cycle")
    X, T, B = nodes_tets(d / f"{job}.inp")
    R = blocks(d / f"{job}.frd", len(X))
    post = np.unique(T[B == 0])
    r = np.hypot(X[:, 0] - PIN[0], X[:, 1] - PIN[1]) - PR
    near = post[(r[post] < 1.0) & (X[post, 2] < FLOOR + 0.6)]
    wall = near[(r[near] < 0.03) & (X[near, 1] > PIN[1] + 2.3) & (X[near, 2] < FLOOR)]
    ref = near[(r[near] > 0.7) & (X[near, 1] > PIN[1] + 2.3)]                 # metal behind the wall, moves with the flange
    for s, f in sorted(R.items()):
        pe = f["PEEQ"][:, 0]
        k = near[pe[near] > 1e-5]
        line = f"step {s}: largest permanent strain {pe[near].max():.2e} at {X[near[pe[near].argmax()]].round(2).tolist()}"
        if len(k):
            line += f"; strip {r[k].max():.2f} mm deep, z {X[k, 2].min():.2f} to {X[k, 2].max():.2f}, {np.ptp(X[k, 0]):.1f} mm wide"
        if s == 2:
            u = f["DISP"][:, 1]
            line += f"; unloaded, the wall stands back by at most {1000 * (u[wall] - u[ref].mean()).max():.1f} um"
        print(line, flush=True)


if __name__ == "__main__":
    cmd, k = sys.argv[1:3]
    if cmd == "run":
        inp, n = write(k)
        print(inp, n, flush=True)
        print(ccx.run_ccx(inp, "winder", 7200.0, {"n_nodes": n, "nonlinear": True, "expect_s": 3000.0 * (n / 7e4) ** 2, "peak_gb": 3.5 * n / 7e4}), flush=True)
    read(k, cmd == "read1")
