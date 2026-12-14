"""SEAR-7075B: release envelopes with the base and the soft string (EA 160 instead of 300 kN, TRIG-STOPS' EA160 case)
run directly over all 18 cases, for the 4140 and 7075 sear inertia, at TPU 95A as assumed (60 MPa) and the stiff
measured end (146.2 MPa). TRIG-STOPS scales the base envelope by a one-run ratio at 331 N / 154 gr (EA160 factor); for
the 7075 sear on the stiff sleeve that ratio is 9.58, from a near-empty base run, so the nut's design energy is taken
here as the larger of the two direct envelopes instead.

    python docs/sear_7075b/sear7075b_softstring.py   -> docs/sear_7075b/sear7075b_softstring.json
Dynamics simulated; TPU law, restitution, spring data assumed (TRIG-STOPS); nothing measured.
"""
import sys, json, math
from pathlib import Path
sys.path.insert(0,'docs/trig_stops')
import sear_session4 as S4
_, u = S4.coil(); springs, curve, sig = S4.springs(u); fin=springs['final']
st = json.loads((S4.HERE / "stops_recommended.json").read_text())["statics"]["nut"]
ns = (st["angle_sleeve"], st["contact_arm_mm"]); cn,_,_ = S4.SR.sleeve_law(S4.SR.REC["nut"])
lead = json.loads((S4.HERE / "sear_stepped_lobe.json").read_text())["variants"]["OD6.5_w7.7_wire7.0_d1.3"]
a_open, arm = lead["a_open_deg"], lead["contact_arm_mm"]
S4.SSL.patch_release_spring(curve, fin["reach_deg"])
I0 = S4.RMOD.INPUTS["I_sear_kg_m2"]["value"]; ks0=S4.RMOD.INPUTS["k_str_N_per_mm"]["value"]
out={}
for mat,f in (("4140",1.0),("7075",2.81/7.85)):
  for Ec in (60.0,146.2):
    spec,(cs,ls,ps)=S4.law(Ec)
    kw=dict(curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=(-a_open,arm), e_stop=S4.SR.E_REST, I_sear=I0*f)
    for kstr,lab in ((ks0,'base'),(ks0*160/300,'soft')):
      for F0 in (331.0,408.0,600.0):
        en=[];es=[]
        for gr in (0.0,154.0,400.0):
          for z in (0.0,0.05):
            r=S4.RMOD.run(F0,gr,S4.RMOD.K_HARD,zeta=z,k_str=kstr,**kw)
            en.append(r['nut'].get('E_impact_J') or 0); es.append(r['sear'].get('E_impact_J') or 0)
        key=f"{mat}_Ec{Ec}_{lab}_{F0:.0f}"; out[key]={"nut_E_max":round(max(en),4),"nut_E_all":[round(x,4) for x in en],"sear_E_max":round(max(es),4)}
        print(key, out[key], flush=True)
NL = chr(10)
Path('docs/sear_7075b/sear7075b_softstring.json').write_text(json.dumps(out, indent=1) + NL, encoding='utf-8', newline=NL)
