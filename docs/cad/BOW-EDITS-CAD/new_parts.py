"""New files, made once under ROOT: the block magnet (magnet_part.py) and the lever pivot (BODY-PINS' pivot_pin_edit.py). Sent with sw_run_script after setting ROOT."""
REPO = "C:/PX2work/wt2/w4/"
close_own(discard=True)
assert not docs(), [d.GetPathName() for d in docs()]
_g = dict(globals(), REPO=REPO)
exec(open(REPO + "docs/cad/BOW-EDITS-CAD/magnet_part.py", encoding="utf-8").read(), _g)
with quiet(check_dialogs=False):
    print(_g["make"](ROOT))
_p = dict(globals(), REPO=REPO)
exec(open(REPO + "docs/cad/BODY-PINS/pivot_pin_edit.py", encoding="utf-8").read(), _p)
with quiet(check_dialogs=False):
    print(_p["edit"](ROOT))
    print(save_verified(open_doc(ROOT + "/" + _p["NEW"])))
close_own(discard=True)
print([d.GetPathName() for d in docs()])
