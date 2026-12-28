"""HANDLE-EASY-CAD: CHANGE_LOG.md from the change record and proofs.json."""
import json
from pathlib import Path

H = Path(__file__).resolve().parent
rec = json.loads((H.parents[2] / "data/cad_snapshots/2026-12-28_HANDLE-EASY-CAD.json").read_text(encoding="utf-8"))
pr = json.loads((H / "proofs.json").read_text(encoding="utf-8"))
L = ["# HANDLE-EASY-CAD change log, 2026-12-28", "", "Authority: spec HANDLE-EASY-CAD, list `docs/handles/fold/mill/plan/CHANGES.md`. Record: `data/cad_snapshots/2026-12-28_HANDLE-EASY-CAD.json`.",
     "Way back: `OneDrive/PX2/_backups/PX2_backup_2026-12-28_TENSIONER-CHAMFER-CAD_run2_round2.zip`, the state right before this edit (2 files of `Materials` are not in it).", "", "| File (SHA-256, first 16) | Before | After |", "|---|---|---|"]
for k, v in {**rec["changed_files"], **rec["new_files"]}.items():
    L.append(f"| {k} | {(v['before'] or 'new')[:16]} | {v['after'][:16]} |")
L += ["", f"The other {rec['files_compared'] - len(rec['changed_files'])} files compared are unchanged, NutV2 included.", "", "| Part | Volume before, mm3 | after | Mass after, g |", "|---|---|---|---|"]
L += [f"| {k} | {v['before'] or 'not kept here'} | {v['after']} | {v['mass_g'] or ''} |" for k, v in rec["volumes_mm3"].items()]
L += ["", (H / "changes.md").read_text(encoding="utf-8").strip(), "", "## Proofs (`proofs.py`, tried on copies)", "", "| Part | Named dimension | Tried | Volume change, mm3 | Errors | Came back |", "|---|---|---|---|---|---|"]
for n, r in pr.items():
    for q in r.get("edit_test", {}).get("rows", []):
        L.append(f"| {n} | {q['dimension']} | {q['old']} -> {q['new']} | {q['volume_change_mm3']} | {len(q['errors'])} | {'yes' if q['came_back'] else 'NO'}{'' if q['ok'] else ', NOT OK'} |")
L += ["", "### flat_mill_check, best axis", "", "| Part | Axis | FAIL lines | Features |", "|---|---|---|---|"]
for n, r in pr.items():
    m = r.get("flat_mill")
    if m:
        L.append(f"| {n} | {m['best_axis']} | {len(m['fails'])} | {', '.join(sorted({i['feature'] + ' R' + str(i['radius_mm']) for i in m['fails']})) or '-'} |")
L += ["", "### patch_audit, features made since 12-28", ""]
for n, r in pr.items():
    if "patch_audit" in r:
        L += [r["patch_audit"].strip(), ""]
L += ["### sketch_quality", ""]
for n, r in pr.items():
    if "sketch_quality" in r:
        L += [r["sketch_quality"].strip(), ""]
(H / "CHANGE_LOG.md").write_text("\n".join(L).rstrip() + "\n", encoding="utf-8", newline="\n")
for n, r in pr.items():
    print(n, r.get("sketch_quality", "")[:230].split("\n")[0], "|", [q["dimension"] for q in r.get("edit_test", {}).get("rows", []) if not q["ok"]], r.get("edit_test", {}).get("error"), "|", r.get("patch_audit", "none")[:90])
