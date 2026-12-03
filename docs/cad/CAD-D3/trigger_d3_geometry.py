"""CAD-D3: frame-B geometry of the trigger halves (finger groove, pad, release-block recess) and of the release block,
as true lines and arcs, from the TRIG-FIX generator, TRIG-CHK1 section 6.1 and TRIG-MFG section 5.1-5.2.

Inputs (read from SolidWorks before the edit): trigL_faces_before.json (planar faces of TriggerLeft, part mm),
trigL_sketches_before.json (Sketch1 / Sketch9 entities, full precision).
Output: trigger_d3_entities.json (every drawn entity in TriggerLeft model coordinates and frame B).
Frame: B = T + Rot(PHI) (x_m, -y_m), T = trigger pivot B(-215.89, 6.0), PHI from the CAD R26 centre (as-built pose,
see docs/cad/CAD-D3.md section 1). Run: python docs/cad/CAD-D3/trigger_d3_geometry.py
"""
import json, math, sys, pickle
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (ROOT, HERE, ROOT/'docs'/'cad'/'CAD-D', ROOT/'docs'/'trigger_chk2', ROOT/'docs'/'trigger_v3', ROOT/'docs'/'trigger_mfg'):
    sys.path.insert(0, str(p))

# ---------- 1. the CAD mid-plane outline (before the edit) ----------
import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import linemerge, polygonize, unary_union
F=json.load(open(HERE/'trigL_faces_before.json'))
def face_poly(z):
    E=[np.array(e['pts']) for l in F[z] if l['outer'] for e in l['edges']]
    chain=[E.pop(0)]
    while E:
        end=chain[-1][-1]
        d=[(min(np.linalg.norm(e[0]-end),np.linalg.norm(e[-1]-end)),i) for i,e in enumerate(E)]
        dm,i=min(d); e=E.pop(i)
        if np.linalg.norm(e[-1]-end)<np.linalg.norm(e[0]-end): e=e[::-1]
        assert dm<1e-3, dm
        chain.append(e)
    return Polygon(np.vstack(chain)).buffer(0)
y0=face_poly('-5.25')

# ---------- 2. TRIG-FIX generator re-run with the CAD lever at its as-built pose ----------
from shapely.geometry import Polygon, Point
from shapely import affinity
from px2_twin.sims.latch_contact import trigger_v3 as G
spec=json.load(open(ROOT/'docs'/'trigger_fix'/'trigfix_spec.json'))
T=np.array(spec['pivots_B']['trigger'])
PHI=1.5346
def toB_T(P,phi=PHI):
    c,s=np.cos(np.radians(phi)),np.sin(np.radians(phi))
    pts=np.array(P.exterior.coords); x,y=pts[:,0],-pts[:,1]
    return Polygon(np.c_[c*x-s*y+T[0], s*x+c*y+T[1]])
cadA=toB_T(y0)
store={}
orig=G._trigger
def wrap(p,L,cad,sb,use=None):
    rel=[list(np.array(q)-T) for q in np.array(cadA.exterior.coords)[:-1]] if store.get('useA') else cad
    trig,f=orig(p,L,rel,sb); store['blade']=L['_trig_blade']; store['trig']=trig; store['L']=L; return trig,f
G._trigger=wrap
store['useA']=False; G.generate(spec['parameters']); gen=store['trig']; bladeG=store['blade']
store['useA']=True; G.generate(spec['parameters']); trigA=store['trig']; bladeA=store['blade']
print('blade same', bladeG.symmetric_difference(bladeA).area)
specpoly=Polygon(np.array(spec['profiles_rel_B']['trigger'])+T)
print('gen vs spec', gen.symmetric_difference(specpoly).area, gen.exterior.hausdorff_distance(specpoly.exterior))
d=trigA.symmetric_difference(cadA)
for g in getattr(d,'geoms',[d]):
    if g.area>0.01: print('A vs CAD diff region area %.3f'%g.area, [round(v,2) for v in g.bounds], 'added' if trigA.contains(g.representative_point()) else 'removed')
REGEN={'trigA':trigA,'cadA':cadA,'blade':bladeA,'gen':gen,'L':{k:v for k,v in store['L'].items() if isinstance(v,(np.ndarray,float,int))}}

