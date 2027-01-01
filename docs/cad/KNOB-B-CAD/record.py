"""KNOB-B-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and the CAD folder given; writes only in the repository.

    python docs/cad/KNOB-B-CAD/record.py <CAD folder>"""
import hashlib, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path(sys.argv[1])
old = {l[66:].strip().lstrip("*").removeprefix("./"): l[:64] for l in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines()}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
GONE = {f"Fasteners/M8/{n}.SLDPRT" for n in ("M8 Nut", "M8 Washer", "M8x12 Shoulder")}
assert {n for n in old if not (CAD / n).exists()} == GONE
for n in GONE:
    assert sha(CAD / "_archive/KNOB-B-CAD_2027-01-01" / n) == old[n]
ch = {n: {"before": h, "after": sha(CAD / n)} for n, h in old.items() if n not in GONE and sha(CAD / n) != h}
assert set(ch) == {"Assemblies/A. Handles.SLDASM", "Components/CableKnob.SLDPRT", "Components/Tensioner.SLDPRT", *(f"Components/Strings/{c}Cable{s}_ext.SLDPRT" for c in ("Load", "Preload") for s in "MP")}, sorted(ch)
N = "2027-01-01_KNOB-B-CAD.json"; NEW = "Fasteners/M6/M6x10 Countersunk.SLDPRT"
rec = {"task": "KNOB-B-CAD", "date": "2027-01-01", "label": "simulated (read from the CAD, SolidWorks 2027)", "approval": "Gabriel 2026-12-31: knob B, \"Goes into CAD\"; the drawn cables on his remark of the same day; spec run2/specs/KNOB-B-CAD.md",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-31_CAD-HASH-2027_run2.zip"}, "changed_files": ch, "new_files": {NEW: sha(CAD / NEW)},
       "moved_files": {n: "_archive/KNOB-B-CAD_2027-01-01/" + n for n in sorted(GONE)},
       "knob": {"axis_B_mm": [[-190.4868, 38.5], [-190.4868, -38.6]], "groove_mid_z_B": 21.0, "groove_floor_D": {"Default": 16.6, "configurations": [17.0, 17.4, 17.8, 18.2, 18.6, 19.0]}, "top_z_B": 23.5, "spigot_D": 13.0, "play_limit_mm": 0.02},
       "cables": {"eye_z_B": {"before": 20.0, "after": 21.0}, "eye_centreline_R": {"before": 7.48, "after": 9.78}, "throat_mm": {"before": 14.0, "after": 23.5}},
       "volumes_mm3": {"Tensioner": {"before": 28526.92, "after": 28001.814, "mass_g": 78.69}, "CableKnob": {"after": 1637.6}, "M6x10 Countersunk": {"after": 402.05}},
       "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / N).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if N not in s:
    a = '  "2026-12-30_TENSIONER-EDGE-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "%s": "not read yet: KNOB-B-CAD change record (Tensioner, CableKnob, A. Handles, four cables; M6x10 in, M8 shoulder screw, washer and nut out): SHA-256 before/after, knob and cable places, volumes; no drift row comes from it, the twin\'s mesh follows at the next CAD resync",\n' % N + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch))
