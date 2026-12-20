import hashlib, json, os, sys, zipfile
ROOT = r"C:/Users/gabri/OneDrive/PX2"
def inv():
    out = {}
    for dp, dn, fn in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT).replace("\\", "/")
        if rel.split("/")[0] in ("_archive", "_backups", "_archive_run1"):
            dn[:] = []; continue
        for f in fn:
            if f.startswith("~$") or not f.upper().endswith((".SLDPRT", ".SLDASM", ".SLDDRW")):
                continue
            p = os.path.join(dp, f)
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            st = os.stat(p)
            out[(rel + "/" + f).lstrip("./")] = [st.st_size, st.st_mtime, h]
    return out
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "zip":
        z = ROOT + "/_archive/SLOT-TBONE_before_2026-12-20.zip"
        assert not os.path.exists(z)
        files = ["Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT", "Assemblies/A. Slider.SLDASM"]
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in files:
                zf.write(ROOT + "/" + f, f)
        with zipfile.ZipFile(z) as zf:
            print("testzip", zf.testzip(), [(i.filename, i.file_size) for i in zf.infolist()])
        print(z, hashlib.sha256(open(z, "rb").read()).hexdigest())
    else:
        d = inv(); json.dump(d, open(sys.argv[2], "w", newline="\n"), indent=0)
        print(len(d), "files")
        if len(sys.argv) > 3:
            a = json.load(open(sys.argv[3]))
            for k in sorted(set(a) | set(d)):
                if a.get(k, [0,0,0])[2] != d.get(k, [0,0,0])[2] or a.get(k, [0,0,0])[1] != d.get(k, [0,0,0])[1]:
                    print("CHANGED", k, (a.get(k) or [None]*3)[2], "->", (d.get(k) or [None]*3)[2])
