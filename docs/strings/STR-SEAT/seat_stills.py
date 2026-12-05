"""STR-SEAT: stills of the primary string on its seat in the 3D twin (index.html, build p2_pick), plan view
zoomed on the carriage and the nut, at four cycle positions (plan view). Reuses the viewer checks' browser plumbing.

    python docs/strings/STR-SEAT/seat_stills.py --url http://127.0.0.1:8793

Each still also records the primary string tube's seat (PX2V.S.anim tubes, animate.js drawTube) and the sample's
seat channel (string_seat, string_seat_width_mm), written to seat_stills.json next to the pictures.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "px2_twin" / "web" / "3d" / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, wait_http  # noqa: E402

OUT = Path(__file__).resolve().parent
PLAN = "{getCenter:(v)=>v.set(-181,0,24),getSize:(v)=>v.set(16,30,6)}"
ISO = "{getCenter:(v)=>v.set(-183,0,22),getSize:(v)=>v.set(18,26,14)}"
SHOTS = [  # name, u, view, box
    ("seat_1_cocking_on_sliders_plan", 0.40, "top", PLAN),
    ("seat_2_near_full_draw_on_sliders_plan", 0.46, "top", PLAN),
    ("seat_3_handed_to_nut_plan", 0.533, "top", PLAN),
    ("seat_4_resting_on_nut_plan", 0.70, "top", PLAN),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8793")
    a = ap.parse_args(argv)
    W, H = 1400, 1000
    exe = next(b for b in BROWSERS if Path(b).exists())
    gpu = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]
    rec = []
    with Headless(exe, W, H, gpu, QUIET_FLAGS, tag="px2seat_") as hb:
        wait_http(f"{a.url}/web/3d/index.html")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
        c.keep_visible()
        c.goto(f"{a.url}/web/3d/index.html?build=p2_pick&look=engineering&view=top")
        c.wait("document.body && document.body.dataset.ready && window.PX2V && PX2V.ready", 400)
        # the view alone: floating cards and side panels hidden for the still (the readout strip stays)
        c.click_el("#btn-left")
        c.click_el("#btn-right")
        c.js("""(()=>{const st=document.createElement('style');st.textContent='#checks-panel,#hud,#load-card,#force-tip{display:none !important}';document.head.appendChild(st);window.dispatchEvent(new Event('resize'));return true})()""")
        time.sleep(1.5)
        for name, u, view, box in SHOTS:
            c.js(f"(PX2V.setU({u}), PX2V.setView('{view}', {box}), true)")
            time.sleep(1.5)
            c.js("PX2V.draw(), true")
            path = OUT / f"{name}.png"
            c.shot(path)
            info = c.js("""(()=>{const i=PX2V.sampleIndex();const s=PX2V.S.payload?.samples?.[i]||PX2V.S.cycle?.samples?.[i];
              const sc=(s&&s.scalars)||{};const tb=Object.values(PX2V.S.anim?.tubes||{}).find(t=>t.role==='string_primary');
              return {sample:i,u:PX2V.S.u,phase:s&&s.phase,segment:s&&s.segment,string_seat:sc.string_seat?.value??null,
                width_mm:sc.string_seat_width_mm?.value??null,string_force_N:sc.string_force_N?.value??null,
                tube_seat:tb?tb.seat:'no tube'}})()""")
            rec.append({"still": path.name, **info})
            print(json.dumps(rec[-1]))
    (OUT / "seat_stills.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
