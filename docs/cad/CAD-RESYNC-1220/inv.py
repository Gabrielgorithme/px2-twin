import hashlib, json, os, sys
root = sys.argv[1]; out = sys.argv[2]; res = {}
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if not d.startswith('_archive') and d != '_backups']
    for f in fn:
        if f.lower().endswith(('.sldprt', '.sldasm', '.slddrw', '.step', '.stp')):
            p = os.path.join(dp, f); st = os.stat(p)
            key = os.path.relpath(p, root).replace(os.sep, '/')
            res[key] = [st.st_size, int(st.st_mtime), hashlib.sha256(open(p, 'rb').read()).hexdigest()]
json.dump(res, open(out, 'w', newline='\n'), indent=0); print(len(res))
