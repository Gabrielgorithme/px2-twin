# AXLE-LENGTH-CAD: ready to run, blocked because Winder's SolidWorks is off; his CAD still has the 25 mm axle

## Result (session 2, 2026-12-23)
Status: needs_human. **His CAD is unchanged: both axles are still 25 mm** (SHA-256 of `6X25`, `Mirror6X25` and both cam assemblies same before and after my reads).
- The coordinator said yes to changing the shared `6X25`. The edit has to be rehearsed on Winder first, and Winder cannot do it: it restarted
  today at 16:00 (its clock), no `SLDWORKS.exe` runs there and nothing listens on its bridge port 8792. The SSH tunnel was down too; I reopened it
  for this session, the rehearsal and two `winder_sw.py sw_ping` then all gave exit 3 (no answer), and I closed it again.
- `winder_sw.py` says for this case: park, never fall back to the local SolidWorks. `cad_rehearse.py replay` also refuses without a passed rehearsal.
  I did not work around either.
- Done meanwhile: the fit-at-assembly note is in `docs/procurement/SHOPPING_LIST.md`, "Assembly notes"; `docs/cad/AXLE-LENGTH-CAD/readback.py`
  reads everything the acceptance asks for in both cam assemblies, tested on today's CAD (100 s, saves nothing).
- Acceptance not met: 26.1 mm, R1 and the read-back at 26.1 are missing.
- The old `SDSliderTest/SliderPlatesAssembly.SLDASM` uses `6X25` twice and will show the longer axle. Legacy; never open-and-save it.

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| Axle ends from the axle's middle, both, today | +-12.5 mm | +-13.05 | measured in CAD | `readback.py` |
| Bore floors, all four | +-13.1 mm | - | measured in CAD | `readback.py` |
| Gap axle end to floor, today | 0.60 mm | 0.05 | measured in CAD | the two rows above |
| Same at 26.1 | 0.05 mm | 0.05 | computed, not read back | |
| Axle to clamps and caps, radial, today | 0.025 mm | - | measured in CAD | `readback.py` |
| Rebuild errors, `A. Cam` / `MirrorA. Cam` | 0 / 0 | 0 | measured in CAD | `readback.py` |
| Axle volume, today -> after | 704.911 -> 730.472 mm3 | - | measured in CAD; after: on session 1's scratch copy | `edit.py` |

**"0 interferences" means "no new one".** Each cam assembly already has 14 overlaps today, all screws: M4 x 14 in nut (4 x 10.36 mm3) and washer
(4 x 3.01), M3 x 8 in clamp (4 x 4.43) and cap (2 x 0.07). Session 1 listed only the six M3 ones. None involves the axle, which touches the HK0608 at 0.0 mm.

## Decisions
- 2026-12-23 Decided (coordinator): change the shared `6X25` although the old SliderPlatesAssembly uses it.
- 2026-12-23 Decided: park rather than rehearse on this PC or edit by hand; why: the tool and the coordinator's README say so, and waiving it is not mine.
- 2026-12-23 Decided: the assembly note goes in now; why: P17 already orders the 26.1 axle, so the note is right whatever the CAD shows.

## Next steps
About 20 minutes once `winder_sw.py sw_ping` answers (SolidWorks and the "SolidWorks MCP bridge" window open on Winder, tunnel up: `run2/coord/README.md`).
MCP = `C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025/.venv/Scripts/python.exe`.
1. `MCP tools/cad_rehearse.py rehearse AXLE-LENGTH-CAD docs/cad/AXLE-LENGTH-CAD/edit.py`, commit, then the same with `replay`. `edit.py` has never run whole;
   `Mirror6X25` following its parent is the untested part. The backup `PX2_backup_2026-12-23_AXLE-LENGTH-CAD_run2.zip` holds both axles as they are today (checked).
2. `sw_run_script(path=.../readback.py)`: want ends +-13.05, floors +-13.1, 0 errors, the same 14 overlaps. No redraw, screenshot or view change (graphics crash 20:27).
3. Axle to limb: the limb is in neither cam assembly, so read it in a larger one, closed unsaved.
4. `docs/cad/AXLE-LENGTH-CAD/CHANGE_LOG.md`, the `cad_sync` read, a snapshot in `data/cad_snapshots/`.

## Open for Gabriel
Are you okay for opening SolidWorks and its bridge window on Winder again, for trying the longer axle on a copy before your files are changed?
Picture (the pending change): `docs/cards/AXLE-LENGTH-CAD_longer.png`.
