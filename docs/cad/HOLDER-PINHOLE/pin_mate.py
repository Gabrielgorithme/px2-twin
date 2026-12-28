"""HOLDER-PINHOLE, third edit: the two mates that set how far the pin stands out (HolderDowel1/2_OutOfFace) were on in Load only, so in Preload nothing held the pins along their axis.
Switched on in Preload too; saved only if nothing moves by more than 0.001 mm in either configuration. Run in SolidWorks (sw_run_script), no document open."""
import hashlib
import zipfile

ROOT = "C:/Users/gabri/OneDrive/PX2"
REL = "Assemblies/A. Riser.SLDASM"
NAMES = [f"HolderDowel{n}_{k}" for n in (1, 2) for k in ("InHole", "OutOfFace")]
assert not docs(), len(docs())
sha = lambda: hashlib.sha256(open(ROOT + "/" + REL, "rb").read()).hexdigest()  # noqa: E731
with zipfile.ZipFile(ROOT + "/_backups/PX2_backup_2026-12-27_HOLDER-PINHOLE_run2.zip") as z:
    assert hashlib.sha256(z.read(REL)).hexdigest() == sha(), "not the backed-up file"
result = {"before": sha()}
with quiet():
    a = open_doc(ROOT + "/" + REL)
    activate(a)
    place = lambda: {c.Name2: [v * 1e3 for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]] for c in components(a)}  # noqa: E731
    state_ = lambda: {n: bool(feature(a, n).IsSuppressed()) for n in NAMES}  # noqa: E731

    def show(c):
        a.ShowConfiguration2(c)
        a.EditRebuild3()

    start = cast(a.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    was = {}
    for c in ("Load", "Preload"):
        show(c)
        was[c] = place()
    for n in NAMES:
        f = feature(a, n)
        if f.IsSuppressed():
            assert f.SetSuppression2(1, 1, None), n                       # on, this configuration
    a.EditRebuild3()
    for c in ("Load", "Preload"):
        show(c)
        far = max(max(abs(x - y) for x, y in zip(v, was[c][k])) for k, v in place().items())
        result[c] = dict(wrong=whats_wrong(a), suppressed=state_(), largest_move_mm=round(far, 5), parts=len(was[c]))
        assert not result[c]["wrong"] and not any(result[c]["suppressed"].values()) and far < 0.001, result
    show(start)
    result["saved"] = save_verified(a)
swApp.CloseAllDocuments(True)
result["after"], result["open"] = sha(), len(docs())
