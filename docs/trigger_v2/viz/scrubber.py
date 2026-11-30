"""Self-contained interactive HTML: scrub one saved latch run frame by frame (slider, play/pause, arrow keys).
Parts (7075 / steel layers), string, carriage + closer, midarm (posed per frame here, in Python), contacts and force
arrows. No external files, no network.

    python docs/trigger_v2/viz/scrubber.py audit_out/review_runs/fine/v3_fine_mu0.15.json.gz audit_out/viz/scrubber.html
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene as S  # noqa: E402
import style as St  # noqa: E402
from load import load_run  # noqa: E402


def rnd(a, n=3):
    return np.round(np.asarray(a, float), n).tolist()


def build(run_path, out_html):
    r = load_run(run_path)
    lay = S.v3_layers()
    f = r.frames
    layers = {k: [rnd(q) for q in v] for k, v in lay.items() if not k.startswith("_")}
    shift = {p: (r.pivots[p] - lay["_pivots"][p]).tolist() for p in ("nut", "sear", "trigger")}
    car0 = S.carriage([0.0, 0.0])
    mid0 = S.midarm(-183.52)      # rings at a reference pose; each frame stores the rigid motion from it
    ref = S.midarm(-183.52)
    frames = []
    for i in range(len(f["phase"])):
        rp = f["rear_pin_B"][i]
        m = S.midarm(float(rp[0]))
        # rigid motion ref -> m from two points of the first ring
        a0, a1 = ref[0]["rings"][0][0], ref[0]["rings"][0][len(ref[0]["rings"][0]) // 2]
        b0, b1 = m[0]["rings"][0][0], m[0]["rings"][0][len(m[0]["rings"][0]) // 2]
        th = math.atan2(*(b1 - b0)[::-1]) - math.atan2(*(a1 - a0)[::-1])
        frames.append({
            "ph": str(f["phase"][i]), "t": round(float(f["t_mm"][i]), 3),
            "a": [round(float(f[f"{p}_deg"][i]), 4) for p in ("nut", "sear", "trigger")],
            "rp": rnd(rp), "s": rnd(f["string_B"][i]),
            "cn": None if np.isnan(f["contact_ns_B"][i][0]) else rnd(f["contact_ns_B"][i]),
            "nn": None if np.isnan(f["fn_ns_B"][i][0]) else rnd(f["fn_ns_B"][i], 4),
            "ct": None if np.isnan(f["contact_st_B"][i][0]) else rnd(f["contact_st_B"][i]),
            "nt": None if np.isnan(f["fn_st_B"][i][0]) else rnd(f["fn_st_B"][i], 4),
            "Nn": round(float(f["N_ns_N"][i]), 1), "Nt": round(float(f["N_st_N"][i]), 1), "F": round(float(f["F_trigger_N"][i]), 2),
            "m": [round(th, 6), rnd(a0), rnd(b0)],
        })
    data = {"layers": layers, "steel": list(S.STEEL_KEYS), "part_of": S.PART_OF,
            "pivots": {p: rnd(r.pivots[p]) for p in ("nut", "sear", "trigger")}, "shift": shift,
            "car": {k: rnd(v) for k, v in car0.items() if np.asarray(v).ndim == 2},
            "midarm": [[rnd(q) for q in s["rings"]] for s in mid0],
            "plate": [rnd(q) for v in S.statics().values() for q in v],
            "string_r": S.string_r(), "mu": r.mu, "summary": {k: r.summary[k] for k in ("break_deg", "pull_N", "neutral_deg")},
            "frames": frames, "colors": St.ACCENT, "bg": St.BG, "fg": St.FG, "dim": St.DIM}
    html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    Path(out_html).parent.mkdir(parents=True, exist_ok=True)
    Path(out_html).write_text(html, encoding="utf-8")
    return out_html


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PX2 trigger & latch v3 — cycle scrubber</title>
<style>
html,body{margin:0;background:#0b0e13;color:#e6e9ef;font:14px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:18px}
h1{font-size:20px;margin:0 0 2px}.sub{color:#7d8796;margin:0 0 10px}
canvas{width:100%;height:auto;display:block;background:#0b0e13;border:1px solid #1c222b;border-radius:6px}
.row{display:flex;gap:12px;align-items:center;margin:10px 0}
input[type=range]{flex:1;accent-color:#38c3b0}
button{background:#1c222b;color:#e6e9ef;border:1px solid #2b3440;border-radius:5px;padding:6px 12px;cursor:pointer;font:inherit}
.read{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#e6e9ef;white-space:pre}
.ph{color:#38c3b0;min-width:110px}.note{color:#7d8796;font-size:12px}
</style></head><body><main>
<h1>PX2 crossbow · trigger &amp; latch v3</h1>
<p class="sub">One latch cycle from the digital twin, Frame B side view, to scale. Drag the slider, or use ← → (shift = ×10), space to play.</p>
<canvas id="c" width="1800" height="1500"></canvas>
<div class="row"><button id="play">▶ play</button><input id="sl" type="range" min="0" value="0"><span class="ph" id="ph"></span></div>
<div class="read" id="rd"></div>
<p class="note">Steel (light): blade inserts, dowels, lock pin. Coloured: 7075-T6 bodies. Arrows: contact normal forces, 1 mm per 50 N.
Midarm posed from the lever linkage at each frame's rear-pin position. Data: one saved run of the twin (no extra simulation).</p>
</main><script>
const D=__DATA__;const cv=document.getElementById('c'),g=cv.getContext('2d');
const V={x0:-243,x1:-153,z0:-52,z1:37};const W=cv.width,H=cv.height,k=Math.min(W/(V.x1-V.x0),H/(V.z1-V.z0));
const ox=(W-k*(V.x1-V.x0))/2,oz=(H-k*(V.z1-V.z0))/2;
const X=x=>ox+(x-V.x0)*k,Z=z=>H-oz-(z-V.z0)*k;
function rot(p,c,deg){const a=-deg*Math.PI/180,cs=Math.cos(a),sn=Math.sin(a),dx=p[0]-c[0],dz=p[1]-c[1];return[c[0]+dx*cs-dz*sn,c[1]+dx*sn+dz*cs]}
function path(r,tf){g.beginPath();r.forEach((p,i)=>{const q=tf?tf(p):p;i?g.lineTo(X(q[0]),Z(q[1])):g.moveTo(X(q[0]),Z(q[1]))});g.closePath()}
function poly(r,fill,stroke,alpha,lw,tf){path(r,tf);if(fill){g.globalAlpha=alpha;g.fillStyle=fill;g.fill();g.globalAlpha=1}if(stroke){g.lineWidth=lw||1.2;g.strokeStyle=stroke;g.stroke()}}
function arrow(c,n,N,col){const L=N/50;const t=[c[0]+n[0]*L,c[1]+n[1]*L];g.strokeStyle=col;g.fillStyle=col;g.lineWidth=2.4;g.beginPath();g.moveTo(X(c[0]),Z(c[1]));g.lineTo(X(t[0]),Z(t[1]));g.stroke();
 const a=Math.atan2(-(t[1]-c[1]),t[0]-c[0]);g.beginPath();g.moveTo(X(t[0]),Z(t[1]));g.lineTo(X(t[0])-14*Math.cos(a-0.4),Z(t[1])-14*Math.sin(a-0.4));g.lineTo(X(t[0])-14*Math.cos(a+0.4),Z(t[1])-14*Math.sin(a+0.4));g.closePath();g.fill();
 g.font='bold 26px system-ui';g.fillText(N.toFixed(0)+' N',X(t[0])+10,Z(t[1])-6);g.beginPath();g.arc(X(c[0]),Z(c[1]),6,0,7);g.fill()}
const IDX={nut:0,sear:1,trigger:2};const CAP={approach:'cocking',rear_stop:'rear stop',pull_away:'latching',trigger_pull:'trigger pull',fire:'release'};
function draw(i){const f=D.frames[i];g.fillStyle=D.bg;g.fillRect(0,0,W,H);
 g.lineWidth=1.4;D.plate.forEach(r=>poly(r,null,'#3a4553',1,1.2));
 const [th,a0,b0]=f.m,cs=Math.cos(th),sn=Math.sin(th);const mt=p=>{const dx=p[0]-a0[0],dz=p[1]-a0[1];return[b0[0]+dx*cs-dz*sn,b0[1]+dx*sn+dz*cs]};
 D.midarm.forEach(s=>s.forEach(r=>poly(r,D.colors.midarm,'#5f8fbf',0.18,1,mt)));
 const ct=p=>[p[0]+f.rp[0],p[1]+f.rp[1]];poly(D.car.slider,D.colors.carriage,'#8593a6',0.35,1,ct);
 ['closer_bushing','rear_bushing'].forEach(k=>poly(D.car[k],'#3b4555','#aab6c6',0.9,1.4,ct));
 for(const [key,rings] of Object.entries(D.layers)){const part=D.part_of[key],pv=D.pivots[part],sh=D.shift[part],ang=f.a[IDX[part]];
  const tf=p=>rot([p[0]+sh[0],p[1]+sh[1]],pv,ang);const steel=D.steel.includes(key);
  rings.forEach(r=>poly(r,steel?D.colors.steel:D.colors[part],steel?'#ffffff':D.colors[part],steel?1:(key==='sear_cheek'?0.22:0.6),steel?0.8:1.4,tf))}
 for(const p of ['nut','sear','trigger']){const c=D.pivots[p];g.fillStyle=D.bg;g.strokeStyle=D.fg;g.lineWidth=1.2;g.beginPath();g.arc(X(c[0]),Z(c[1]),1.5*k,0,7);g.fill();g.stroke()}
 g.fillStyle=D.colors.string;g.beginPath();g.arc(X(f.s[0]),Z(f.s[1]),D.string_r*k,0,7);g.fill();
 if(f.cn&&f.Nn)arrow(f.cn,f.nn,f.Nn,D.fg);if(f.ct&&f.Nt)arrow(f.ct,f.nt,f.Nt,D.fg);
 g.strokeStyle=D.fg;g.lineWidth=4;const sx=X(V.x0+4),sz=Z(V.z0+4);g.beginPath();g.moveTo(sx,sz);g.lineTo(sx+10*k,sz);g.stroke();g.fillStyle=D.fg;g.font='24px system-ui';g.fillText('10 mm',sx+2*k,sz-14);
 document.getElementById('ph').textContent=CAP[f.ph]||f.ph;
 document.getElementById('rd').textContent=`frame ${String(i).padStart(3)} / ${D.frames.length-1}   μ ${D.mu}   nut ${f.a[0].toFixed(2)}°  sear ${f.a[1].toFixed(2)}°  trigger ${f.a[2].toFixed(3)}°\nnut–sear ${f.Nn.toFixed(0).padStart(4)} N   sear–trigger ${f.Nt.toFixed(0).padStart(4)} N   pull ${f.F.toFixed(1).padStart(5)} N   rear pin x ${f.rp[0].toFixed(2)}`}
const sl=document.getElementById('sl');sl.max=D.frames.length-1;sl.oninput=()=>draw(+sl.value);
let tm=null;const pb=document.getElementById('play');pb.onclick=()=>{if(tm){clearInterval(tm);tm=null;pb.textContent='▶ play';return}pb.textContent='❚❚ pause';tm=setInterval(()=>{sl.value=(+sl.value+1)%D.frames.length;draw(+sl.value)},40)};
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const d=(e.key==='ArrowRight'?1:-1)*(e.shiftKey?10:1);sl.value=Math.max(0,Math.min(+sl.max,+sl.value+d));draw(+sl.value);e.preventDefault()}if(e.key===' '){pb.click();e.preventDefault()}});
draw(0);
</script></body></html>"""


if __name__ == "__main__":
    p = build(sys.argv[1], sys.argv[2])
    print(p, Path(p).stat().st_size // 1024, "kB")
