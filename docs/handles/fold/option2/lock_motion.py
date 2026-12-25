"""HANDLE-DESIGN-2: the lock at work. The left bone, wood and pad are taken off so the bolt shows; same scene, light and
materials as render.py. -> pictures/lock.gif (close-up above, whole handle below), pictures/lock_cutaway.png
Run after solids.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/lock_motion.py
"""
import functools
import http.server
import json
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from shape import HERE
import render as R

OUT = HERE / "pictures"
OFF = ("bone left", "wood left", "pad left", "clamp screw 1", "clamp screw 2", "clamp screw 3", "mark left", "stop screw left", "core")
CLOSE = {"target": [-312, 0, -30], "dir": [-0.12, 1, 0.05], "dist": 420, "fov": 15}
CLOSE2 = {"target": [-356, 0, -8], "dir": [-0.12, 1, 0.05], "dist": 420, "fov": 15}
WIDE = {"target": [-335, 0, -15], "dir": [-0.35, 1, 0.12], "dist": 760, "fov": 24}
ease = lambda t: t * t * (3 - 2 * t)


def frames():
    """(word, state, how far the close-up camera has gone over to the folded side)"""
    f = [("Locked", {}, 0)] * 6
    f += [("Push the stud", {"release": ease(i / 6)}, 0) for i in range(1, 7)]
    f += [("Swing", {"release": 1 if i < 3 else 0.95, "fold": ease(i / 14)}, ease(i / 14)) for i in range(1, 15)]
    f += [("Click", {"release": 0.95 * (1 - i / 3), "fold": 1}, 1) for i in range(1, 4)] + [("Locked", {"fold": 1}, 1)] * 5
    cad, stop = R.I.ARM_CAD_DEG, R.I.ARM_STOP_DEG
    f += [("Cock", {"fold": 1, "arm": cad + (stop - cad) * ease(i / 8)}, 1) for i in range(1, 9)] + [("Cock", {"fold": 1, "arm": stop + (cad - stop) * ease(i / 6)}, 1) for i in range(1, 7)]
    f += [("Push the stud", {"fold": 1, "release": ease(i / 5)}, 1) for i in range(1, 6)]
    f += [("Swing", {"release": 0.95, "fold": 1 - ease(i / 12)}, 1 - ease(i / 12)) for i in range(1, 13)]
    return f + [("Click", {"release": 0.95 * (1 - i / 3)}, 0) for i in range(1, 4)]


def main():
    d = json.loads((HERE / "design.json").read_text(encoding="utf-8"))
    d["parts"] = [p for p in d["parts"] if p["node"] not in OFF]
    for p in d["parts"]:
        if p["node"] == "bolt":
            p["material"] = "iglidur"                    # yellow, so that the moving part stands out
    R.scene(d, HERE)
    port = R.free_port()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=str(R.ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
    try:
        url = f"http://127.0.0.1:{port}/scratch/handle_fold/scene/index.html"
        R.wait_http(url)
        exe = next(b for b in R.BROWSERS if Path(b).exists())
        with R.Headless(exe, R.W, R.H, ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"], R.QUIET_FLAGS, tag="px2hf_") as hb:
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.call("Emulation.setDeviceMetricsOverride", width=R.W, height=R.H, deviceScaleFactor=1, mobile=False)
            c.keep_visible()
            c.goto(url)
            c.wait("document.body && document.body.dataset.ready === '1'", 300)

            def snap(st):
                c.js(f"window.shot({json.dumps(st)})")
                c.shot(R.SCN / "_lock.png")
                return Image.open(R.SCN / "_lock.png").convert("RGB")

            fr = []
            for word, st, k in frames():
                cam = {**CLOSE, "target": [a + (b - a) * k for a, b in zip(CLOSE["target"], CLOSE2["target"])]}
                im = Image.new("RGB", (720, 1000), "#f4f5f6")
                im.paste(snap({**st, "cam": cam}).resize((720, 540), Image.LANCZOS), (0, 0))
                im.paste(snap({**st, "cam": WIDE}).resize((720, 540), Image.LANCZOS).crop((0, 40, 720, 500)), (0, 540))
                ImageDraw.Draw(im).text((22, 14), word, font=font, fill="#20242a")
                fr.append(im)
            OUT.mkdir(exist_ok=True)
            pair = Image.new("RGB", (1440, 540), "#f4f5f6")
            pair.paste(fr[0].crop((0, 0, 720, 540)), (0, 0))
            pair.paste(fr[31].crop((0, 0, 720, 540)), (720, 0))
            pair.save(OUT / "lock_cutaway.png", optimize=True)
            pal = fr[20].quantize(96)
            q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
            q[0].save(OUT / "lock.gif", save_all=True, append_images=q[1:], duration=110, loop=0, optimize=True, disposal=1)
            print("frames", len(fr))
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
