# MAINRED-WS2D: main is red on px2_twin/web/3d/test_ws2d.py

The background full suite (12-14 05:12, run2_state/MAIN_RED.md) finds `px2_twin/web/3d/test_ws2d.py` failing on main.
It is a slow test that the quick merge runs leave out. Since the last green full suite (ced705b7a8), the only merge that
touched the 2D page, index.html or the look code is TWIN-CLEAN-UI (b4557acc, a248a299). It removed the engineering
look, the build picker, Fade support and the camera buttons; added the view cube; and changed how the settings are
applied at startup. FE-1212 (mesh set switch) and HW-BUY also merged in that window.

1. Run the test alone, and read which assertion fails and why.
2. Find the merge that broke it (bisect only if it isn't obvious).
3. Fix the cause. If the test checks a control or look that Gabriel asked to remove (the engineering look, the build
   picker, Fade, the camera buttons, all 12-13 by name), adapt only that part of the test, quoting his request. If the
   page itself is wrong, fix the page. Never loosen a limit or skip the test.
4. Run test_ws2d.py, and then the other web/3d tests TWIN-CLEAN-UI touched (test_viewer3d, test_va_boot), one file at a
   time. Memory is shared tonight: stay under 3 GB, and check
   `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -I run2/coord/mem_guard.py --once` (at least 4 GB free commit)
   before starting a browser test.

Hand in `docs/handoffs/MAINRED-WS2D.md`: the cause in two lines, then `## Decisions` with any test change and why.
