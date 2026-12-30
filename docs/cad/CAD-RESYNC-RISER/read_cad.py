"""CAD-RESYNC-RISER: the cad_sync read and guard (tools/cad_sync.py, unchanged). The assembly STEP goes into the repo, nothing into his
folder; the Preload places are kept for every part, not only the rear pads (HANDLE-LIP-CAD moved the right cam assembly there).

    python docs/cad/CAD-RESYNC-RISER/read_cad.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402


OUT = REPO / "data" / "cad_exports" / "2026-12-30_CAD-RESYNC-RISER_raw"
OUT.mkdir(exist_ok=True, parents=True)
_read = cs.sw_export_and_read


def _all(asm):
    asm.ShowConfiguration2("Preload")
    now = S.cast(S.cast(asm.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
    assert now == "Preload", now
    out = {}
    for c in S.cast(asm, "IAssemblyDoc").GetComponents(False) or ():
        c = S.cast(c, "IComponent2")
        if not c.IsSuppressed():
            out[c.Name2] = S._transform(c)
    return out


S.preload_places = lambda asm, names: _all(asm)
cs.sw_export_and_read = lambda *a, **k: _read(*a, **{**k, "step_dir": OUT})
sys.exit(cs.main(["cosmetic", "--no-mesh", "--task", "CAD-RESYNC-RISER", "--tag", "resyncriser"]))
