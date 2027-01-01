import pickle,json,sys,numpy as np
p,r,c,v=pickle.load(open(sys.argv[1],"rb"))
json.dump({"label":"simulated geometry, frame B mm, handle down, left side; right = mirror about y -0.05","tilt deg":57,"x from, to":[-326.,-258.],"q from, to":[4.,25.],"soft half width mm":float(sys.argv[3]),"height mm":np.round(c.reshape(p+1,r+1),4).tolist()},open(sys.argv[2],"w",encoding="utf-8",newline="\n"),indent=1)
