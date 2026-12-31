// FE-VIEW-SPEED: every display mesh keeps its triangles and winding, and no triangle facing the camera is left out (60 cameras per mesh)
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
const T=await import("/web/3d/tri_order.js"),out=[];
for(const p of dm){const g=p.mesh.geometry,f=g.userData.feFaces,b=g.index.array,q=g.attributes.position.array,c0=g.boundingSphere.center,rad=g.boundingSphere.radius;
 const url=fe.state[p.node].summary.display_mesh.urls.lite,file=new (b.constructor)(await (await fetch(url)).arrayBuffer(),0,b.length);
 const canon=x=>{const h=[];for(let t=0;t<x.length;t+=3){const a=[x[t],x[t+1],x[t+2]],m=a.indexOf(Math.min(...a));h.push(a[m]*2**34+a[(m+1)%3]*2**17+a[(m+2)%3]);}return Float64Array.from(h).sort();};
 const A=canon(file),B=canon(b);let same=A.length===B.length;for(let i=0;i<A.length;i++)if(A[i]!==B[i]){same=false;break;}
 let bad=0,sk=0,N=60;for(let k=0;k<N;k++){const d=rad*(0.3+4*Math.random()),v=new (c0.constructor)(Math.random()-.5,Math.random()-.5,Math.random()-.5).setLength(d).add(c0);
  const [s,n]=T.faceRange(f,b.length,v.x,v.y,v.z,v.distanceTo(c0)+rad);sk+=(b.length-n)/b.length/N;
  for(let i=0;i<b.length;i+=3){if(i>=s&&i<s+n)continue;const P=b[i]*3,Q=b[i+1]*3,W=b[i+2]*3,ux=q[Q]-q[P],uy=q[Q+1]-q[P+1],uz=q[Q+2]-q[P+2],vx=q[W]-q[P],vy=q[W+1]-q[P+1],vz=q[W+2]-q[P+2];
   if((uy*vz-uz*vy)*(v.x-q[P])+(uz*vx-ux*vz)*(v.y-q[P+1])+(ux*vy-uy*vx)*(v.z-q[P+2])>0)bad++;}}
 out.push([p.node,"same triangles and winding as the file",same,"facing the camera but skipped",bad,"mean share skipped",sk.toFixed(3),"shadings/tri",T.acmr(b).toFixed(2)].join(" "));}
return out;
