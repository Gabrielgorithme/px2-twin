import trimesh,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
C='scratch/cad/'
L=[('HandleBoneRight','right side of the grip',1,(15,-70)),('HandleBoneRight','the same, inside',1,(15,110)),('HandleBoneLeft','left side of the grip',1,(15,70)),('HandleBoneLeft','the same, inside',1,(15,-110)),('HandleWoodRight','right side wood',2,(15,-70)),('HandleWoodLeft','left side wood',2,(15,70)),('HandleCheekRight','cheek, right',2,(15,-70)),('HandleCheekLeft','cheek, left',2,(15,70)),('HandleBowPiece','bow piece',1,(24,-58)),('HandleKey','key',1,(24,-58)),('HandleLever','thumb lever',1,(24,-58)),('HandleLinkShort','short link (x2)',1,(24,-58)),
('HandleLinkLong_Left','long link, left',1,(24,-58)),('HandleLinkLong_Right','long link, right',1,(24,58)),('HandleWoodMiddle','middle wood',2,(15,-70)),('HandleSpacer','spacer (x3)',1,(24,-58)),
('HandlePinShort','pin 8x18',1,(24,-58)),('HandlePinLong','pin 8x28',1,(24,-58)),('6x20 Dowel M4 Tapped','lever pin 6x20',3,(24,-58)),('4x16 Dowel','dowel 4x16',3,(24,-58)),
('M5x20 LowHead','screw M5x20',3,(24,-58)),('M4x6 FlangeButton','screw M4x6',3,(24,-58)),('M3x3 SetScrew','set screw M3x3',3,(24,-58)),('M3x5 SetScrew','set screw M3x5',3,(24,-58))]
fig=plt.figure(figsize=(12,17),facecolor='white')
for i,(f,t,c,v) in enumerate(L):
    m=trimesh.load(C+f+'.stl'); ax=fig.add_subplot(6,4,i+1,projection='3d',proj_type='ortho')
    el,az=np.radians(v); view=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); li=view+np.array([.3,.1,.7]); li/=np.linalg.norm(li)
    s=.42+.55*np.clip(m.face_normals@li,0,1); base={1:(.74,.79,.86),2:(.66,.45,.28),3:(.62,.62,.62)}[c]
    k=m.face_normals@view>-.02; T=m.triangles-m.bounds.mean(0)
    col=np.outer(s[k],base)*1.05; ax.add_collection3d(Poly3DCollection(T[k],facecolors=np.clip(col,0,1),edgecolors=np.clip(col,0,1),linewidths=.15))
    r=np.abs(T).max()*.95; ax.set_xlim(-r,r);ax.set_ylim(-r,r);ax.set_zlim(-r,r);ax.set_box_aspect((1,1,1));ax.view_init(*v);ax.set_axis_off(); ax.set_title(f"{t}\n{' x '.join('%.0f'%e for e in sorted(m.extents)[::-1])} mm",fontsize=11,y=.98)
fig.suptitle('Folding handle: all its parts (each at its own size)',fontsize=13)
fig.subplots_adjust(0,0,1,.92,0,.12); fig.savefig('docs/cad/HANDLE-CAD-PARTS/parts.png',dpi=100)
