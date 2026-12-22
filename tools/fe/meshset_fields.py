"""TWIN-FE-PICK (12-19): a mesh set's own FE field mapping, for a build the main export does not cover.

`tools/fe/twin.export_all` maps every registered study onto ONE mesh set: the design build p2_sized's
(px2_2026-12-17 since LIMB-TWIN). p2_pick and p2_pick_strbal are drawn on px2_2026-12-14 (LIMB-TWIN decision 15),
so all their fields read stale. This writes, next to each field, the export that was made ON that other mesh set:

    data/fe_fields/<part_dir>/<mesh_set>/<case>.json  (+ every per-part file it names)

taken from the last commit where `export_all` targeted that set (git, read-only: `git show <rev>:<path>`). Each meta
is checked to carry the mesh set's current px2.glb SHA-256, so a field is only ever shown on the mesh it was mapped
onto. `fe_fields.discover_fe_fields` uses the variant when the main field is stale on the active set.

The accuracy tag the registry gave that field at <rev> is written into the variant meta ("accuracy"), and the variant
never inherits today's registry tag (today's tags describe today's study on the 12-17 part). Moving textures
(mv_*, top level) are content-named and must still be in the tree; they are checked, not copied.

    python -m tools.fe.meshset_fields --rev c3d7971e --mesh-set px2_2026-12-14 [--check]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from px2_twin.twin.fe_light import light_level

REPO = Path(__file__).resolve().parents[2]
FIELDS = REPO / "data" / "fe_fields"
MESHES = REPO / "px2_twin" / "web" / "3d" / "meshes"


def _git(*args: str, text: bool = True):
    r = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=text, **({"encoding": "utf-8"} if text else {}))
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout


def _per_part_refs(meta: dict) -> list[str]:
    """File names a field meta points at inside its own part folder (the moving textures live at the top level)."""
    out = [v for v in (meta.get("files") or {}).values() if isinstance(v, str)]
    if meta.get("display_mesh"):
        out.append(meta["display_mesh"])
    for b in (meta.get("scaling") or {}).get("basis") or []:
        if isinstance(b, dict):
            out += [b[k] for k in ("tensor_f16", "dmesh_tensor_f16") if b.get(k)]
    return out


def _registry_accuracy_at(rev: str) -> dict:
    from px2_twin.twin.fe_fields import registry_accuracy

    with tempfile.TemporaryDirectory(dir=REPO / "scratch" if (REPO / "scratch").is_dir() else None) as td:
        t = Path(td)
        (t / "manifest.d").mkdir()
        for p in _git("ls-tree", "-r", "--name-only", rev, "data/fe_fields/manifest.json", "data/fe_fields/manifest.d").split():
            (t / p[len("data/fe_fields/"):]).write_bytes(_git("show", f"{rev}:{p}", text=False))
        return registry_accuracy(t)


def materialize(rev: str, mesh_set: str, check_only: bool = False) -> dict:
    glb_sha = hashlib.sha256((MESHES / mesh_set / "px2.glb").read_bytes()).hexdigest()
    tree = {}
    for line in _git("ls-tree", "-r", rev, "data/fe_fields").splitlines():
        info, path = line.split("\t", 1)
        tree[path] = info.split()[2]
    acc = _registry_accuracy_at(rev)
    written, problems = [], []
    for path in sorted(tree):
        parts = path.split("/")
        if len(parts) != 4 or not path.endswith(".json") or parts[2].startswith(("_", ".")) or parts[3].startswith("dmesh_"):
            continue
        part_dir, name = parts[2], parts[3]
        try:
            meta = json.loads(_git("show", f"{rev}:{path}"))
        except ValueError:
            continue
        if not isinstance(meta, dict) or meta.get("format") != "px2.fe_field":
            continue
        fid = f"{part_dir}/{Path(name).stem}"
        if meta.get("mesh_set") != mesh_set or meta.get("glb_sha256") != glb_sha:
            problems.append(f"{fid}: exported on {meta.get('mesh_set')} / {str(meta.get('glb_sha256'))[:12]}, not {mesh_set} / {glb_sha[:12]}")
            continue
        refs = _per_part_refs(meta)
        dm = meta.get("display_mesh")
        if dm:
            dmeta = json.loads(_git("show", f"{rev}:data/fe_fields/{part_dir}/{dm}"))
            if dmeta.get("glb_sha256") not in (None, glb_sha):
                problems.append(f"{fid}: display mesh {dm} stamped for another mesh")
                continue
            refs += [v for v in (dmeta.get("files") or {}).values() if isinstance(v, str)]
        missing = [r for r in refs if f"data/fe_fields/{part_dir}/{r}" not in tree]
        sc = meta.get("scaling") or {}
        if sc.get("mode") == "moving":
            for v in (sc.get("files") or {}).values():
                if isinstance(v, str) and not (FIELDS / v).is_file() and not (FIELDS / part_dir / v).is_file():
                    missing.append(f"(top level) {v}")
        if missing:
            problems.append(f"{fid}: missing {missing}")
            continue
        tag = acc.get((meta["part"], meta.get("load_case", Path(name).stem)))
        if tag and not meta.get("accuracy"):
            meta["accuracy"] = tag
        meta["mesh_set_variant"] = {
            "mesh_set": mesh_set, "source": f"git {rev}:{path}",
            "why": "export_all's mapping of this study onto this mesh set, kept for the builds drawn on it "
                   "(TWIN-FE-PICK; LIMB-TWIN decision 15 moved the main export to p2_sized's set)",
        }
        out_dir = FIELDS / part_dir / mesh_set
        written.append(fid)
        if check_only:
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / name).write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8", newline="\n")
        for r in sorted(set(refs)):
            (out_dir / r).write_bytes(_git("show", f"{rev}:data/fe_fields/{part_dir}/{r}", text=False))
        if dm and not meta.get("light_level"):  # DMESH-LITE-PEAK: a field exported before the block existed
            meta["light_level"] = light_level(out_dir, meta, base_dir=FIELDS)
            (out_dir / name).write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8", newline="\n")
    return {"rev": rev, "mesh_set": mesh_set, "glb_sha256": glb_sha, "written": written, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--rev", required=True)
    ap.add_argument("--mesh-set", required=True)
    ap.add_argument("--check", action="store_true", help="report only, write nothing")
    a = ap.parse_args(argv)
    r = materialize(a.rev, a.mesh_set, a.check)
    print(f"{len(r['written'])} fields {'checked' if a.check else 'written'} for {a.mesh_set} from {a.rev}")
    for p in r["problems"]:
        print("  refused:", p)
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
