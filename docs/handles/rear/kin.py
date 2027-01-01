"""the fold in frame B: where(kind,s,pull) -> 4x4; 47 poses as look/fold.py"""
import os,sys,math
os.environ.setdefault("LIFT","21")
import numpy as np
for q in ("grip_a","option6"): sys.path.insert(0,"docs/handles/fold/"+q)
import links as L
def turn(c,t,v=(0,0)):
    c=np.asarray(c,float);R=L.R(t);m=np.eye(4);m[np.ix_([0,2],[0,2])]=R;d=c-R@c+np.asarray(v);m[0,3],m[2,3]=d;return m
UP=np.eye(4);UP[2,3]=21.0;DN=np.eye(4);DN[2,3]=-21.0
T=L.D["travel"]
def where(kind,s,pull=0.0):
    x,th,a,b=L.pose(s);H=turn(L.A,th,x-L.A)
    if kind=="bow": return np.eye(4)
    if kind=="short": m=turn(L.A0,a)
    elif kind=="long": m=turn(L.B0,b)
    elif kind=="key":
        K=np.eye(4);K[0,3],K[2,3]=L.U*pull;m=H@K
    elif kind=="lever": m=H@turn(L.PV,math.radians(L.lever_turn(pull)))
    else: m=H
    return UP@m@DN
poses=[(0,0),(1,0),(0,0.6),(1,T/2),(0,T),(1,T)]+[(float(s),min(T,max(L.lift(float(s)),T if s<0.13 else 0)+0.05)) for s in np.r_[0.004,np.linspace(0,1,41)[1:-1],0.996]]
def kind(n):
    if n.startswith(("HandleBone","HandleSeal","HandleWood","HandleSpacer","HandlePinShort#2","HandlePinLong#2","M5x20","M4x6 F","HandleSpring#2")): return "handle"
    if n.startswith("HandlePinLong#1") or n.startswith("HandlePinShort#1"): return "bow"
    if n.startswith("HandleLinkLong"): return "long"
    if n.startswith("HandleLinkShort"): return "short"
    if n.startswith("6x20 Dowel"): return "handle"          # the lever's pivot, in the grip halves
    if n.startswith(("HandleKey","HandleSpring#1","4x16 Dowel")): return "key"
    if n.startswith("HandleLever"): return "lever"
    return "bow"
if __name__=="__main__":
    print(len(poses)); print(where("handle",1).round(2)); print(L.A+[0,21],L.B+[0,21],L.A0+[0,21],L.B0+[0,21])
