"""FE-MOVE3 session 3: contact surfaces of a written slow-slide .inp (faces, bodies, x/z extent, outward normal) and the
CLOAD sums, to check the slider faces sit on the plate walls (zero gap) before a Winder solve. Usage: move3_gapcheck.py <inp>"""
import numpy as np,re,sys
p=sys.argv[1]
L=open(p).read().split('\n')
i=[k for k,l in enumerate(L) if l.upper().startswith('*NODE')][0]
nodes={}
for l in L[i+1:]:
    if l.startswith('*'):break
    a=l.split(',');nodes[int(a[0])]=tuple(map(float,a[1:4]))
cur=None;el={};eb={}
for l in L:
    if l.startswith('*ELEMENT'):
        cur=re.search(r'ELSET=(\w+)',l).group(1);continue
    if l.startswith('*'):cur=None;continue
    if cur:
        a=[int(x) for x in l.split(',') if x.strip()];el[a[0]]=a[1:];eb[a[0]]=cur
F={1:(0,1,2),2:(0,1,3),3:(1,2,3),4:(0,2,3)}
opp={1:3,2:2,3:0,4:1}
def surf(name):
    j=[k for k,l in enumerate(L) if l.startswith('*SURFACE, NAME=%s,'%name)][0]
    out=[]
    for l in L[j+1:]:
        if l.startswith('*'):break
        e,s=l.split(',');out.append((int(e),int(s.strip()[1])))
    return out
for nm in ['CS0','CM0','CS1','CM1']:
    fs=surf(nm); ns=[];bods=set()
    for e,s in fs:
        c=[np.array(nodes[el[e][k]]) for k in F[s]]; o=np.array(nodes[el[e][opp[s]]])
        n=np.cross(c[1]-c[0],c[2]-c[0]); n/=np.linalg.norm(n)
        if np.dot(n,o-c[0])>0: n=-n   # outward
        ns.append(n);bods.add(eb[e])
    ns=np.array(ns);P=np.array([[nodes[el[e][k]] for k in F[s]] for e,s in fs]).reshape(-1,3)
    print(nm,len(fs),bods,'x %.2f..%.2f z %.4f..%.4f'%(P[:,0].min(),P[:,0].max(),P[:,2].min(),P[:,2].max()),'mean outward n',ns.mean(0).round(3))
j=[k for k,l in enumerate(L) if l.startswith('*CLOAD')][0]
fz={}
for l in L[j+1:]:
    if l.startswith('*'):break
    a=l.split(',');fz[int(a[1])]=fz.get(int(a[1]),0)+float(a[2])
print('CLOAD sums',fz)
for k,l in enumerate(L):
    if l.startswith('*STEP') or l.startswith('*CONTACT PAIR') or l.startswith('*SURFACE BEHAVIOR') or l.startswith('*FRICTION'):
        print(L[k:k+2])
