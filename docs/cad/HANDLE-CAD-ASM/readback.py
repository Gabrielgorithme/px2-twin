"""After the last save: his files read from disk again. A. Handles in both positions, its mates, masses; PX2 in Load; hashes of every part and assembly file. Saves nothing -> scratch/readback.json."""
import hashlib
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
OLD = ("HandleSwivel", "TopHandle")
o = {}
for n in [x.GetTitle() for x in docs()]:
    swApp.CloseDoc(n)
H0 = json.load(open(r"C:/PX2work/wt2/w2/scratch/hash_before.json"))
at = lambda k: k if os.path.isabs(k) else os.path.join(ROOT, k)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
o["changed"] = {k: [v, sha(at(k))] for k, v in H0.items() if sha(at(k)) != v}
o["files"] = len(H0)
print("changed files", list(o["changed"]))
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
with quiet():
    for n in ("Folded", "Down"):
        d.ShowConfiguration2(n)
        o[n] = {"errors": wrong(d), "mass": mass(d), "fold": math.degrees(d.Parameter("Fold_A@Handle_Fold").SystemValue), "key_gap": d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3}
        print(n, o[n])
ms = mates(d)
o["mates"] = [(m["nom"], m["suppressed"], m["error"], [e["composant"] for e in m["entites"]]) for m in ms]
print(len(ms), "mates; suppressed or in error:", [m["nom"] for m in ms if m["suppressed"] or m["error"]], "| without a part:", [m["nom"] for m in ms if any(not e["composant"] for e in m["entites"])], "| on the old handle:", [m["nom"] for m in ms if any(str(e["composant"]).startswith(OLD) for e in m["entites"])])
top = components(d, top_only=True)
o["parts"] = {c.Name2: [c.GetSuppression2(), c.IsHidden(True), c.GetConstrainedStatus(), round(mass(c)["mass_g"], 2) if c.GetSuppression2() else 0] for c in top}
print("suppressed:", [k for k, v in o["parts"].items() if v[0] == 0], "hidden:", [k for k, v in o["parts"].items() if v[1]], "not fully held:", [k for k, v in o["parts"].items() if v[2] != 3 and v[0]])
print("sum of masses", round(sum(v[3] for v in o["parts"].values()), 2))
swApp.CloseDoc(d.GetTitle())
d = activate(open_doc(ASMS + r"\PX2.SLDASM"))
o["PX2"] = {"config": cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name, "errors": wrong(d), "mass": mass(d)}
print(o["PX2"])
c = comp("A. Slider-1")
print("A. Slider-1 held:", c.GetConstrainedStatus(), "handle at", comp("A. Handles-1").ReferencedConfiguration)
json.dump(o, open(r"C:/PX2work/wt2/w2/scratch/readback.json", "w"), indent=1)
swApp.CloseDoc(d.GetTitle())
print("open", len(docs()))
