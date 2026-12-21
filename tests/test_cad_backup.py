"""run2/coord/cad_backup.py: one zip per CAD state, never a deleted or overwritten zip (temp folders only)."""
import importlib.util
import os
import sys
import time
import zipfile
from pathlib import Path

_P = Path(__file__).resolve().parents[1] / "run2" / "coord" / "cad_backup.py"
_spec = importlib.util.spec_from_file_location("cad_backup", _P)
cb = importlib.util.module_from_spec(_spec)
sys.modules["cad_backup"] = cb
_spec.loader.exec_module(cb)


def _cad(tmp_path):
    cad = tmp_path / "PX2"
    (cad / "Components").mkdir(parents=True)
    (cad / "Components" / "Sear.SLDPRT").write_bytes(b"sear v1")
    (cad / "PX2.SLDASM").write_bytes(b"asm")
    return cad, {"cad_dir": str(cad), "cad_backup_folders": ["Components"]}


def test_unchanged_cad_reuses_the_zip(tmp_path):
    cad, s = _cad(tmp_path)
    ok, z1, reused = cb.backup_cad(s, "T1")
    assert ok and not reused and zipfile.ZipFile(z1).namelist()
    assert os.path.isfile(z1 + ".fp")
    ok, z2, reused = cb.backup_cad(s, "T2")
    assert ok and reused and z2 == z1
    assert len(list((cad / "_backups").glob("*.zip"))) == 1


def test_changed_cad_makes_a_new_zip_and_keeps_the_old(tmp_path):
    cad, s = _cad(tmp_path)
    _, z1, _ = cb.backup_cad(s, "T1")
    before = Path(z1).read_bytes()
    p = cad / "Components" / "Sear.SLDPRT"
    p.write_bytes(b"sear v2, edited")
    os.utime(p, (time.time() + 5, time.time() + 5))
    ok, z2, reused = cb.backup_cad(s, "T1")
    assert ok and not reused and z2 != z1 and z2.endswith("_round2.zip")
    assert Path(z1).read_bytes() == before
    assert "Components/Sear.SLDPRT" in zipfile.ZipFile(z2).namelist()
    assert cb.backup_cad(s, "T3")[1:] == (z2, True)


def test_old_zips_without_fp_are_never_reused_or_touched(tmp_path):
    cad, s = _cad(tmp_path)
    (cad / "_backups").mkdir()
    legacy = cad / "_backups" / "PX2_backup_2026-12-01_OLD_run2.zip"
    legacy.write_bytes(b"PK legacy")
    ok, z, reused = cb.backup_cad(s, "T1")
    assert ok and not reused and z != str(legacy)
    assert legacy.read_bytes() == b"PK legacy"


def test_given_fingerprint_is_used(tmp_path):
    cad, s = _cad(tmp_path)
    _, z1, _ = cb.backup_cad(s, "T1", fp="abc")
    # the CAD did not match "abc" after zipping, so no .fp: not reusable for that bogus value
    assert not os.path.isfile(z1 + ".fp")
    fp = cb.fingerprint(str(cad))
    _, z2, r2 = cb.backup_cad(s, "T2", fp=fp)
    assert not r2 and os.path.isfile(z2 + ".fp")
    assert cb.backup_cad(s, "T3", fp=fp)[1:] == (z2, True)


def test_no_cad_folder(tmp_path):
    assert cb.backup_cad({"cad_dir": str(tmp_path / "none")}, "T") == (True, "", False)
