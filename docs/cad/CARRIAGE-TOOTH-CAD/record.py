"""CARRIAGE-TOOTH-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and his files; writes only in the repository."""
import hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path("C:/Users/gabri/OneDrive/PX2")
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
old = {l[66:]: l[:64] for l in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines()}
now = {f.relative_to(CAD).as_posix(): sha(f) for d in ("Assemblies", "Components", "Fasteners", "Bearings", "Materials") for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
assert set(now) == set(old), set(now) ^ set(old)
ch = {n: {"before": h, "after": now[n]} for n, h in old.items() if now[n] != h}
assert set(ch) == {"Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT"}, sorted(ch)
N = "2026-12-29_CARRIAGE-TOOTH-CAD.json"
rec = {"task": "CARRIAGE-TOOTH-CAD", "date": "2026-12-29", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "geometry for margin without asking (Gabriel 12-21); spec run2/specs/CARRIAGE-TOOTH-CAD.md",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-29_HANDLE-LIP-CAD_run2_round2.zip"}, "changed_files": ch,
       "volumes_mm3": {"PlateSliderV3": {"before": 1066.37, "after": 1063.554, "mass_g": 2.989}, "PlateSliderV3_M": {"before": 1021.164, "after": 1018.35, "mass_g": 2.862}},
       "places_abs_y_mm": {"tooth_outer_face": {"before": 6.0, "after": 5.9}, "string_round_centre": 4.5, "tooth_inner_face": 4.0, "folding_pocket_floor": 6.15}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / N).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if N not in s:
    a = '  "2026-12-29_CARRIAGE-TAPE-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "%s": "not read yet: CARRIAGE-TOOTH-CAD change record (carriage plates: 0.10 off the tooth\'s outer face, |y| 6.00 to 5.90, the string\'s round where it was): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s mesh follows at CAD-RESYNC-BOW",\n' % N + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch))
