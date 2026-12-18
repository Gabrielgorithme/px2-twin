# Design lock, section 4 (moved verbatim from `run2/DESIGN_LOCK.md` on 2026-12-18)
Read the core `run2/DESIGN_LOCK.md` first: Gabriel's own rules, section 0 (how choices get made) and section 1 apply here too.

## 4. Carriage pin (CAD-16 → TRIG-22)
- The Ø3 rear pin is overstressed: 524–1104 MPa at 517 N and 626–1318 MPa at the rear stop, against 500 (`simulated` loads, limit `assumed`).
- CAD-16's read (12-02 08:51): a 6.2 mm slot fits all four slotted plates (least wall 2.9 mm; 1.43 mm at the MidPlateV2 rear-stop end over half its thickness). A Ø5 bore leaves 1.00 mm in the PlateSliderV3 boss (R 3.5) and 1.50 mm in the midarm eye (R 4.0): **Ø5 needs both grown.**
- Gabriel, 12-02 08:37: going to Ø4 or Ø5 needs a slight redesign of the slotted plates and a new iglidur cushion for the new slot.
- TRIG-22 therefore compares Ø4, Ø5 and the fallback A6 with every part change each one forces, and recommends one. Any loaded wall under 2.0 mm is flagged with its number.
- **Dowel pins (coordinator, 12-04 06:45, from TWIN-12):** every Ø3 dowel in the lever, midarm and carriage (3x27, 3x33 and the rest) is a **hardened ISO 8734 dowel (m6, through-hardened, Rm about 1300 MPa)**, not generic alloy steel. TWIN-12: the 3x27 crank pin reaches 581 MPa at the rear stop at E40, which is 0.94 of generic alloy steel (620 MPa) and 0.45 of a hardened dowel. Buy lists, CAD materials and the twin's allowables use the hardened dowel. Gabriel may veto.

- **Carriage head–spacer–plate screw, M2.5x16 12.9 (CAR-W §2a): assemble oiled (Gabriel 12-11, "Oiled thread").** Oil the thread and under the head, and tighten to 0.57 N·m. The no-gap margin at the E40 rear stop is 1.08 oiled and 0.96 dry (TWIN-FIX3, preload band `assumed`). This is a build-sheet rule; no CAD change.
