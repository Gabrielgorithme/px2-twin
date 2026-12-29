"""CAD-RESYNC-BOW: moving-frame time, main against this branch in turn, and this branch with its six heaviest new parts hidden. measured, shared PC.
    python docs/cad/CAD-RESYNC-BOW/frame_time.py <turns>   (needs main at C:/PX2work/main)"""
import json,socket,subprocess,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(ROOT),str(ROOT/"px2_twin/web/3d/checks")]
from browser_flags import gpu_flags
from browser_life import Headless
from headless_dump import WARM_TIMEOUT_S,kill_tree,server_env,wait_build
from render_checks import BROWSERS,QUIET_FLAGS
trees={"old":Path("C:/PX2work/main"),"new":ROOT}
srv={};hb=None;out={}
S1="(on)=>{const T=['RearLimbHolder#1','RearLimbHolder#2','CableKnob#1','CableKnob#2','HandleBoneLeft#1','HandleBoneRight#1'];for(const n of T){const p=PX2V.S.byNode[n];if(p){p.mesh.visible=on;if(p.edges)p.edges.visible=on;}}}"
try:
    base={}
    for k,t in trees.items():
        with socket.socket() as s: s.bind(("127.0.0.1",0)); port=s.getsockname()[1]
        srv[k]=subprocess.Popen([sys.executable,"-B","-m","uvicorn","px2_twin.api.server:app","--host","127.0.0.1","--port",str(port)],cwd=str(t),env=server_env(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        base[k]=f"http://127.0.0.1:{port}"; wait_build(base[k],"p2_sized",WARM_TIMEOUT_S,srv[k])
    print("ready",flush=True)
    hb=Headless(next(b for b in BROWSERS if Path(b).exists()),1600,1000,gpu_flags("--no-proxy-server"),QUIET_FLAGS,tag="px2ft_")
    num=lambda v:v["frame"]["median_ms"] if isinstance(v,dict) else v
    R={"old":[],"new_all":[],"new_hidden":[]}
    for n in range(int(sys.argv[1])):
        for k in (("old","new") if n%2 else ("new","old")):
            c=hb.page()
            for m in ("Page.enable","Runtime.enable","Network.enable"): c.call(m)
            c.keep_visible(); c.goto(f"{base[k]}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready",900)
            c.js("PX2V.frameTime(20, true)")
            if k=="old": R["old"].append(float(np.median([num(c.js("PX2V.frameTime(60, true)")) for _ in range(3)])))
            else:
                a,h=[],[]
                for j in range(3):
                    c.js(f"({S1})(true)"); a.append(num(c.js("PX2V.frameTime(60, true)")))
                    c.js(f"({S1})(false)"); h.append(num(c.js("PX2V.frameTime(60, true)")))
                R["new_all"].append(float(np.median(a))); R["new_hidden"].append(float(np.median(h)))
                tri=c.js("PX2V.S.looks.renderer.info.render.triangles")
            c.call("Page.navigate",url="about:blank")
        print(n,{k:round(v[-1],2) for k,v in R.items()},"tri hidden",tri,flush=True)
finally:
    if hb: hb.close()
    for p in srv.values(): kill_tree(p)
for a,b in (("old","new_all"),("new_hidden","new_all")):
    q=np.array(R[b])/np.array(R[a]); bo=np.median(np.random.default_rng(0).choice(q,(4000,len(q))),axis=1)
    print(a,"->",b,"%+.1f %%"%(100*np.median(q)-100),np.round(100*np.percentile(bo,[2.5,97.5])-100,1),"slower",int((q>1).sum()),"of",len(q))
