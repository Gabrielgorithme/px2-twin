"""Old against new, all three shapes: old_vs_new.png"""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
from sections import *
AL='#c9d9ea'; ST='#8d949c'; NEW='#f2a65a'; RED='#d9534f'
def pl(ax,p,fc=AL,ec='#222',lw=1.,**k):
    for g in getattr(p,'geoms',[p]):
        if g.is_empty or g.geom_type!='Polygon': continue
        v=[];c=[]
        for r in [g.exterior,*g.interiors]:
            q=np.array(r.coords)[:,:2]; v+=q.tolist(); c+=[1]+[2]*(len(q)-2)+[79]
        ax.add_patch(PathPatch(Path(v,c),fc=fc,ec=ec,lw=lw,**k))
def note(a,t,xy,xt): a.annotate(t,xy,xt,fontsize=11,arrowprops=dict(arrowstyle='->',lw=1),ha='center',va='center')
f=plt.figure(figsize=(14,15)); gs=f.add_gridspec(4,2,height_ratios=[1,1,1.25,1.1])
arm=sec('BoltHoldArm#1',0); pin=Point(-206,35.5).buffer(1); br=box(-226,23,-203,25.5); ear=box(-210.9,25.5,-203,40.5); cut=arm.difference(box(-215,30,-209,40)).union(box(-209,33.3,-208,36.3))
for i in (0,1):
    a=f.add_subplot(gs[i,:]); pl(a,ear,fc='#eee',ec='#999'); pl(a,br,fc='#ddd')
    if i==0:
        pl(a,arm); pl(a,box(-210,33,-208,37),fc=RED); pl(a,Point(-209,38).buffer(1),fc=RED); note(a,'screw in the arm\'s edge\nand a stop pin',(-210.2,37.6),(-219.5,38.6)); a.set_title('Hold arm today',fontsize=13)
    else:
        pl(a,cut); pl(a,box(-203,23,-197,25.5),fc=NEW); pl(a,box(-201,22.3,-198,30.3),fc=NEW); pl(a,box(-202.25,30.3,-196.75,33.3),fc=NEW)
        note(a,'ordinary M3x8 cap screw, head up:\nturn its head from the side',(-196.75,31.8),(-184,28)); note(a,'tongue, 6 mm longer',(-201.5,23.2),(-212,21.2)); a.set_title('Hold arm new: plain arm, resting on the screw\'s head',fontsize=13)
    pl(a,pin,fc=ST); a.set_xlim(-228,-152); a.set_ylim(20,42); a.set_aspect('equal'); a.axis('off')
def half(new,s):
    fl=3.2 if new else 3.5; Rw=4.05 if new else 3.8
    t=np.linspace(0,np.pi/2,20); arc=[(fl-.75+.75*np.cos(x),Rw-.75+.75*np.sin(x)) for x in t]   # (y, r): floor to wall
    return Polygon([(s*y,r) for y,r in [(5.25,-2.2),(5.25,6.2),(0,6.2),(0,Rw),*arc[::-1],(fl,-2.2)]])
for i in (0,1):
    a=f.add_subplot(gs[2,i])
    for s in (1,-1):
        pl(a,half(i,s))
        if i: pl(a,Polygon([(s*3.2,-2.2),(s*3.2,3.3),(s*3.5,3.3),(s*3.5,-2.2)]),fc=NEW)
        else: pl(a,box(min(s*3.2,s*3.5),-2.5,max(s*3.2,s*3.5),2.5),fc=RED)
    e=.3; pl(a,Polygon([(-3,-3.2),(-2.7,-3.5),(2.7,-3.5),(3,-3.2),(3,3.2),(2.7,3.5),(-2.7,3.5),(-3,3.2)]),fc=ST); pl(a,box(-2.9,-2,2.9,2),fc='#dfe3e6'); pl(a,box(-5.15,-1,5.15,1),fc='#b8bec4')
    a.text(0,2.7,'roller',ha='center',va='center',color='w',fontsize=11); a.set_title(['Sear today: two loose washers','Sear new: cheek 0.3 thicker, pocket 0.25 wider round the roller'][i],fontsize=13)
    a.set_xlim(-6.5,6.5); a.set_ylim(-4.2,6.6); a.set_aspect('equal'); a.axis('off')
ring=Point(0,0).buffer(3,64).difference(Point(-.2,0).buffer(2,64)); b=M['EccentricBush#1']; s=b.section(plane_origin=[0,12.2,0],plane_normal=[0,1,0]); old=Polygon()
for d in s.discrete: old=old.symmetric_difference(Polygon(d[:,[0,2]]).buffer(0))
c=b.bounds[:,[0,2]].mean(0); old=A.translate(old,-c[0],-c[1])
r22=A.rotate(ring,22.8,origin=(0,0)); slot=A.rotate(box(-4,-.6,4,.6),36+90,origin=(0,0)); r22n=A.rotate(ring,36,origin=(0,0))
LP=(-229.8153+222.8967,5.9994-6.5); hub=A.translate(sec('PlateArm#1',14.5),222.8967,-6.5)   # lever arm over the bush, set point 36 degrees down
for i in (0,1):
    a=f.add_subplot(gs[3,i]); pl(a,r22,fc=RED if i==0 else AL); 
    if i==0: pl(a,old)
    else: a.patches[-1].remove(); pl(a,r22n); pl(a,r22n.intersection(slot),fc=NEW); pl(a,hub,fc='#ffffff00',ec=RED,lw=1.6,ls='--'); note(a,'edge of the lever\'s hub',(-3.1,3.0),(-3.6,-2.9)) if False else a.text(-5.9,-3.0,'red: lever\nover the bush',color=RED,fontsize=11)
    a.set_title(['Bush today: notches and a fan for a wire that is gone','Bush new: one straight slot, free of the lever'][i],fontsize=13); a.set_xlim(-6,6); a.set_ylim(-3.3,3.3); a.set_aspect('equal'); a.axis('off')
f.tight_layout(); f.savefig(__import__('pathlib').Path(__file__).with_name('old_vs_new.png'),dpi=75)