# ---------- 3. fit of the generated body (lines, 3-point arcs) ----------
import fit_profiles as FP, chk2v2_peel_block as PB
from shapely.geometry import box
from shapely.geometry.polygon import orient
from geom2d import *
import block_geom as BG
d=REGEN
trigA, blade = d['trigA'], d['blade']
body0 = trigA.difference(blade.buffer(1e-6)); body0=max(getattr(body0,'geoms',[body0]),key=lambda g:g.area)
body0 = Polygon(body0.exterior.coords)  # drop the bore hole
body0 = orient(body0, 1.0)  # ccw
P=np.array(body0.exterior.coords)[:-1]
segs=FP.fit(P)
STEP1={'segs':segs,'P':P,'body0':body0}

# ---------- 4. the drawn chains ----------
S1=STEP1; F=S1['segs']
SKF=json.load(open(HERE/'trigL_sketches_before.json'))
SK1=[q for q in SKF['Sketch1']['segs']]
T=np.array([-215.89,6.0])
# exact phi from the CAD R26 centre (Sketch1) and the as-built B centre (pivot -215.8867)
def findA(R): return [q for q in SK1 if q['t']=='A' and not q['c'] and abs(q['R']-R)<1e-6][0]
r26=findA(26.0); cadR5=findA(5.0)
mx,my=-r26['cen'][1], r26['cen'][0]     # model from sketch: (-y_s, x_s)
PHI=math.atan2(-23.4156-6.0, -190.9867+215.8867)-math.atan2(-my,mx)
COSP,SINP=math.cos(PHI),math.sin(PHI)
def m2B(x,y):
    X,Y=x,-y; return np.array([COSP*X-SINP*Y+T[0], SINP*X+COSP*Y+T[1]])
def B2m(p):
    q=np.asarray(p)-T; X=COSP*q[0]+SINP*q[1]; Y=-SINP*q[0]+COSP*q[1]; return np.array([X,-Y])
def sk2B(xs,ys): return m2B(-ys,xs)
def B2sk(p): m=B2m(p); return np.array([m[1],-m[0]])
print('PHI deg',math.degrees(PHI))
_d=REGEN['L']
_C=_d['C_st']; _dd=_d['d_t']; _t=np.array([-_dd[1],_dd[0]]); _t=_t if _t[1]>0 else -_t
_u=lambda ps: -_dd*math.cos(ps)+_t*math.sin(ps)
Cc=_C+_dd*6.0; ce=Cc+4.5*_u(0.88/6.0); spine0=ce+1.5*_u(math.pi/2); a_face=Cc+6.0*_u(-1.6/6.0)
back_hi=spine0+_dd*(2.0-np.dot(spine0-_C,_dd)); back_lo=a_face+_dd*(2.0-np.dot(a_face-_C,_dd))
EU=-_t; EV=-_dd
uv=lambda u,v: back_hi+u*EU+v*EV
to_uv=lambda p: np.array([(np.asarray(p)-back_hi)@EU,(np.asarray(p)-back_hi)@EV])
U_END=float(np.linalg.norm(back_lo-back_hi)); SP=float(np.linalg.norm(spine0-back_hi))
def fseg(i):   # fitted segment as exact line / 3-point arc on the fitted polygon
    s=F[i]
    if s['type']=='line': return Seg('line',s['start'],s['end'],tag=f'fit{i}')
    c,R=s['centre'],s['R']; a0=math.atan2(*(s['start']-c)[::-1]); sw=math.radians(s['sweep_deg'])
    m=c+R*np.array([math.cos(a0+sw/2),math.sin(a0+sw/2)])
    return arc3(s['start'],m,s['end'],tag=f'fit{i}')
def L(p0,p1,tag=''): return Seg('line',p0,p1,tag=tag)
def A(p0,p1,c,ccw,tag=''): return Seg('arc',p0,p1,c,ccw,tag)
def circ_pt(c,R,near):
    v=np.asarray(near)-c; return c+v/np.linalg.norm(v)*R
