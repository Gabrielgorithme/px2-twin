# STR-08 work in progress (session 1, WINDER, 2026-12-02)

Done:
- `draw_force/root.py`: `RootOption.record_profile` (default False; default runs unchanged). `sim.py::_root_diag` adds key `profile` (s, w, w', M by statics, contacts, EI, EA) when it is set.
- `string_opt/contact_line.py`: 2D half-space line-contact solver (active set, optional Winkler liner). Reproduces Hertz to 0.2 % (test).
- `string_opt/clamp_edge.py`: 16 cases (7 retainer variants at E 35, E 40 / refine 2 / junction 24 checks, TPU cushion 25/50/100 MPa). `run` solves (about 2 min each with 4 workers) and caches raw states in `C:/PX2work/run/STR.scratch/s08/raw/*.pkl`; post-processing (contacts, face strains, M3x8 tip gap, tip statics) writes `docs/strings/clamp_edge_results.json`. `--force` re-solves.
- `string_opt/clamp_edge_tables.py`: tables for docs/strings/clamp_edge.md.
- First numbers (as drawn, E 35): full draw the retainer contact is on the R 1.0 front blend, s 19.90..20.05, p max 317 MPa (E2 12 GPa assumed); rear stop 329 MPa; brace on the crown 13.8 MPa. Gap limb to M3x8 tip 1.63 / 1.19 / 1.14 mm (brace / full / rear stop). Tip: exit M 347 N·mm, V 353 N (both limbs), edge force 185 N per limb.

Next: run `python -m px2_twin.sims.string_opt.clamp_edge run --workers 4` (uses the cache), write docs/strings/clamp_edge.md (tables from clamp_edge_tables), the CAD-08 requirement, the report.
