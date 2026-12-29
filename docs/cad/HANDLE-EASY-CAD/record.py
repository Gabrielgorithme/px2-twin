"""HANDLE-EASY-CAD: the change record in data/cad_snapshots with its classification line, and the shopping list's rows. Reads scratch/hash_before.txt and his files; writes only in the repository."""
import hashlib
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
VOL = {"HandleKey": (None, 3058.0, 8.59), "HandleBowPiece": (None, 16159.3, 45.4), "HandleLinkLong": (None, 3349.9, 9.41), "HandleLinkShort": (None, 2429.7, 6.83), "HandlePinLong": (None, 1333.6, 10.3), "HandleLever": (None, 919.7, 2.58),
       "HandleMiddle": (18234, 18824.2, 52.9), "HandleStock": (15999, 16146.8, None), "HandleLeft": (15521.1, 15668.9, None), "HandleRight": (14623.5, 14767.6, None), "HandleCheekRight": (1837.6, 1832.9, None), "HandleCheekLeft": (1807.2, 1802.6, None),
       "HandleBoneRight": (35525.7, 40618.8, 114.1), "HandleBoneLeft": (28667.7, 33846.7, 95.1), "HandleWoodMiddle": (32464.0, 37397.5, 23.6), "HandleWoodRight": (10400.8, 6335.0, 3.99), "HandleWoodLeft": (9599.1, 5532.2, 3.49)}
ch, seen = {}, set()
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
for ln in (R / "scratch/hash_before.txt").read_text(encoding="utf-8").splitlines():
    h, n = re.split(r"\s+\*?", ln.strip(), maxsplit=1)
    n = n.split("OneDrive/PX2/")[1]
    if "~$" in n:
        continue
    seen.add(n)
    f = CAD / n
    if not f.exists():
        ch[n] = {"before": h, "after": None}
    elif sha(f) != h:
        ch[n] = {"before": h, "after": sha(f)}
new = {str(f.relative_to(CAD)).replace("\\", "/"): {"before": None, "after": sha(f)} for d in ("Components", "Assemblies", "Fasteners") for f in (CAD / d).rglob("*.SLD*") if "~$" not in f.name and str(f.relative_to(CAD)).replace("\\", "/") not in seen}
rec = {"task": "HANDLE-EASY-CAD", "date": "2026-12-28", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "spec HANDLE-EASY-CAD, list docs/handles/fold/mill/plan/CHANGES.md",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-28_TENSIONER-CHAMFER-CAD_run2_round2.zip"}, "changed_files": ch, "new_files": new,
       "volumes_mm3": {k: {"before": a, "after": b, "mass_g": m} for k, (a, b, m) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(seen)}
(R / "data/cad_snapshots/2026-12-28_HANDLE-EASY-CAD.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(seen), "files;", sorted(ch), sorted(new))
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if "2026-12-28_HANDLE-EASY-CAD.json" not in s:
    a = '  "2026-12-28_TENSIONER-CHAMFER-CAD.json"'
    assert a in s
    s = s.replace(a, '  "2026-12-28_HANDLE-EASY-CAD.json": "not read yet: HANDLE-EASY-CAD change record (folding handle redrawn for easy milling: grip halves, woods, key, bow piece, bow body, links, lever, long pins, set screws, M6x20): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s meshes follow at the next CAD resync",\n' + a)
    f.write_text(s, encoding="utf-8", newline="\n")
f = R / "docs/procurement/shopping_list.csv"
s = f.read_bytes().decode("utf-8")
o = s
for a, b in (("M6x16, general fixing.", "M6x20, bow piece of the folding handle."), ("ISO 4762 M6x16 x3; 12.9 black; since 12-27 they hold the bow piece of the folding handle (three M6x16, as before on the old handle)", "ISO 4762 M6x20 x3; 12.9 black; they hold the bow piece of the folding handle (M6x16 until 12-28)"), ("vis BTR M6 x 16 12.9", "vis BTR M6 x 20 12.9"), ("M6x16 from the F04 kit.", "check that the kit has M6x20."), ("same three, now on HandleBowPiece", "same three, now on HandleBowPiece | HANDLE-EASY-CAD 12-28: M6x20 instead of M6x16"),
             ("Dowel Ø8 x 28 hardened (hinge pins B0 and B, HandlePinLong)", "Dowel Ø8 x 30 hardened with M5 pull thread (hinge pins B0 and B, HandlePinLong)"), ("8 m6 x 28, hardened and ground, DIN 6325.", "8 m6 x 30, hardened and ground, M5 thread at one end, DIN 7979 D (8 x 28 DIN 6325 until 12-28; price and link not read again)."),
             ("set screws M3x3 x4 and M3x5 x2, ISO 4026", "set screws, flat end, DIN 913 45H black: M2.5x3 x4, M2.5x4 x2, M3x3 x2, M3x4 x1 (HANDLE-EASY-CAD 12-28; they replace M3x3 x4 and M3x5 x2)"), ("six set screws hold the hinge pins", "nine set screws hold the hinge pins"), ("vis sans tête M3x3 M3x5", "vis sans tête bout plat DIN 913 M2.5x3 M2.5x4 M3x3 M3x4")):
    if b not in s:
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)
if s != o:
    f.write_bytes(s.encode("utf-8"))
print("shopping list", s != o)
