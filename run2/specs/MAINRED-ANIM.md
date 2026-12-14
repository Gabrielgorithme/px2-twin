# MAINRED-ANIM: main is red on px2_twin/web/3d/test_animate.py (12-14 16:17)

The background full suite (run2_state/MAIN_RED.md) finds `px2_twin/web/3d/test_animate.py` failing on main. It is a
slow test the quick merges leave out. Since the last green full suite (ced705b7a8), the merges that touched the twin's
web code, meshes or timelines are, most likely: FE-MOVE3 (moving outer-plate stress, fe_stress.js, decisions 16 and 20,
the shader window scan), CAD-TOUCH (CAD re-read, masses, cad_sync records) and TRIG-REVIEW-CHK / BOW-PAPER (docs only).

1. Run the test alone and read which assertion fails and why.
2. Find the merge that broke it (bisect only if it isn't obvious).
3. Fix the cause. If the page or the data is wrong, fix them. If the test pins something a merged task changed on
   purpose (a mass, a timeline sample, an FE field), regenerate that reference with the test's own code and show old vs
   new (DESIGN_LOCK §5). Never loosen a limit, a tolerance or a timeout, and never skip the test.
4. Run test_animate.py, then the other web/3d tests FE-MOVE3 touched (test_fe_tex, test_fe_move, test_perf), one file at
   a time on a quiet PC. Check `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -I run2/coord/mem_guard.py --once`
   (at least 4 GB free commit) before a browser test.
Hand in `docs/handoffs/MAINRED-ANIM.md`: the cause in two lines, then `## Decisions` with any test change and why.
