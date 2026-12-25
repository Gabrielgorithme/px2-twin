"""Stills and motions of option 3 with the shared renderer (docs/handles/fold/render.py): same cameras, light and names.
Added here only: a red paint for the lock mark, and the cutaway motion (left half and left scale taken off).

  python docs/handles/fold/option3/pictures.py [--only rear34_down,...] [--no-gif] [--cut]
"""
import argparse
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render as R  # noqa: E402
from PIL import Image  # noqa: E402

R.PAGE = R.PAGE.replace("if (k === 'hand')", "if (k === 'red') a = {hex:'#d3201f', metalness:0, roughness:0.6};\n  if (k === 'hand')", 1)
OUT = HERE / "pictures"
RIDE = 0.87                         # how far the bar is still drawn while it slides on the hub (5.55 of 6.5 mm, plus 0.1)
LOCK = {"target": [-303, 0, -30], "dir": [-0.10, 1.0, 0.10], "dist": 420, "fov": 24}
LOCK2 = {"target": [-352, 0, -8], "dir": [-0.10, 1.0, 0.10], "dist": 420, "fov": 24}


def mix(a, b, k):
    return {q: ([u + (v - u) * k for u, v in zip(a[q], b[q])] if isinstance(a[q], list) else a[q] + (b[q] - a[q]) * k) for q in a}


def cutaway():
    """cut_down.png, cut_folded.png and lock_motion.gif: what the lock does inside."""
    d = json.loads((HERE / "cutaway.json").read_text(encoding="utf-8"))
    for p in d["parts"]:                                       # lock in red, wheel and pin darker: a drawing colour, not the material
        p["material"] = {"bar": "red", "arm": "red", "ledge": "red", "cover": "toolsteel"}.get(p["node"], p["material"])
    whole = R.I.bow()
    R.I.bow = lambda: {n: m for n, m in whole.items() if m.bounds.mean(axis=0)[1] < 26}      # the left limbs would hide it
    try:
        R.scene(d, HERE)
    finally:
        R.I.bow = lambda: whole
    port = R.free_port()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=str(R.ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{port}/scratch/handle_fold/scene/index.html"
        R.wait_http(url)
        exe = next(b for b in R.BROWSERS if Path(b).exists())
        with R.Headless(exe, R.W, R.H, ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"], R.QUIET_FLAGS, tag="px2o3_") as hb:
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.call("Emulation.setDeviceMetricsOverride", width=R.W, height=R.H, deviceScaleFactor=1, mobile=False)
            c.keep_visible()
            c.goto(url)
            c.wait("document.body && document.body.dataset.ready === '1'", 300)

            def snap(**st):
                c.js(f"window.shot({json.dumps(st)})")
                c.shot(R.SCN / "_shot.png")
                return Image.open(R.SCN / "_shot.png").convert("RGB")

            for n, cam, f in (("cut_down", LOCK, 0), ("cut_folded", LOCK2, 1)):
                snap(cam=cam, fold=f).quantize(200, method=Image.Quantize.MEDIANCUT).save(OUT / f"{n}.png", optimize=True)
            up = [dict(fold=i / 14, release=RIDE) for i in range(15)]
            seq = [dict()] * 4 + [dict(release=k / 5) for k in range(1, 6)] + up
            seq += [dict(fold=1, release=RIDE * (1 - k / 3)) for k in range(1, 4)] + [dict(fold=1)] * 8
            seq += [dict(fold=1, release=k / 5) for k in range(1, 6)] + up[::-1] + [dict(release=RIDE * (1 - k / 3)) for k in range(1, 4)] + [dict()] * 4
            fr = [snap(cam=mix(LOCK, LOCK2, s.get("fold", 0)), **s).resize((800, 600), Image.LANCZOS) for s in seq]
            pal = fr[len(fr) // 3].quantize(96)
            q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
            q[0].save(OUT / "lock_motion.gif", save_all=True, append_images=q[1:], duration=110, loop=0, optimize=True, disposal=1)
            print("cutaway", flush=True)
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--cut", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.cut:
        cutaway()
    else:
        R.render(HERE / "design.json", OUT, a.only.split(",") if a.only else None, not a.no_gif)