# --- exact CAD entities
cadR26c=sk2B(*r26['cen']); cadR5c=sk2B(*cadR5['cen'])
print('R26 centre B',cadR26c,'R5 centre',cadR5c)
# --- groove (TRIG-CHK1 6.1), shifted with the R26 centre
dG=cadR26c-np.array([-190.9867,-23.4156])
g=lambda x,z: np.array([x,z])+dG
lipLc,lipUc,scc=g(-217.3386,-26.2133),g(-217.2799,-20.1117),g(-214.0016,-23.1943)
tL=g(-216.8414,-26.1605); tU=g(-216.7838,-20.1740)
tLs=scc+(lipLc-scc)/np.linalg.norm(lipLc-scc)*4.0; tUs=scc+(lipUc-scc)/np.linalg.norm(lipUc-scc)*4.0
tL=circ_pt(cadR26c,26.0,tL); tU=circ_pt(cadR26c,26.0,tU)
# --- block frame primitives (uv -> B)
EUv,EVv=PB.EU,PB.EV
def lineUV(u0,v0,u1,v1,tag=''): return L(uv(u0,v0),uv(u1,v1),tag)
FLOOR=lineUV(0,0,U_END,0,'floor v=0')
FACEPL=lineUV(3.0,1.85,5.0,1.85,'7075 face plane v=1.85')
CHAMF=lineUV(U_END,1.60,U_END+0.25,1.85,'chamfer 45 from end wall v1.60')
ENDW=lineUV(U_END,0,U_END,1.6,'end wall u=U_END')
SPINE15=lineUV(0.15,1,0.15,0,'cheek: spine offset 0.15')
cRel=ce; cFace=Cc
print('U_END',U_END,'SP',SP,'ce uv',to_uv(ce),'Cc uv',to_uv(Cc))


# ================= FULL outline (Sketch1, both bands where 7075 is full 5.25) =================
R26low=A(None,tL,cadR26c,True,'CAD R26 (lower)')
lipL=A(tL,tLs,lipLc,False,'groove lip R0.5 (lower)')
scal=A(tLs,tUs,scc,True,'groove scallop R4.0')
lipU=A(tUs,tU,lipUc,False,'groove lip R0.5 (upper)')
for s in (lipL,scal,lipU):   # orientation from the fact that lips are convex, scallop concave in a ccw outline
    pass
H1,H2=np.array([-211.5,-10.9]),np.array([-208.0,-10.79])
dW0=np.array([0.0044,0.0723]); dW0/=np.linalg.norm(dW0)
W0=L(H1+dW0*3,H1,'web hull edge (near vertical)')
W1=L(H1,H2,'web hull bottom H1-H2')
dW2=np.array([0.8766,0.4813]); W2=L(H2,H2+dW2*12,'web cut line through H2')
pc=np.array([-195.798,-3.798]); dW3=np.array([0.817,0.577]); W3=L(pc-dW3*3,pc+dW3*3,'pad cut line')
P1=fseg(61); P1.tag='pad front edge'
P2=fseg(63); P2.tag='roller clearance R3.3 (front of the floor)'
B1=L(uv(1.5,0),uv(0.15,0),'cheek: floor line v=0')
B2=L(uv(0.15,0),uv(0.15,SP),'cheek: spine offset 0.15')
B3=A(uv(0.15,SP),None,cRel,None,'cheek: release arc offset R1.35')
B4=A(None,None,cFace,None,'cheek: face arc offset R5.85')
B5=L(uv(U_END,1.60),uv(U_END+0.25,1.85),'chamfer 45 deg (TRIG-MFG)')
B6=L(uv(U_END+0.25,1.85),uv(5.0,1.85),'7075 face plane v=1.85')
fit7_14=[fseg(i) for i in range(7,15)]
R5=A(None,None,cadR5c,True,'CAD R5 (trimmed)')
# --- fix the analytic pieces
# B3: R1.35 from spine-offset top, ccw/cw orientation: travel from spine top toward the face
def arc_dir(c,p0,p1,through):
    s=arc3(p0,through,p1); return s.ccw
r135=1.35; p_b3a=uv(0.15,SP)
# tangent point between R1.35 (centre cRel) and R5.85 (centre cFace): along cFace->cRel direction
uvec=(cRel-cFace)/np.linalg.norm(cRel-cFace); p_b34=cFace+uvec*5.85
assert abs(np.linalg.norm(p_b34-cRel)-1.35)<1e-6
mid=cRel+((p_b3a-cRel)/r135+(p_b34-cRel)/r135); mid=cRel+(mid-cRel)/np.linalg.norm(mid-cRel)*r135
B3=arc3(p_b3a,mid,p_b34,'cheek: release arc offset R1.35'); B3.c=cRel
X=intersect(Seg('arc',p_b34,p_b34,cFace,True,R=5.85),B5,uv(U_END+0.03,1.63))
mid=cFace+((p_b34+X)/2-cFace)/np.linalg.norm((p_b34+X)/2-cFace)*5.85
B4=arc3(p_b34,mid,X,'cheek: face arc offset R5.85'); B4.c=cFace
B5=L(X,uv(U_END+0.25,1.85),B5.tag)
print('X (chamfer meets cheek arc) uv',to_uv(X))
print('B3',B3,'\nB4',B4)


