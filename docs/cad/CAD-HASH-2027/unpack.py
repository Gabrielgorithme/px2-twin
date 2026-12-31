"""Step 1: unpack the archive of the CAD before SolidWorks 2027 and check it three ways (zip CRC, its .sha256 list, the hashes of the
12-30 read); check that today's CAD is the one of the 12-31 read; list the files that read did not measure one by one.

    python docs/cad/CAD-HASH-2027/unpack.py        # writes files.json beside this script
"""
import json
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import sha256  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

ARC = Path("C:/PX2work/_archive/SW2025_last/PX2_all_SolidWorks_files_before_2027.zip")
OUT = Path("C:/PX2work/sw_jobs/CAD-HASH-2027/before")
REC = REPO / "data/cad_sync/records"


def main():
    r30 = json.loads((REC / "2026-12-30_resyncriser.json").read_text(encoding="utf-8"))
    r31 = json.loads((REC / "2026-12-31_sw2027.json").read_text(encoding="utf-8"))
    f30, f31 = r30["cad_files"]["files"], r31["cad_files"]["files"]
    with zipfile.ZipFile(ARC) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        assert not any(".." in n or n.startswith("/") or ":" in n for n in names)
        crc = z.testzip()
        if not any(p.is_file() for p in OUT.rglob("*")):
            z.extractall(OUT)
    listed = {}
    for line in ARC.with_suffix(".sha256").read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            h, n = line.split(None, 1)
            listed[n.strip().lstrip("*").replace("\\", "/")] = h.lower()
    old = {str(p.relative_to(OUT)).replace("\\", "/"): sha256(p) for p in sorted(OUT.rglob("*")) if p.is_file()
           and not p.name.startswith("~$")}
    now = {k: sha256(S.PX2_DIR / k) for k in S.cad_file_list()}
    measured = {p["file"] for p in r31["parts"].values()} & {p["file"] for p in r30["parts"].values()}
    out = dict(
        archive=dict(zip_crc_bad=crc, in_zip=len(names), in_list=len(listed),
                     differ_from_list=sorted(k for k in set(old) | set(listed) if old.get(k) != listed.get(k))),
        read_1230=dict(n=len(f30), archive_differs=sorted(k for k in f30 if old.get(k) != f30[k]["sha256"]),
                       archive_only=sorted(set(old) - set(f30))),
        read_1231=dict(n=len(f31), today_differs=sorted(k for k in set(now) | set(f31) if now.get(k) != f31.get(k, {}).get("sha256"))),
        same_hash_1230_1231=sorted(k for k in f30 if f30[k]["sha256"] == f31.get(k, {}).get("sha256")),
        measured_in_read=sorted(measured & set(f30)),
        not_measured=sorted(set(f30) - measured),
        files={k: dict(before=f30.get(k, {}).get("sha256"), today=now[k]) for k in sorted(now)})
    (Path(__file__).parent / "files.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({k: (v if k != "files" else len(v)) for k, v in out.items() if k not in ("measured_in_read",)})
    print(len(measured), len(out["not_measured"]))


if __name__ == "__main__":
    main()
