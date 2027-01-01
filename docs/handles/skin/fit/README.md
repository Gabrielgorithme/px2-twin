# How `../master.json` was found
Working scripts as run on 2027-01-01, kept as the record. They read and write `scratch/skin/`: copy them there, with the meshes of `../mesh.py` in `scratch/skin/m/base`. The result is the `master.json` beside this folder; nothing else needs these files.
1. `prep.py`: points and normals of today's faces. 2. `final.py 6,4,.5,12,4,20,15,6,8 1.5 2 1`: the patch, every section a pure bulge. 3. `tojson.py <pkl> master.json 0.8`.
