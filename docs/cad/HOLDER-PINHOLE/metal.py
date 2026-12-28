"""HOLDER-PINHOLE, second edit (Gabriel 12-27, "Yes, 7075 for the two holders"). Run in SolidWorks (sw_run_script).
Holder: material and assembly note. Dowel: its outer end as he cuts it (10 x 16 cut to 12): Chamfer_Outer 2.0 x 15 deg -> 0.3 x 45 deg. Then A. Riser and PX2 are opened, rebuilt in both
configurations and closed without saving: their files do not change."""
import hashlib
import math
import zipfile

ROOT = "C:/Users/gabri/OneDrive/PX2"
ZIP = ROOT + "/_backups/PX2_backup_2026-12-27_HOLDER-PINHOLE_run2.zip"
HOLDER, DOWEL = "Components/RearLimbHolder.SLDPRT", "Fasteners/10mm/10x12 Dowel.SLDPRT"
ASMS = ("Assemblies/A. Riser.SLDASM", "Assemblies/PX2.SLDASM")
NOTE = ("Metal: 7075-T6. Per holder: 2 screws M4x8 ISO 4762, grade 12.9 ONLY (8.8 is over its limit in a dry fire); 1 hardened dowel 10 m6 x 16 (DIN 6325 / ISO 8734) cut to 12 +-0.1: "
        "cut-off wheel, wet, short touches so that the steel stays cool, cut end squared on a diamond plate, its edge broken 0.3 mm. "
        "Screw on, push the holder forward until its lip is hard against the riser's rear end, tighten both screws, open the pin hole to 9.8 through both parts in one set-up, "
        "ream 10 H7 through both; take apart, break the two edges 0.1 mm; dowel glued into the riser with retaining compound, the MAKER'S end in the riser, the CUT end outside, 0.5 mm OUT of the holder's outer face. "
        "Both screws 2.4 N·m, tightened twice: first dry, before the pin hole is milled and reamed; at "
        "final assembly with wet medium threadlocker, then loosened and tightened again one at a time before it sets. Never without threadlocker.")


def sha(rel):
    return hashlib.sha256(open(ROOT + "/" + rel, "rb").read()).hexdigest()


def props(d):
    return cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")


def angle_and_length(d, n):
    return [cast(d.Parameter(f"{k}@{n}"), "IDimension") for k in ("End_L", "End_A")]


def dowel_ends(a):
    """For each dowel in A. Riser: the holder-frame y of its outer and inner chamfer, from the cone's edges."""
    out = {}
    for c in components(a):
        if "10x12 Dowel" not in c.Name2:
            continue
        T = cast(c.Transform2, "IMathTransform").ArrayData
        near = min((comp(a, h) for h in ("RearLimbHolder-1", "RearLimbHolder-3")), key=lambda h: sum((cast(h.Transform2, "IMathTransform").ArrayData[9 + i] - T[9 + i]) ** 2 for i in range(3)))
        H = cast(near.Transform2, "IMathTransform").ArrayData
        row = []
        for f in cast(c.GetBodies3(0)[0][0], "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsCone():
                b = f.GetBox()
                p = [(b[i] + b[i + 3]) / 2 for i in range(3)]
                w = [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] - H[9 + j] for j in range(3)]
                row.append((cast(f.GetFeature(), "IFeature").Name, round(1e3 * sum(w[j] * H[3 + j] for j in range(3)), 3)))
        out[c.Name2] = (near.Name2, row)
    return out


assert not docs(), [x.GetTitle() for x in docs()]
rels = (HOLDER, DOWEL) + ASMS
before = {r: sha(r) for r in rels}
with zipfile.ZipFile(ZIP) as z:
    assert all(hashlib.sha256(z.read(r)).hexdigest() == before[r] for r in rels), "not the backed-up files"
result = dict(before=before)
with quiet():
    if STAGE == "look":
        a = open_doc(ROOT + "/" + ASMS[0])
        result["ends"] = dowel_ends(a)
        close_doc(a)
        for n in ("SliderBody_OutPlateV2", "RiserLeft", "RiserRight"):
            d = open_doc(f"{ROOT}/Components/{n}.SLDPRT")
            result[n] = cast(d, "IPartDoc").GetMaterialPropertyName2("")
            close_doc(d)
    elif STAGE == "edit":
        d = open_doc(ROOT + "/" + HOLDER)
        activate(d)
        inv, v0 = inventory(d), mass(d)
        cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", METAL)
        props(d).Add3("AssemblyNote", 30, NOTE, 2)
        d.ForceRebuild3(False)
        v1 = mass(d)
        assert not whats_wrong(d) and v1["material"] == METAL and abs(v1["volume_mm3"] - v0["volume_mm3"]) < 0.01, (whats_wrong(d), v1)
        result["holder"] = dict(before=v0, after=v1, diff=inventory_diff(inv, inventory(d)), saved=save_verified(d))
        close_doc(d)
        d = open_doc(ROOT + "/" + DOWEL)
        activate(d)
        inv, v0 = inventory(d), mass(d)
        for q, v in zip(angle_and_length(d, "Chamfer_Outer"), (0.3e-3, math.radians(45))):
            q.SetSystemValue3(v, 1, None)
        d.ForceRebuild3(False)
        props(d).Add3("Description", 30, "Dowel 10 m6 x 16 hardened, ISO 8734 / DIN 6325, cut to 12 +-0.1; maker's end in the riser, cut end (0.3 mm break) outside (rear limb holder)", 2)
        want = v0["volume_mm3"]
        assert not whats_wrong(d), whats_wrong(d)
        result["dowel"] = dict(before=v0, after=mass(d), diff=inventory_diff(inv, inventory(d)),
                               dims={n: [round(q.SystemValue, 6) for q in angle_and_length(d, n)] for n in ("Chamfer_Outer", "Chamfer_Inner")}, saved=save_verified(d))
        close_doc(d)
result["after"] = {r: sha(r) for r in rels}
result["open"] = [x.GetTitle() for x in docs()]
