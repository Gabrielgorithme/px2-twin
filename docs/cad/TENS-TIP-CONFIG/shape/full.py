"""whole new metal per shape = the original full STEP solids minus K, analytic where OCC keeps it"""
import sys
sys.argv=['x'];exec(open('scratch/solid.py').read().split("if __name__")[0])
def keep2(): return keep()+[(3,o.addCylinder(57.0,-40,38.55,0,60,0,7.6))]
import collections
for n in('clean','fusion'):
    gmsh.clear()
    a=[e for e in o.importShapes(f'scratch/{n}_whole.step') if e[0]==3]
    a=o.cut(a,keep())[0]
    o.synchronize()
    b=o.copy(a); o.affineTransform(b,[1,0,0,0, 0,1,0,0, 0,0,-1,0])
    o.synchronize(); print(n,[round(o.getMass(*e),2) for e in a+b])
    w=o.fuse(a,b)[0]; save(w,n+'_full'); print(collections.Counter(gmsh.model.getType(*e) for e in gmsh.model.getEntities(2)))