# ---- assemble FULL chain
tipJ=sk2B(*r26['p1'])
def arc_short(c,R,p0,p1,tag):
    m=(np.asarray(p0)+np.asarray(p1))/2; m=c+(m-c)/np.linalg.norm(m-c)*R
    s_=arc3(p0,m,p1,tag); return Seg('arc',p0,p1,c,s_.ccw,tag,R=R)
# exact groove (TRIG-CHK1 6.1): scallop R4 centre 23.016 from the R26 centre at s +0.25, R0.5 lips tangent to both
K=cadR26c; al=lambda s_: math.pi - s_/26.0
scc=K+23.016*np.array([math.cos(al(0.25)),math.sin(al(0.25))])
dl=math.acos((26.5**2+23.016**2-4.5**2)/(2*26.5*23.016))
lipLc=K+26.5*np.array([math.cos(al(0.25)+dl),math.sin(al(0.25)+dl)]); lipUc=K+26.5*np.array([math.cos(al(0.25)-dl),math.sin(al(0.25)-dl)])
if lipLc[1]>lipUc[1]: lipLc,lipUc=lipUc,lipLc
tL=K+(lipLc-K)/26.5*26; tU=K+(lipUc-K)/26.5*26
tLs=scc+(lipLc-scc)/4.5*4.0; tUs=scc+(lipUc-scc)/4.5*4.0
print('groove: scallop c',scc,'lips',lipLc,lipUc,'tangents',tL,tU,'lip s =',0.25-26*dl,0.25+26*dl)
R26low=arc_short(cadR26c,26,tipJ,tL,'CAD R26 lower (tip to groove)')
lipL=arc_short(lipLc,0.5,tL,tLs,'groove lip R0.5 (lower)'); scal=arc_short(scc,4.0,tLs,tUs,'groove scallop R4.0'); lipU=arc_short(lipUc,0.5,tUs,tU,'groove lip R0.5 (upper)')
H1,H2=np.array([-211.5,-10.9]),np.array([-208.0,-10.79])
# W0: hull edge = tangent from H1 to circle(C_st, 12) on the -x side
Cst=_C; v=Cst-H1; dd_=np.linalg.norm(v); a0=math.atan2(v[1],v[0]); hw=math.asin(12/dd_)
dW0=np.array([math.cos(a0+hw),math.sin(a0+hw)])
print('W0 direction deg',math.degrees(a0+hw))
# U-turn fillet R1.05 between R26 (inside the circle) and W0 (on its -x side)
nW0=np.array([-dW0[1],dW0[0]])            # left normal of the upward direction = -x side
from scipy.optimize import fsolve
fc=fsolve(lambda x:[np.linalg.norm(np.asarray(x)-cadR26c)-(26-1.05), np.linalg.norm(np.asarray(x)-H1)-1.05],[-212.55,-10.86],xtol=1e-14)
tR=cadR26c+(fc-cadR26c)/np.linalg.norm(fc-cadR26c)*26
print('U-turn fillet centre',fc,'tangent to W0 line would be',(fc-H1)@nW0)
R26up=arc_short(cadR26c,26,tU,tR,'CAD R26 upper (groove to web fillet)')
fW=arc_short(fc,1.05,tR,H1,'fillet R1.05 R26 to the web corner H1 (TRIG-MFG seg 129, generator radius)')
W1=L(H1,H2,'web hull bottom H1-H2')
dW2=np.array([0.8766,0.4813]); W2=L(H2,H2+dW2*12,'web cut line through H2')
pc=np.array([-195.798,-3.798]); dW3=np.array([0.817,0.577]); W3=L(pc-dW3*3,pc+dW3*3,'pad cut line')
P1=fseg(61); P1.tag='pad front edge'; P2=fseg(63); P2.tag='roller clearance R3.3 (in front of the floor)'
j=intersect(W2,W3,np.array([-197.6447,-5.1022])); W2=L(H2,j,W2.tag); W3=L(j,W3.p1,W3.tag)
j=intersect(W3,P1,P1.p0); W3=L(W3.p0,j,W3.tag); P1=L(j,P1.p1,P1.tag)
j=intersect(P1,P2,P2.p0); P1=L(P1.p0,j,P1.tag); P2=Seg('arc',j,P2.p1,P2.c,P2.ccw,P2.tag)
B1=L(uv(1.5,0),uv(0.15,0),'cheek: floor line v=0')
F0=intersect(P2,B1,P2.p1); P2=Seg('arc',P2.p0,F0,P2.c,P2.ccw,P2.tag); B1=L(F0,uv(0.15,0),B1.tag)
B2=L(uv(0.15,0),uv(0.15,SP),'cheek: spine offset 0.15')
uvec=(cRel-cFace)/np.linalg.norm(cRel-cFace); p_b34=cFace+uvec*5.85
B3=arc_short(cRel,1.35,uv(0.15,SP),p_b34,'cheek: release arc offset R1.35')
apex=uv(to_uv(cFace)[0],1.85)
B4=arc_short(cFace,5.85,p_b34,apex,'cheek: face arc offset R5.85 to its apex on the face plane')
f7=fit7_14[0]
B6=L(apex,uv(5.0,1.85),'7075 face plane v=1.85 (tangent to the R5.85 offset)')
j=intersect(B6,f7,f7.p0); B6=L(apex,j,B6.tag); fit7_14[0]=L(j,f7.p1,f7.tag)
f14=fit7_14[-1]; jR5=intersect(f14,Seg('arc',f14.p1,f14.p1,cadR5c,True,R=5.0),f14.p1)
r5pts=[sk2B(*cadR5['p0']),sk2B(*cadR5['p1'])]; r5top=max(r5pts,key=lambda p:p[1])
fit7_14[-1]=Seg('arc',f14.p0,jR5,f14.c,f14.ccw,f14.tag)
R5=arc_short(cadR5c,5.0,jR5,r5top,'CAD R5 (from the clearance cut to its top)')
chain=[R26low,lipL,scal,lipU,R26up,fW,W1,W2,W3,P1,P2,B1,B2,B3,B4,B6]+fit7_14+[R5]
for k in range(len(chain)-1):
    a,b=chain[k],chain[k+1]
    print(k,f'{turn(a,b):8.3f}','gap %.1e'%np.linalg.norm(a.p1-b.p0),a)

