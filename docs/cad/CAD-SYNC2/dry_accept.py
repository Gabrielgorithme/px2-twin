import copy, sys, hashlib
sys.path.insert(0,'.')
from tools import cad_sync as C
REC='docs/cad/CAD-SYNC2/2026-12-12_sync.json'
h0=hashlib.sha256(open(C.REFERENCE,'rb').read()).hexdigest()
reg=C.load_registry(); ref=copy.deepcopy(C.load_reference()); rec=C.read_json(REC)
CMDS=[(["LoadCableP_ext","LoadCableM_ext","LoadPrimaryString_ext","FrontSpacer","DIN6799_EClip_2mm","M2x4 SetScrew"],"CAD-SYNC2-cosmetic"),
(["ArmSpacer","PlateArm","PlateSliderV3","M4x14","SearNeedle"],"CAD-SYNC2-placement"),
(["TriggerReleaseBlock"],"TRIG-NOBLOCK"),(["SliderBody_MidPlateV2"],"CAD-STOW"),(["3x27 Dowel"],"CAD-GAB3"),
(["BoltHoldArm"],"CAD-E"),(["Bolt_B250"],"BOLT-VANES"),(["LimbClampSpacer"],"CAD-GAB2"),
(["TopCylLimbRetainer","BottomCylLimbRetainer"],"LIMB-CROWN2"),(["PlateMidarmV2"],"CAD-SYNC2-midarm-scan"),
(["BoltGuide"],"CAD-SYNC2-boltguide")]
for names,by in CMDS:
    print(by, sorted(C.accept_parts(ref,rec,names,by,reg)))
g=C.guard(rec["parts"],ref,reg)
print("verdict",g["verdict"]); print("still refused:",sorted({f["part"] for f in g["findings"] if f["refuse"]}))
print("not in reference after accepts:",sorted(k for k in rec["parts"] if k not in ref["parts"]))
assert h0==hashlib.sha256(open(C.REFERENCE,'rb').read()).hexdigest(); print("reference.json untouched")
