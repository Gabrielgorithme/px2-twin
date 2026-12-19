"""CAD-STALE part 1: build data/cad_sync/derived.json, the manifest of derived geometry files.

One row per derived file that the studies or the twin load: the CAD file(s) it was read from (relative to the CAD
folder), each file's SHA-256 and mtime at extraction, the read date and the task.

Back-fill of files read before CAD-STALE (no per-file hash was kept then): a CAD file whose mtime is not later than
the read time cannot have changed since the read, so its present hash IS its hash at the read ("basis: CAD not saved
since the read"). A CAD file saved after the read gets sha256 "unknown" (and lists as stale). Read times are the
recorded ones (STEP export time of a cad_sync read, a time in a report), else the start of the read's day
(conservative: any save that day makes the source unknown).

Files re-extracted by CAD-STALE carry their own "source" block (hash taken by the read-back itself): copied as is.

    python docs/cad/CAD-STALE/build_manifest.py [--cad <CAD folder>]
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import MANIFEST, cad_dir, sha256  # noqa: E402

REC = REPO / "data" / "cad_sync" / "records"
STEP = "STEP/"


def _ts(s: str) -> float:
    return _dt.datetime.fromisoformat(s).timestamp()


def record_read_time(rec_path: Path, cad: Path) -> str:
    r = json.loads(rec_path.read_text(encoding="utf-8"))
    p = (r.get("step") or {}).get("path")
    if p:
        q = cad / "STEP" / Path(p).name
        if q.exists():
            return _dt.datetime.fromtimestamp(q.stat().st_mtime).strftime("%Y-%m-%dT%H:%M")
    return r["date"] + "T00:00"


def src(cad: Path, rel: str, read_at: str) -> dict:
    p = cad / rel
    if not p.is_file():
        return {"cad": rel, "sha256": "unknown", "mtime": None, "why": "CAD file not found when the manifest was built"}
    m = p.stat().st_mtime
    mt = _dt.datetime.fromtimestamp(m).strftime("%Y-%m-%d %H:%M")
    if m <= _ts(read_at) + 59:
        return {"cad": rel, "sha256": sha256(p), "mtime": mt, "basis": f"CAD not saved since the read ({read_at})"}
    return {"cad": rel, "sha256": "unknown", "mtime": None,
            "why": f"no hash kept at the read ({read_at}); CAD saved since ({mt})"}


def rec_files(name: str) -> list[str]:
    r = json.loads((REC / name).read_text(encoding="utf-8"))
    return sorted({p["file"] for p in r["parts"].values() if p.get("file")})


C = "Components/"


def rows(cad: Path) -> list[dict]:
    rt17 = record_read_time(REC / "2026-12-17_limbpath.json", cad)
    rt14b = record_read_time(REC / "2026-12-14_safesource.json", cad)
    R = []

    def row(derived, what, task, read_at, files, readers, **kw):
        R.append(dict(derived=derived, what=what, task=task, read_on=read_at,
                      sources=[src(cad, f, read_at) for f in files], readers=readers, **kw))

    # ---- the report's 14 sources (docs/incident_stale_geom/REPORT.md section 3) ----
    row("docs/cad/CAD-D3/trigL_faces_after.json", "TriggerLeft planar faces (trigger outline), model mm", "CAD-D3",
        "2026-12-03T17:14", [C + "TriggerLeft.SLDPRT"],
        ["docs/trigger_hw/hw_geom.py trigger_faces() (until CAD-STALE)", "docs/cad/CAD-D3/check_readback.py",
         "docs/sear_cad/edits_card.py (SEAR-CAD branch)"],
        superseded_by="docs/cad/CAD-STALE/trigL_faces_2026-12-19.json")
    row("data/cad_snapshots/2026-11-30_trigger_zone_envelope.json",
        "frame plate silhouettes in the trigger zone (frame B)", "CAD-00", "2026-11-30T00:00",
        [C + "SliderBody_MidPlateV2.SLDPRT", C + "SliderBody_OutPlateV2.SLDPRT", C + "SliderBody_MidPlate2.SLDPRT",
         C + "TriggerSpringSupport.SLDPRT", C + "Tensioner.SLDPRT", C + "HandleLeft.SLDPRT"],
        ["docs/trigger_hw/hw_geom.py plates() (until CAD-STALE)", "px2_twin/core/drift.py (dated drift reference)",
         "docs/trigger_v2/*, docs/trigger_v3/* (Run 1 studies)"],
        superseded_by="docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json")
    row("docs/trigger_fix/trigfix_spec.json#profiles_rel_B.sear",
        "sear body + nose dowel rings and the roller (rest pose, relative to the sear pivot)", "TRIG-FIX",
        "2026-12-03T00:00", [C + "Sear.SLDPRT", C + "SearRoller.SLDPRT"],
        ["docs/trigger_hw/hw_geom.py sear_B(), sear_vs_nut_B(), roller_B()",
         "px2_twin/sims/latch_contact/test_trigfix.py (TRIG-FIX's own design, historical)"],
        derived_part="docs/trigger_fix/trigfix_spec.json",
        superseded_by="docs/cad/CAD-STALE/sear_rest_2026-12-19.json (sear body, roller); sear_vs_nut_B() still reads "
                      "this spec and refuses while the Sear is behind it")
    R.append(dict(derived="data/cad_sync/reference.json", what="cad_sync guard reference (per part: mass, bores, box, "
                  "placement)", task="CAD-SYNC .. LIMB-TWIN", read_on="per part (its source record)",
                  readers=["tools/cad_sync.py guard", "tests/test_cad_sync.py"], sources=_reference_sources(cad),
                  note="a reviewer's file: CAD-STALE does not accept parts into it; the accept commands are in "
                       "docs/handoffs/CAD-STALE.md"))
    row("data/meshes/px2_2026-12-14", "the twin's 3D mesh set and FE part map (p2_pick build)", "TWIN-MESH", rt14b,
        rec_files("2026-12-14_safesource.json"), ["px2_twin/web/3d (p2_pick)", "tools/fe display maps"])
    row("data/meshes/px2_2026-12-17", "the twin's 3D mesh set and FE part map (p2_sized, front page)", "LIMB-TWIN",
        rt17, rec_files("2026-12-17_limbpath.json"), ["px2_twin/web/3d (p2_sized)", "tools/fe display maps"])
    row("docs/fe/inputs/SliderBody_MidPlate2_frameB.step", "plate STEP copy for FE-COCK fields", "FE-COCK",
        "2026-12-09T00:00", [C + "SliderBody_MidPlate2.SLDPRT"], ["docs/fe/cocking/fe_cock.py", "docs/fe/fe_move/geom1212.py", "docs/fe/fe_move/geom1217.py"])
    row("docs/fe/inputs/SliderBody_OutPlateV2_frameB.step", "plate STEP copy for FE-COCK fields", "FE-COCK",
        "2026-12-09T00:00", [C + "SliderBody_OutPlateV2.SLDPRT"], ["docs/fe/cocking/fe_cock.py", "docs/fe/fe_move/geom1212.py", "docs/fe/fe_move/geom1217.py"])
    row("docs/fe/inputs/Tensioner.step", "Tensioner STEP copy (TENS-ROOT2 FE recipe)", "FE-CCX step 0",
        "2026-12-04T12:27", [C + "Tensioner.SLDPRT"], ["docs/tens_root/sync_fe.py", "TENS-ROOT2 recipe"])
    row("docs/fe/inputs/TriggerLeft.step", "TriggerLeft STEP copy (FE-TRIG)", "FE-CCX step 0", "2026-12-04T17:48",
        [C + "TriggerLeft.SLDPRT"], ["docs/fe/trig/geom.py"])
    row("docs/fe/inputs/TriggerRight.step", "TriggerRight STEP copy (FE-TRIG)", "FE-CCX step 0", "2026-12-04T17:48",
        [C + "TriggerRight.SLDPRT"], ["docs/fe/trig/geom.py"])
    row("docs/sear_bush/searbush_asbuilt_spec.json", "latch twin spec: contact outlines, pivots, springs, stop bolt",
        "SEAR-BUSH", "2026-12-16T11:07",
        [C + "TriggerLeft.SLDPRT", C + "Sear.SLDPRT", C + "SearRoller.SLDPRT", C + "TriggerSpring.SLDPRT",
         C + "TriggerPlunger.SLDPRT", C + "SafetyStopBolt.SLDPRT", C + "NutV2.SLDPRT"],
        ["px2_twin/sims/latch_contact (per-build specs)", "docs/sear_bush/*"])
    row("data/string_spec.json", "sized strings: diameters, offsets, masses", "STR-SIZE", "2026-12-10T00:00",
        [C + "Strings/" + n for n in ("LoadPrimaryString_ext.SLDPRT", "PreloadPrimaryString_ext.SLDPRT",
                                      "LoadCableP_ext.SLDPRT", "LoadCableM_ext.SLDPRT", "PreloadCableP_ext.SLDPRT",
                                      "PreloadCableM_ext.SLDPRT")],
        ["px2_twin/core/string_model.py", "px2_twin/core/string_seat.py", "px2_twin/api/server.py"])
    row("docs/sear_chk/cad_profiles.json", "sear plate profiles (S12, close sweep)", "SEAR-CHK", "2026-12-16T14:47",
        [C + "Sear.SLDPRT"], ["docs/sear_chk/*", "docs/sear_7075*/*"])
    row("data/cad_snapshots/2026-12-03_CAD-D1_nut.json", "frozen D2 nut (NutV2) seat geometry", "CAD-D1",
        "2026-12-03T00:00", [C + "NutV2.SLDPRT"], ["px2_twin/core/string_seat.py"])
    row("data/limb_path", "limb path (STR-REPOSE crown + TPU pad) the limbs were drawn from", "LIMB-PATH",
        "2026-12-17T03:44", [C + "25mm Limb.SLDPRT", C + "25mm Limb Preload.SLDPRT"],
        ["LIMB-TWIN FE-LIMB re-solve", "px2_twin limb display"])
    row("data/cad_exports/2026-12-14_TWIN-MESH_cam", "cam mass properties (TWIN-MESH)", "TWIN-MESH", rt14b,
        [C + "LeftCam.SLDPRT", C + "MirrorLeftCam.SLDPRT"], ["px2_twin/core/masses.py (cad_export auto)"])
    # ---- other loaders found by grep (twin and shared study loaders) ----
    row("docs/cad/CAD-STR/string_geometry.json", "string paths round the cams and knobs (Load configuration)",
        "CAD-STR", "2026-12-04T00:00",
        [C + "Strings/LoadPrimaryString_ext.SLDPRT", C + "Strings/LoadCableP_ext.SLDPRT"],
        ["px2_twin/api/server.py (TWIN-GAB4 strings round the cams and knobs)"])
    row("data/cad_snapshots/2026-12-01_cam_grooves_hooks.json", "cam grooves and string hooks", "CAD-11",
        "2026-12-01T00:00", [C + "LeftCam.SLDPRT"], ["px2_twin/core/string_seat.py", "px2_twin/core/validation.py"])
    row("data/cad_snapshots/2026-12-01_asbuilt.json", "as-built latch polygons, nut pivot, strings and pins", "CAD-02",
        "2026-12-01T00:00", [C + "NutV2.SLDPRT", C + "Sear.SLDPRT", C + "TriggerLeft.SLDPRT"],
        ["px2_twin/sims/latch_contact", "px2_twin/sims/bolt/design.py", "px2_twin/core/drift.py"],
        pinned="drift's and the latch twin's dated as-built reference (12-01); drift compares it with the CAD itself")
    row("data/cad_snapshots/2026-11-29_baseline.json", "the twin's CadSnapshot layer", "CAD baseline",
        "2026-11-29T00:00", ["Assemblies/PX2.SLDASM"], ["px2_twin/core/validation.py", "px2_twin presets"],
        pinned="frozen file (DESIGN_LOCK section 1: frozen files stay frozen)")
    row("data/cad_exports/2026-11-30_v1", "CAD-01 export pack: transforms, meshes, mass properties", "CAD-01",
        "2026-11-30T00:00", ["Assemblies/PX2.SLDASM"], ["px2_twin/core/drift.py"],
        pinned="drift's dated export pack (11-30): drift reads it as the reference it reports drift against")
    # ---- re-extracted by CAD-STALE (hash taken by the read-back itself) ----
    for f in sorted((REPO / "docs" / "cad" / "CAD-STALE").glob("*_2026-12-19.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        s = d.get("source") if isinstance(d, dict) else None
        if not s:
            continue
        R.append(dict(derived=str(f.relative_to(REPO)).replace("\\", "/"), what=s["what"], task="CAD-STALE",
                      read_on=s["read_on"], sources=s["files"], readers=s.get("readers", [])))
    return R


def _reference_sources(cad: Path) -> list[dict]:
    ref = json.loads((REPO / "data" / "cad_sync" / "reference.json").read_text(encoding="utf-8"))
    times: dict[str, str] = {}
    out: dict[str, dict] = {}
    for k, v in sorted(ref["parts"].items()):
        f = v.get("file")
        if not f:
            continue
        s = v.get("source", "")
        rec = None
        if s.startswith("data/cad_sync/records/"):
            rec = REPO / s.split()[0]
        else:
            tok = s.split()
            if len(tok) >= 2:
                cand = REC / f"{tok[0]}_{tok[1]}.json"
                rec = cand if cand.exists() else None
        if rec is not None and rec.exists():
            t = times.setdefault(str(rec), record_read_time(rec, cad))
        else:
            t = (s[:10] if s[:4] == "2026" else "2026-12-05") + "T00:00"
        cur = src(cad, f, t)
        cur["parts"] = [k]
        if f in out:  # several reference entries share a file (mirror instances): keep the oldest read
            out[f]["parts"].append(k)
            if out[f]["sha256"] != "unknown" and cur["sha256"] == "unknown":
                cur["parts"] = out[f]["parts"]
                out[f] = cur
        else:
            out[f] = cur
    return list(out.values())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cad")
    a = ap.parse_args()
    cad = cad_dir(a.cad)
    man = {"about": "CAD-STALE (2026-12-19): every derived geometry file the studies or the twin load, with the CAD "
                    "file(s) it was read from and each file's SHA-256 and mtime at extraction ('unknown' = no hash kept "
                    "and the CAD was saved since: stale). Built by docs/cad/CAD-STALE/build_manifest.py; checked by "
                    "python -m px2_twin.cad_stale. A task that re-extracts a file updates its row (hash at its read).",
           "scope": "Loaded files only. Snapshots under data/cad_snapshots/ that no code loads are dated change logs "
                    "(data/cad_snapshots/classification.json says what each one is) and have no row.",
           "built": _dt.date.today().isoformat(), "rows": rows(cad)}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(man, fh, indent=1)
        fh.write("\n")
    print(f"{MANIFEST.relative_to(REPO)}: {len(man['rows'])} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
