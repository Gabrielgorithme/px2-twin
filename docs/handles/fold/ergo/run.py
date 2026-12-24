"""HANDLE-ERGO: every case of the arm model -> cases.json. --more, --third, --fourth, --fifth: cases2 to 5.json. Up to 4 processes, about 0.2 GB each.
Here:      python docs/handles/fold/ergo/run.py [--only main]
On Winder: python -m tools.fe.pyjob docs/handles/fold/ergo/run.py --peak-gb 1 --code docs/handles --out docs/handles/fold/ergo/cases.json
"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import arms as A  # noqa: E402

UPRIGHT = ["level", "nose down"]
FREE = ["level", "nose down", "nose up", "on its side"]
ALL = FREE + ["hip, pushed against the body"]
THREE = ["level", "nose down", "hip, pushed against the body"]


def cases():
    c = []
    add = lambda group, **k: c.append(dict(group=group, **k))
    for post in ALL:
        for f in [60, 75, 90, 105, *range(110, 201, 5)]:
            add("main", fold=f, posture=post, thumb_free_end=1)
            if f % 10 == 0 or f < 110:
                add("main", fold=f, posture=post, thumb_free_end=-1)
            if f >= 110 and f % 10 == 0:
                for size in ("small", "large"):
                    add("size", fold=f, posture=post, size=size)
    for pitch in (-30, -15, 0, 15, 30, 45):
        for f in range(110, 201, 10):
            add("pitch", fold=f, pitch=pitch, posture="level")
    for post in THREE:
        for f in (155,):
            for k, vs in dict(pinx=(-30, -15, 15, 30), pinz=(-30, -15, 15, 30), lean=(-20, -10, 10, 20), tilt=(-20, -10, 10, 20), slide=(-15, 15), rake=(12, 24)).items():
                for v in vs:
                    add("change", fold=f, posture=post, **{k: v})
    for post in ALL:
        for hold in ("today", "bar"):           # the front of the bow is in more()
            add("other", hold=hold, posture=post)
    for post in THREE:
        for off in (0, 15, 30, 40, 50):
            for hold in ("today", "bar"):
                add("off", hold=hold, off=off, posture=post)
            for f in (120, 135, 150, 165, 180):
                add("off", fold=f, off=off, posture=post)
    for post in ("level", "nose down"):
        for f in (130, 150, 170, 190):
            for k, vs in dict(neutral=(62, 78), wrist=(5.8, 11.0), ok=(0.35, 0.7), stroke120=(1,), limit=(100, 135), comx=(-30, 30), nolever=(1,)).items():
                for v in vs:
                    add("flip", fold=f, posture=post, **{k: v})
    return c


def more():
    """Second batch: the holding hand alone, the lever arm alone, the forearm-turn limit, a lighter stroke, search noise."""
    c = []
    add = lambda group, **k: c.append(dict(group=group, **k))
    for post in ALL:
        add("nose", hold="nose", posture=post)
    for post in FREE:
        for lim in (80, 100):
            for k in (dict(hold="today"), dict(hold="bar"), dict(fold=130), dict(fold=150), dict(fold=170)):
                add("turn", posture=post, turn=lim, **k)
    for post in ("level", "nose down", "on its side"):
        for f in range(110, 191, 10):
            add("again", fold=f, posture=post, seeds=[2, 3, 4, 5])
        for k in (*[dict(fold=f) for f in range(110, 201, 10)], dict(hold="today"), dict(hold="bar")):
            add("holding hand alone", posture=post, nolever=1, **k)
        for k in (dict(fold=150), dict(hold="today")):
            add("lever arm alone", posture=post, nohold=1, **k)
            for sc in (0.7, 0.85):
                add("lighter", posture=post, scale=sc, **k)
    for k in (dict(fold=150), dict(hold="today")):
        add("hip wide", posture=ALL[-1], wide=1, **k)
    return c


def third():
    """Third batch, after the review: the bow rolled part way, and the wrist held to the green (all day) limits."""
    c = []
    for k in (*[dict(fold=f) for f in (130, 150, 165)], dict(hold="today")):
        for roll in ((-15, 15), (15, 45), (45, 75)):
            c.append(dict(group="roll", posture="level", roll=roll, **k))
        for post in ("level", "nose down", "on its side"):
            c.append(dict(group="green wrist", posture=post, green=1, **k))
    return c


def fourth():
    """Fourth batch: DGUV's own red limits for the forearm's turn, 40 deg palm down and 55 palm up, instead of 60 both ways."""
    return [dict(group="turn DGUV", posture=p, dguv=1, **k) for p in FREE
            for k in (*[dict(fold=f) for f in (130, 150, 165, 180)], dict(hold="today"))]


def fifth():
    """Fifth batch: the band's edges with those limits, finer steps and four starts each."""
    return [dict(group="band DGUV", posture=p, dguv=1, fold=f, seeds=[2, 3, 4, 5]) for p in UPRIGHT for f in range(130, 171, 5)]


