# TWIN-MESH: refresh the twin's meshes from the CAD after CAD-TOUCH and the 12-13 cam edit

CAD-TOUCH (docs/handoffs/CAD-TOUCH.md, "Next steps") left the twin's mesh set on the old CAD. The STEP is exported
(PX2_2026-12-14.STEP); the refresh was blocked only by LeftCam / MirrorLeftCam (+1.13 % mass, FE-1212's 12-13 edit,
which Gabriel approved and which is in his CAD).

1. Accept the cam: switch the builds' cam_mass_properties to the new cam, then
   `python -m tools.cad_sync accept LeftCam MirrorLeftCam --by TWIN-MESH`. Re-run what the cam mass feeds (shot model,
   tip assembly mass: CAD-TOUCH found 69.79 g per side, inside the 55-70 g band) and report the changes.
2. `python -m tools.cad_sync cosmetic --record data/cad_sync/records/2026-12-14_cadtouch.json` for the mesh set, the part
   map and the viewer check.
3. `python docs/cad_touch/twin_limb_overlap.py --offset` on the new mesh, and `px2_twin/web/3d/test_limb_root_twin.py`
   (run browser tests alone on a quiet PC, CPU < 80 %).
4. Check the twin visually: the new materials and colours show (7075 parts, Dyneema strings, black PLA spacers), the limb
   sits on the TPU, the new cam shape is there; screenshots in the handoff. The twin look is locked otherwise.
Tests that pin a number the cam mass moves: regenerate by the test's own code, show old vs new (DESIGN_LOCK §5). Never
loosen a tolerance. No SolidWorks needed. Hand in docs/handoffs/TWIN-MESH.md, plain summary first, then ## Decisions.
