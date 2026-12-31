// FE-VIEW-SPEED: ms per draw (SwiftShader, 320 x 200) of the FE display meshes alone, in several triangle orders, and of the other parts
// Body of an async function run in the page ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0; returns its report.
const V=window.PX2V,S=V.S,fe=S.feStress,R=S.looks.renderer,wait=ms=>new Promise(r=>setTimeout(r,ms));
await wait(400); V.overlays.holdOff("fe_mesh");
const click=c=>document.querySelector(`#va-colour [data-colour="${c}"]`).click();
click("fe"); for(let k=0;k<1200&&Object.values(fe.state).some(s=>s.kind==="loading");k++)await wait(50);
const nS=S.payload.samples.length; for(let i=0;i<18;i++)V.setSample((i*4)%nS);
for(let k=0;k<600&&Object.values(fe.state).some(s=>s.kind==="loading");k++)await wait(50); await wait(4000);
R.setSize(320,200,false); const gl=R.getContext(),px=new Uint8Array(4),med=a=>+[...a].sort((x,y)=>x-y)[a.length>>1].toFixed(1);
const draw=()=>{const t0=performance.now();S.looks.syncOutlines(S.parts);R.render(S.looks.scene,V.camera);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);return performance.now()-t0;};
const parts=S.parts.filter(p=>p.mesh.material.userData?.feStress),dm=parts.filter(p=>p.mesh.material.defines.FE_MODE===13);
// paired: at each sample every variant is drawn in turn, 3 rounds, the least of 3 per (sample, variant)
const paired=(vs)=>{const names=Object.keys(vs),o={};for(const n of names)o[n]=[];for(let i=0;i<10;i++){const idx=((i+3)*4)%nS;const best={};for(let r=0;r<2;r++)for(const n of names){V.setSample(idx);const undo=vs[n]()||(()=>{});draw();const t=draw();undo();best[n]=Math.min(best[n]??1e9,t);}for(const n of names)o[n].push(best[n]);}
const out={};for(const n of names)out[n]=[med(o[n]),"still "+med(o[n].slice(0,5)),"moving "+med(o[n].slice(5))];return out;};
const THREE=await import("three");
const D=(f,n=25)=>{const a=[];for(let i=0;i<n;i++){const t0=performance.now();f();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);a.push(performance.now()-t0);}return med(a)+" min "+Math.min(...a).toFixed(1);};
V.setSample(40);S.looks.syncOutlines(S.parts);
const sc=S.looks.scene,cam=V.camera,out={};
const vis=[];sc.traverse(o=>{if((o.isMesh||o.isLine)&&o.visible)vis.push(o);});
const only=(set)=>vis.forEach(o=>o.visible=set.has(o));
out.whole=D(()=>R.render(sc,cam),12);
only(new Set());out.nothing=D(()=>R.render(sc,cam));
const ms=dm.map(p=>p.mesh);only(new Set(ms));
out.dm_on=D(()=>R.render(sc,cam));
const F=ms.map(m=>m.geometry.userData.feFaces);
ms.forEach(m=>m.geometry.userData.feFaces=null);out.dm_all=D(()=>R.render(sc,cam));
const keep=ms.map(m=>m.geometry),km=ms.map(m=>m.material);
const alt=(mk)=>{ms.forEach((m,i)=>{const g=keep[i],n=new THREE.BufferGeometry();for(const k in g.attributes)n.setAttribute(k,g.attributes[k]);n.boundingSphere=g.boundingSphere;n.setIndex(new THREE.BufferAttribute(mk(g.index.array),1));m.geometry=n;});const r=D(()=>R.render(sc,cam));ms.forEach((m,i)=>m.geometry=keep[i]);return r;};
out.degenerate=alt(a=>new a.constructor(a.length));
out.onetri=alt(a=>{const b=new a.constructor(a.length);for(let i=0;i<b.length;i++)b[i]=a[i%3];return b;});
out.shuffled=alt(a=>{const n=a.length/3,b=new a.constructor(a.length);for(let t=0;t<n;t++){const s=(t*7919)%n;for(let j=0;j<3;j++)b[3*t+j]=a[3*s+j];}return b;});
const basic=new THREE.MeshBasicMaterial({side:THREE.FrontSide});ms.forEach(m=>m.material=basic);out.basic=D(()=>R.render(sc,cam));
const std=new THREE.MeshStandardMaterial({side:THREE.FrontSide,flatShading:true});ms.forEach(m=>m.material=std);out.std_flat_front=D(()=>R.render(sc,cam));
ms.forEach((m,i)=>m.material=km[i]);
const others=parts.filter(p=>!dm.includes(p)).map(p=>p.mesh);only(new Set(others));out.other_fe=D(()=>R.render(sc,cam));
const sv=others.map(m=>m.material);others.forEach(m=>m.material=fe.savedMats.get(parts.find(p=>p.mesh===m).node));out.other_plain=D(()=>R.render(sc,cam));others.forEach((m,i)=>m.material=sv[i]);
only(new Set(vis.filter(o=>o.isLine)));out.lines=D(()=>R.render(sc,cam));
only(new Set(vis.filter(o=>o.isMesh&&!ms.includes(o)&&!others.includes(o))));out.rest_meshes=D(()=>R.render(sc,cam));
vis.forEach(o=>o.visible=true);return out;