# ---- corner treatments
def apply(chain, rules):
    out=list(chain); k=0; log=[]
    # rules: list of (tag_a, r, why) applied to the corner after the seg whose tag starts with tag_a
    for tag,r,why in rules:
        idx=[i for i,s_ in enumerate(out) if s_.tag.startswith(tag)][0]
        a,b=out[idx],out[idx+1]; t0=turn(a,b)
        fa,f,fb=fillet(a,b,r); f.tag=f'R{r} {why}'
        out[idx:idx+2]=[fa,f,fb]; log.append((tag,round(t0,3),r,why))
    return out,log
rules=[('fillet R1.05 R26',0.1,'edge break (convex)'),
       ('pad cut line',0.1,'edge break (convex)'),('pad front edge',0.1,'edge break (convex)'),
       ('roller clearance',1.1,'concave kink, cheek band (lock 6: >= R1.1)'),
       ('7075 face plane',1.05,'concave, TRIG-MFG seg 11 (generator radius kept, TRIG-MFG D2)'),
       ('fit8',1.1,'concave kink 11.1 deg (lock 6)'),('fit13',1.1,'concave kink 3.1 deg (lock 6)'),
       ('fit14',0.1,'edge break (convex)')]
full,log=apply(chain,rules)
print('FULL chain after corners:')
for k,s_ in enumerate(full):
    nx=full[k+1] if k+1<len(full) else None
    print(k,s_, '' if nx is None else f'| turn {turn(s_,nx):.3f}')
print(chain_check(full,closed=False))


