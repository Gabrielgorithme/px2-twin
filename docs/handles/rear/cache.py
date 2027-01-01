from env import *
import pickle
lo,hi=np.array([-365,-60,-60]),np.array([-200,60,60])
o={n:part_mesh(n,S) for n in near(lo,hi)}
pickle.dump({n:(np.asarray(m.vertices),np.asarray(m.faces)) for n,m in o.items()},open("scratch/rear/m/scene.pkl","wb"))
print(len(o),sorted(o))
