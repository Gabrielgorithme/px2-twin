"""Smooth skin through Fusion's tip: capsule of rays from a spine, one tensor spline. local frame u,w,z. -> scratch/skin.npz"""
import numpy as np, trimesh, manifold3d as md, time
from scipy.interpolate import BSpline
import scipy.sparse as sp, scipy.sparse.linalg as sl
t0=time.time()
m=trimesh.load('scratch/tipB_uw.stl');m.merge_vertices()
M=lambda t: md.Manifold(md.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
def T(x):
    q=x.to_mesh(); return trimesh.Trimesh(np.array(q.vert_properties)[:,:3],np.array(q.tri_verts))
def cyl(r,z0,z1): return md.Manifold.cylinder(z1-z0,r,r,128).translate((0,0,z0))
B=M(m); print('manifold',B.volume())
ZT,ZB=20.3,8.3
up=B.slice(18.4).extrude(ZT-18.4).translate((0,0,18.4))^cyl(15.2,18,21)
lo=B.slice(9.4).extrude(9.4-ZB).translate((0,0,ZB))
E=(B+up+lo+cyl(7.3,ZB,ZT)+md.Manifold.cube((7,5,ZT-16.5)).translate((-13,-2.5,16.5)))
E=E^md.Manifold.cube((60,60,30)).translate((-20.9,-30,0))
e=T(E); print('filled',e.volume,len(e.faces),e.is_watertight)
e.export('scratch/filled.stl')
NS,NT=150,240
UE=9.75
s=np.linspace(0,1,NS); th=np.linspace(0,2*np.pi,NT,endpoint=False)
# first part of s: planes u=-20.85..0 ; then fan
k=.62; uu=np.where(s<k,-20.85+20.85*s/k,0.0); f=np.clip((s-k)/(1-k),0,1)
blend=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
zc=16.6+1.2*blend(uu,-12,0)+0.*f; wc=-1.6+1.8*blend(uu,-20,-6)
def cast(O,D):
    loc,ir,_=e.ray.intersects_location(O,D,multiple_hits=True)
    d=np.linalg.norm(loc-O[ir],axis=1); r=np.zeros(len(O)); np.maximum.at(r,ir,d); return r   # furthest: the outside
dirs=np.c_[0*th,np.cos(th),np.sin(th)]
O1=np.tile([UE,wc[-1],zc[-1]],(NT,1)); rend=cast(O1,dirs)
fm=np.arctan2(UE,rend)
ph=f[:,None]*fm[None]
D=np.cos(ph)[...,None]*dirs[None]+np.sin(ph)[...,None]*np.array([1,0,0])
O=np.stack([uu,wc,zc],1)[:,None].repeat(NT,1)
r=cast(O.reshape(-1,3),D.reshape(-1,3)).reshape(NS,NT)
print('rays',time.time()-t0,'missing',(r==0).sum(), 'end radius',rend.min(),rend.max())
r=np.where(r==0,np.nan,r)
for i in range(NS):
    b=np.isnan(r[i])
    if b.any(): r[i,b]=np.interp(th[b],th[~b],r[i,~b],period=2*np.pi)
P=O+D*r[...,None]; P[-1,:,0]=UE
np.savez('scratch/samples.npz',P=P,s=s,th=th)