def one(c):
    A.ANG.update(A.GREEN if "green" in c else dict(rad=15.0, uln=25.0, flex=45.0, ext=50.0))
    A.ANG["pron"] = A.ANG["sup"] = float(c.get("turn", 60))
    if "dguv" in c:
        A.ANG.update(pron=40.0, sup=55.0)
    A.NEUTRAL, A.MAX["rad"], A.MAX["uln"], A.SHARE_OK = c.get("neutral", 70.0), c.get("wrist", 8.0), 7.5, c.get("ok", 0.5)
    A.COM_DOWN = np.array([-228.1 + c.get("comx", 0), 0.0, 2.3])
    kw = {}
    if "off" in c:
        kw["off"] = c["off"]
    if "stroke120" in c:
        kw["scale"] = 119.0 / 88.4
    if "limit" in c:
        kw["limit"] = float(c["limit"])
    if "scale" in c:
        kw["scale"] = c["scale"]
    if "nohold" in c:
        kw["hold_free"] = True
    if "nolever" in c:
        kw["lever_free"] = True
    y = np.array([0.0, 1.0, 0.0])
    if c.get("hold") == "today":
        G, gs = A.LOOP, (y, -y)
    elif c.get("hold") == "bar":
        G, gs = A.handle(150)[0], (y, -y)
    elif c.get("hold") == "nose":                       # a hand under or round the front of the bow, clear of the lever
        G, gs = np.array([-60.0, 0.0, 10.0]), (np.array([1.0, 0, 0]), np.array([-1.0, 0, 0]))
    else:
        G, g = A.handle(c["fold"], rake=A.RAKE, pin=(c.get("pinx", 0), c.get("pinz", 0)), lean=c.get("lean", 0),
                        tilt=c.get("tilt", 0), slide=c.get("slide", 0))
        if "rake" in c:
            G, g = A.handle(c["fold"], rake=float(c["rake"]))
        gs = (g * c.get("thumb_free_end", 1),)
    b = None
    if "pitch" in c:
        b = list(A.POST["level"]["b"])
        b[4] = (c["pitch"] - 2, c["pitch"] + 2)
    if "roll" in c:
        b = [*A.POST["level"]["b"][:5], tuple(c["roll"])]
    if "wide" in c:
        b = [(-40, 400), (-340, -40), (-600, -250), *A.POST[c["posture"]]["b"][3:]]
    best = min((A.search(G, h, c.get("size", "median"), c["posture"], seed=s, bounds=b, **kw) for h in gs for s in c.get("seeds", (0, 1))),
               key=lambda r: r["cost"])
    best["hand_B"] = np.round(G, 1).tolist()
    return {**c, "r": best}


if __name__ == "__main__":
    batch = {"--more": (more, "cases2.json"), "--third": (third, "cases3.json"), "--fourth": (fourth, "cases4.json"),
             "--fifth": (fifth, "cases5.json")}
    make, name = next((v for k, v in batch.items() if k in sys.argv), (cases, "cases.json"))
    cs = make()
    if "--only" in sys.argv:
        g = sys.argv[sys.argv.index("--only") + 1].split(",")
        cs = [c for c in cs if c["group"] in g]
    if "--count" in sys.argv:
        print(len(cs))
        sys.exit()
    t, out = time.time(), []
    with Pool(4) as p:
        for i, r in enumerate(p.imap(one, cs, chunksize=2)):
            out.append(r)
            if i % 20 == 0:
                print(f"{i}/{len(cs)} {time.time() - t:.0f} s", flush=True)
    (A.HERE / name).write_text("[\n" + ",\n".join(json.dumps(r) for r in out) + "\n]\n", encoding="utf-8", newline="\n")
    print(f"done {len(out)} in {time.time() - t:.0f} s")
