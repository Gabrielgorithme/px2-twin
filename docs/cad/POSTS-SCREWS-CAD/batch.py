"""The edits in order, each saved before the next (sw_run_script). ROOT, LOG, SAVE and PART (names of the steps to run) are set by the caller; a failure ends the batch."""
_D = "docs/cad/POSTS-SCREWS-CAD/"
STEPS = [("posts holes", "posts_edit.py", {"STAGE": "holes"}), ("riser holes", "riser_edit.py", {"STAGE": "holes"}), ("pin", "pin_part.py", None),
         ("riser asm mates", "riser_asm_edit.py", {"STAGE": "mates"}), ("riser asm hardware", "riser_asm_edit.py", {"STAGE": "hardware"}),
         ("riser shape", "riser_edit.py", {"STAGE": "shape", "MATES_MOVED": True}), ("riser front", "riser_edit.py", {"STAGE": "front", "MATES_MOVED": True}),
         ("holder", "holder_edit.py", {}), ("cushion edge", "holder_edit.py", {"FN": "cushion_edge"}), ("posts shape", "posts_edit.py", {"STAGE": "shape", "MATES_MOVED": True}),
         ("riser asm check", "riser_asm_edit.py", {"STAGE": "check", "SAVE": False}),
         ("front pin", "front_pin_edit.py", {}), ("short screw", "screws_part.py", None), ("bracket", "bracket_edit.py", {}), ("spring", "spring_edit.py", {}), ("hinge", "hinge_edit.py", {}),
         ("midarm", "midarm_edit.py", {})]
_run = open("C:/PX2work/wt2/w4/" + _D + "run_edit.py", encoding="utf-8").read()
_base = dict(globals())
_all = [s[0] for s in STEPS]
assert set(PART) <= set(_all)
for _n, _s, _k in STEPS:
    if _n not in PART:
        continue
    if _k is None:                                                       # a new file
        assert SAVE
        _g = dict(_base)
        exec(compile(open("C:/PX2work/wt2/w4/" + _D + _s, encoding="utf-8").read(), _s, "exec"), _g)
        try:
            _r = {"script": _D + _s, "root": ROOT, "result": _g["make"](ROOT)}
        except Exception as e:  # noqa: BLE001
            _r = {"script": _D + _s, "FAILED": repr(e)[:800]}
        with open(LOG, "a", encoding="utf-8", newline="\n") as _f:
            _f.write(json.dumps(_r, default=str) + "\n")
    else:
        _g = dict(_base, ROOT=ROOT, LOG=LOG, SAVE=SAVE, SCRIPT=_D + _s)
        _g.update(_k)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            exec(_run, _g)
        _r = _g["res"]
    print("##", _n, "FAILED " + _r["FAILED"][-1500:] if "FAILED" in _r else "ok", _r.get("s"), [x[0].split("/")[-1] for x in _r.get("saved", [])], json.dumps(_r.get("result"), default=str)[:350])
    if "FAILED" in _r:
        break
