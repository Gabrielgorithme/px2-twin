import shutil
B=r"C:\PX2work\sw_jobs\DRYFIRE-PARTS-CAD\explore"
os.makedirs(B+r"\Components",exist_ok=True)
swApp.CloseDoc("Tensioner"); swApp.CloseDoc("Tensioner.SLDPRT")
shutil.copy2(r"C:\Users\gabri\OneDrive\PX2\Components\Tensioner.SLDPRT",B+r"\Components\Tensioner.SLDPRT")
src=open(r"C:\PX2work\wt2\w6\docs\cad\DRYFIRE-PARTS-CAD\tensioner_edit.py",encoding="utf8").read()
exec(compile(src,"tensioner_edit.py","exec"),globals())
with quiet():
    try: print(edit(B))
    finally:
        d=active_doc(); print(whats_wrong(d))
