"""Change record of this task: data/cad_snapshots/2026-12-29_POSTS-SCREWS-CAD.json with its line in classification.json.     python docs/cad/POSTS-SCREWS-CAD/records.py <scratch folder with hashes_after.txt, px2_old.json, px2_real.json>"""
import json
import sys
from pathlib import Path

HERE, W = Path(__file__).resolve().parent, Path(sys.argv[1])
R = HERE.parents[2]
rd = lambda p: {ln[66:].strip(): ln[:64] for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()}  # noqa: E731
old, new = rd(HERE / "hashes_before.txt"), rd(W / "hashes_after.txt")
assert not set(old) - set(new), "files gone"
diff, add = {n: dict(before=old[n], after=new[n]) for n in sorted(old) if old[n] != new[n]}, {n: new[n] for n in sorted(set(new) - set(old))}
assert not any(k in n for n in diff for k in ("NutV2", "Cam.", "Bearings")), list(diff)
runs = [json.loads(ln) for ln in (HERE / "real_runs.jsonl").open(encoding="utf-8")]
assert not any("FAILED" in r for r in runs)
vol, dims = {}, {}
for r in runs:
    for f, c in r.get("changes", {}).items():
        if c.get("volume_mm3") and f.endswith("PRT"):
            vol.setdefault(f, [c["volume_mm3"][0], None])[1] = c["volume_mm3"][1]
        if c.get("dims"):
            dims.setdefault(f, {}).update({k.rsplit("@", 1)[0]: v for k, v in c["dims"].items()})
px, was = (json.loads((W / f).read_text()) for f in ("px2_real.json", "px2_old.json"))
ch = {c: {k: [was[c]["clash_mm3"].get(k), px[c]["clash_mm3"].get(k)] for k in sorted(set(px[c]["clash_mm3"]) | set(was[c]["clash_mm3"]))
          if abs(was[c]["clash_mm3"].get(k, 0) - px[c]["clash_mm3"].get(k, 0)) > .02} for c in px}
rec = dict(task="POSTS-SCREWS-CAD", date="2026-12-29", label="simulated (read from the CAD, SolidWorks 2025, files opened again after the save)",
           approval="passed studies (POST-ONE-KIND, RISER-FLAT, FEWER-SCREWS, EAR-AND-NECK, BOLT-HINGE); 'Don't wait for me for CAD' (Gabriel 12-27)",
           backup=dict(before="PX2/_backups/PX2_backup_2026-12-28_OTHER-EDGES-CAD_run2_round2.zip"), changed_files=diff, new_files=add, unchanged_files=len(old) - len(diff),
           volumes_mm3=vol, changed_dimensions=dims,
           PX2=dict(errors={c: px[c]["errors"] for c in px}, parts={c: [was[c]["n"], px[c]["n"]] for c in px}, clash_mm3_changed_old_new=ch,
                    note="clash check run before the last two small saves (neck_edge.py takes 0.19 mm3 off each half of the middle arm; cam_pose.py saves PX2 again); places and errors read again after them"))
(R / "data/cad_snapshots/2026-12-29_POSTS-SCREWS-CAD.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
c = R / "data/cad_snapshots/classification.json"
s = c.read_bytes().decode("utf-8")
if "2026-12-29_POSTS-SCREWS-CAD.json" not in s:
    k = '  "2026-12-28_SMALL-EDITS-CAD.json":'
    assert s.count(k) == 1
    s = s.replace(k, '  "2026-12-29_POSTS-SCREWS-CAD.json": "not read yet: POSTS-SCREWS-CAD change record (limb posts on two pins, riser holes and flat, front limb holder 6 mm and cushion 2.3 taller, bolt hold bracket with its ear along the whole side and one screw fewer, M3 hinge, lower front pin in the body, middle arm one screw fewer and a thicker neck): SHA-256 before/after, volumes, dimensions, clashes; no drift row comes from it, the twin\'s mesh follows at CAD-RESYNC-BOW",\n' + k)
    json.loads(s)
    c.write_bytes(s.encode("utf-8"))
print(len(diff), "changed", list(add), json.dumps(vol, indent=0))