# ================= RECESS cut contour (|y| 0 .. 3.50, from the inner face) =================
fl=[s_ for s_ in full if s_.tag.startswith('cheek: floor')][0]
fk=[s_ for s_ in full if s_.tag.startswith('R1.1 concave kink, cheek')][0]
rc=[s_ for s_ in full if s_.tag.startswith('roller clearance')][0]
b3=[s_ for s_ in full if s_.tag.startswith('cheek: release')][0]; b4=[s_ for s_ in full if s_.tag.startswith('cheek: face arc')][0]
b2=[s_ for s_ in full if s_.tag.startswith('cheek: spine')][0]
def rev(s_): return Seg(s_.kind,s_.p1,s_.p0,s_.c,(not s_.ccw) if s_.kind=='arc' else None,s_.tag,s_._R)
cK=uv(U_END-0.6,0.6)
rec=[ rev(b2),                                                   # spine offset, down to (0.15,0)
      L(uv(0.15,0),fk.p1,'recess: floor (cheek part)'),
      rev(fk),
      Seg('arc',fk.p0,F0,rc.c,rc.ccw,'recess: roller clearance arc continued to the floor',rc._R),
      L(F0,uv(U_END-0.6,0),'recess: floor v=0 (block back seat)'),
      arc_short(cK,0.6,uv(U_END-0.6,0),uv(U_END,0.6),'recess: K fillet R0.60 (TRIG-MFG, Ø1 end mill)'),
      L(uv(U_END,0.6),uv(U_END,1.6),'recess: end wall to v 1.60'),
      L(uv(U_END,1.6),uv(U_END+0.25,1.85),'recess: chamfer 45 deg to the 7075 face plane'),
      L(uv(U_END+0.25,1.85),apex,'recess: along the 7075 face plane back to the cheek apex'),
      rev(b4), rev(b3)]
print('RECESS chain check',chain_check(rec,closed=True))
print('K fillet centre',cK,'TRIG-MFG (-197.8856,-1.4685); tangents',uv(U_END-0.6,0),uv(U_END,0.6),'TRIG-MFG (-197.3073,-1.6286)->(-198.0457,-2.0467)')
print('chamfer',uv(U_END,1.6),uv(U_END+0.25,1.85),'TRIG-MFG (-199.0094,-1.7799)->(-199.3171,-1.9541)')
# ================= RELEASE BLOCK =================
va=to_uv(a_face)[1]
blk=[L(uv(0,0),uv(U_END-0.65,0),'block back'),
     L(uv(U_END-0.65,0),uv(U_END,0.65),'block chamfer 0.65x45 (clears the R0.60 fillet)'),
     L(uv(U_END,0.65),a_face,'block lower end'),
     arc_short(cFace,6.0,a_face,f1:=Cc+6.0*_u(0.88/6.0),'block face arc R6.0'),
     arc_short(cRel,1.5,f1,spine0,'block release arc R1.5'),
     L(spine0,uv(0,0),'block spine')]
blk,blog=apply(blk,[('block lower end',0.1,'edge break'),('block spine',0.1,'edge break')]) if False else (blk,[])
# breaks: lower end/face corner and spine/back corner (closing corner: last->first)
a_,f_,b_=fillet(blk[2],blk[3],0.1); f_.tag='block break R0.1'; blk[2:4]=[a_,f_,b_]
a_,f_,b_=fillet(blk[-1],blk[0],0.1); f_.tag='block break R0.1'; blk[-1]=a_; blk[0]=b_; blk.append(f_)
print('BLOCK chain check',chain_check(blk,closed=True), 'face/lower end corner uv', to_uv(a_face))
pin=uv(2.60,0.95); print('pin centre',pin,'TRIG-MFG (-198.0791,-0.8558)')
bpoly=to_poly(blk); print('block area',bpoly.area,'- hole', bpoly.area-math.pi*0.525**2)

def ent(s):
    d={'t':s.kind,'tag':s.tag,'p0':list(B2m(s.p0)),'p1':list(B2m(s.p1))}
    if s.kind=='arc': d.update(c=list(B2m(s.c)),m=list(B2m(s.mid())),R=s.R)
    return d
out={'frame':{'PHI_deg':math.degrees(PHI),'T_B':list(T),'map':'B = T + Rot(PHI) (x_m, -y_m); TriggerLeft model coords (mm), part z = B y - 5.25'},
     'full':[ent(s) for s in full],'recess':[ent(s) for s in rec],'block':[ent(s) for s in blk],
     'pin_centre':list(B2m(pin)),'pin_centre_B':list(pin)}
out['B']={k:[dict(t=s_.kind,tag=s_.tag,p0=list(s_.p0),p1=list(s_.p1),**({'c':list(s_.c),'R':s_.R,'ccw':s_.ccw} if s_.kind=='arc' else {})) for s_ in v] for k,v in (('full',full),('recess',rec),('block',blk))}
json.dump(out,open(HERE/'trigger_d3_entities.json','w',newline=chr(10)),indent=1)
if '--pickle' in sys.argv: pickle.dump(dict(full=full,rec=rec,blk=blk,pin=pin,PHI=PHI,T=T,trigA=REGEN['trigA'],blade=REGEN['blade']),open(HERE.parents[2]/'scratch'/'d3_out.pkl','wb'))
print('written', len(out['full']),len(out['recess']),len(out['block']))
