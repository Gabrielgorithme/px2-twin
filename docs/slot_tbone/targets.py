"""SLOT-TBONE: slot_poly_tbone relief centres and the rectangle corners in frame B (targets for the CAD read-back)."""
import sys, json
sys.path.insert(0, "docs/sear_margin/fe"); import hss_geom as G
R=G.R_DOG; u0,u1,p0,p1=G.U0-G.FIT,G.U0+G.H,G.P_BACK,G.P_BACK+G.T+G.FIT
corn=[G.xz(u0,p0),G.xz(u1,p0),G.xz(u1,p1),G.xz(u0,p1)]
tb=[(u1-R,p0),(u1-R,G.P_BACK+G.T),(u0,p0+R),(u0,p1-R)]
out={"U":list(map(float,G.U)),"P":list(map(float,G.P)),"u0u1p0p1":[u0,u1,p0,p1],
 "corners_B":[list(map(float,c)) for c in corn],
 "tb_centres_up":tb,"tb_centres_B":[list(map(float,G.xz(a,b))) for a,b in tb]}
sys.path.insert(0,"docs/hss_fatigue"); import slot_geom as S
out["area_tb"]=S.slot_poly_tbone().area; out["area_dog"]=G.slot_poly().area
json.dump(out,open("docs/slot_tbone/data/targets.json","w",newline="\n"),indent=1); print(json.dumps(out,indent=1))
