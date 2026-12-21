# Decision log, section 4: carriage pin and dowels
History behind `run2/DESIGN_LOCK.md` (the standing rules, which come first). Moved word for word from the old lock on 2026-12-18; entries are dated and name their parts, so `git grep -n -i "<part or MM-DD>" run2/lock` finds them. Short: read it when your task touches the carriage or a dowel.

## 4. Carriage pin (CAD-16 → TRIG-22)
- **Rear carriage pin: Ø5 (TRIG-22's option A3, 12-02; drawn by CAD-C 12-03)**, slot rear end kept where it is, every metal wall ≥ 2.0 mm: worst case 397 MPa at 600 N against 500 (`simulated`; Ø4 failed at 517 N, A6 not recommended; `docs/handoffs/TRIG-22.md`, `docs/established/CAD-C.md`). The comparison is finished; its text is in `run2/lock/_archive/2026-12-19_veto_removed.md`.
- **Dowel pins (coordinator, 12-04 06:45, from TWIN-12):** every Ø3 dowel in the lever, midarm and carriage (3x27, 3x33 and the rest) is a **hardened ISO 8734 dowel (m6, through-hardened, Rm about 1300 MPa)**, not generic alloy steel. TWIN-12: the 3x27 crank pin reaches 581 MPa at the rear stop at E40, which is 0.94 of generic alloy steel (620 MPa) and 0.45 of a hardened dowel. Buy lists, CAD materials and the twin's allowables use the hardened dowel. Gabriel may veto.

- **Carriage head–spacer–plate screw, M2.5x16 12.9 (CAR-W §2a): assemble oiled (Gabriel 12-11, "Oiled thread").** Oil the thread and under the head, and tighten to 0.57 N·m. The no-gap margin at the E40 rear stop is 1.08 oiled and 0.96 dry (TWIN-FIX3, preload band `assumed`). This is a build-sheet rule; no CAD change.
