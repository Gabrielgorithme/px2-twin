# TENS-ROOT2 handoff: the Tensioner redesigned to pass (7075-T6, N4 solid root made real, wing grown round the leg end)

**Verdict: the redesigned Tensioner passes in 7075-T6 at (b) and (c)**, on converged FE (every peak < 5 % on the last
halving; largest change +3.2 %), with no singular point left in the part. Governing: the wing at the end of the take-up
leg, **445 MPa at a 154 gr shot at E40 with the knob 2 mm down the leg, margin 1.13**; the root 414 MPa (1.21) in the
same case; rear stop ≥ 2.16; one dry fire at the cam's limit (EA 266 kN at (c)) ≤ 413 MPa (1.22), no yield up to
**EA 361 kN** (`simulated`). It does **not** pass in 6061-T6 (0.62 at a shot): the material is 7075-T6.
Two changes from TENS-ROOT's N4: the lower block's front face moved back 2.0 mm (TENS-ROOT's singular corner was a knife
edge where the r_in fillet ran past the plate's front edge), and the wing's outline grown from R7.45 to **R9.45 about
the leg end L only** (6.4 mm of ligament round the leg end; the nose round F and C, where the cable leaves the knob,
is unchanged). Mass 45.1 g for the whole part in 7075 (today 33.6 g in 7075, 32.3 g in 6061; TENS-ROOT's N4 44.0 g).

Files (`docs/tens_root/`): `root2.py` (this task's series and load cases, drives `root_fe.py`), `fe_runs2.jsonl` (every
run), `report2.py` → `report2.json` (convergence and margins), `geom_occ.py` (exact OCC solid; new parameters
`leg_len`, `r_low`, `r_cvx` and a per-centre `nose_r`), `clearance2.py` → `clearance2.json`, `wing_hand.py` →
`wing_hand.json` (new case "c (WL wing, TENS-ROOT2)"). `docs/tens_opt/wing_geom.py`: `new_outline` takes the
per-centre nose and the leg length (defaults unchanged, TENS-OPT's outputs unchanged). `root_fe.py`: optional list of
load cases on one mesh (knob, direction, washer radius, "stiff" pressure law), mesh refined round every knob.

Model as TENS-ROOT (TET10, nodal-averaged von Mises, E 68.9 GPa ν 0.33 `assumed`, linear: per-kN stresses hold in
7075; rear block clamped by the handle cheek + mirror plane, `assumed`; knob load = M6 shank bearing on the slot wall
within 3.6 mm of the knob axis + the cable-height couple (4.55 mm) through the knob flange (R3.2–7.5, top) and the
washer (R3.2–6.0, bottom)). Loads (TENS-ROOT `report.json`, `simulated`, E40): (b) shot 1708 N, rear stop 753 N, dry
fire at EA 271 kN 1701 N; (c) 1830 / 805 / 1700 N (EA 266). Knob down the leg: (c) loads (TENS-OPT §8: hooks at the
rear stop 552–555 N on the leg vs 557 at C, so the cable tension there is ≤ C's within 1 %, `assumed`), cable
direction as at C (cam ~150 mm away, < 1° change). Allowables `assumed` (AS-SIZE): yield 7075-T6 503, 6061-T6 276 MPa.

## 1. Root front corner (TENS-ROOT §7 item 1): closed

What was singular: in N4 the lower block's front face (x −201.5) met its inner face (y 13.9) at a sharp convex plan
corner, and the r_in fillet (R1.6) ran round that corner; its toe (1.6 mm about the corner) reached B(−201.03, 12.37),
**0.15 mm past the plate's front edge** (x −201.18 at y 12.37). The fillet surface was cut by the plate's front face at
a grazing angle: a knife edge, the peak TENS-ROOT saw grow +16 % then +38 % per halving.

Fix (`root2.ROOT_FIX`): lower block's front face moved back to **x −203.5**: the fillet toe stays ≥ 0.7 mm behind the
plate's front edge everywhere. r_in **1.5** (from 1.6) and the lower block's concave plan corner **R3.0** (from 2.5), so
one standard Ø6 R1.5 corner-radius cutter makes r_in, r_out and that corner (section 5). The convex plan corner
(−203.5, 13.9) stays sharp in the model (an R2.0 rounding variant left 0.05 mm facets in the fillet chain and the
mesher failed); on the part it gets a 0.3 mm edge break.

Result: the peak at the front now sits on the plate's own R3.0 concave plan corner (r_front) at its bottom edge,
B(−201.12, 12.46, 18.12), a finite radius: **288 → 290 → 289 MPa per kN** (rear stop, L0 → L1 → L2: +0.7 %, −0.2 %),
converged and real: 233 MPa at the rear stop at (c), margin 2.16 in 7075 (1.18 in 6061). It never governs.

## 2. Wing at the end of the take-up leg (item 2): options at (c)

One FE each at (c), L0 (h 0.6 mm over the root, 0.8 mm within 8 mm of the knob; the wing peak at L0 reads within 3 %
of L2, TENS-ROOT §2 and below), all with the root fix; stresses at a 154 gr shot E40 = per kN × 1.830.

| Option | what changes physically | wing, MPa per kN (shot MPa, 7075 margin) | root brace per kN | mass whole part 7075, g | clearance, nearest part | function lost | verdict |
|---|---|---|---|---|---|---|---|
| W0: TENS-OPT's wing as is | – | 300 (549, **0.92**) | 205 | 43.8 | 1.04 (secondary string), 1.17 (M3×35), 1.28 (out-plate) | – | fails |
| W0 + large washer DIN 9021 M6 (Ø18, R9) | washer only | 277 (507, **0.99**) | 198 | 43.8 + ~2 | same | – | fails (just) |
| Ws: take-up leg 2.5 mm instead of 5.0 | shorter leg | 281 (515, **0.98**) | 202 | 43.6 | same | 2.5 mm of the leg's take-up reserve | fails, loses reserve |
| **WL: nose R9.45 about the leg end L only** | wing grown round the leg end, rear edge redrawn | **241 (441, 1.14)** | 214 | **45.1** | same as W0 (1.04 / 1.17 / 1.28) | none | **passes: chosen** |
| Wg: nose R9.45 about the whole slot (TENS-OPT §10) | wing grown everywhere | 210 (384, 1.31) | 217 | 47.4 | 0.55 to the secondary string (export pose) | the cable's path over the nose changes | passes, heavier, changes the cable path |

Why the leg end: the knob's cable-height couple goes into the plate through the washer on the rear (−d) side, i.e.
over the take-up leg, and the cut through the leg's empty end leaves only 4.6 mm of ligament on the outer side
(TENS-ROOT §3). Growing the nose round L alone takes that ligament to 6.6 mm: the hand check's nominal at the peak drops
110 → 88 MPa per kN (−20 %) and the FE 301 → 241 (−20 %, converged values), FE / nominal 2.74 → 2.74 (the same
slot-end notch factor: `wing_hand.json`). WL keeps the nose about F and C at R7.45, so the cable leaves the knob over exactly the same edge at
every setting (distance from the knob to the wing edge along the cable at F/(b)/C/leg 2/L, brace and rear stop: 7.45 /
7.76–7.89 / 9.38–12.21 / 11.01–14.34 / 13.46–17.51 mm, identical to W0 within 0.01).

**Load model of the couple (TENS-ROOT §7 item 2's check).** A stiff flange and washer (rigid tilt on the plate,
pressure growing with the distance along d: gathered at the rim) against the baseline (pressure ~ cos, uniform in
radius), same mesh: wing 240.4 vs 240.7 per kN (−0.1 %), root −0.2 % (WLf L2): **negligible, checked**. The washer's
size matters more (R9: −7 % on the wing) but is not needed: the M6 washer is kept.

## 3. The chosen Tensioner (WL + root fix), converged, 7075-T6

Convergence (series WL at L0, then WLf at L1 / L2 on the same geometry with balls of 3.0 / 0.3 mm and 1.5 / 0.15 mm
at the peaks of every case, and a 4 mm / 0.3 mm ball round the leg end L at L1; MPa per kN; change on the last
halving):

| Case | root peak (where) | L0 / L1 / L2 | last % | wing peak (where) | L0 / L1 / L2 | last % |
|---|---|---|---|---|---|---|
| (c) brace | rear plan corner, plate side R2.0, B(−218.15, 11.36, 18.48) | 214 / 215 / 211 | −2.1 | leg end, outer slot wall top, B(−203.63, 39.76, 17.93) | 241 / 234 / 241 | +2.7 |
| (c) rear stop | front R3.0 plan corner, B(−201.12, 12.46, 18.12) | 288 / 290 / 289 | −0.2 | wing at the root line, B(−215.21, 21.0, 18.0) | – / 218 / 217 | −0.4 |
| (b) brace | rear plan corner | – / 135 / 136 | +0.7 | ligament F side, B(−188.63, 34.38, 18.0) | – / 189 / 188 | −0.1 |
| (b) rear stop | rear plan corner | – / 215 / 218 | +1.6 | same | – / 178 / 177 | −0.5 |
| knob leg 2 mm, brace | r_out fillet, B(−215.03, 20.57, 18.06) | – / 227 / 226 | −0.4 | leg end, B(−203.82, 39.53, 17.93) | – / 239 / 243 | +1.6 |
| knob leg 2 mm, rear stop | rear plan corner | – / 266 / 260 | −2.0 | root line | – / 190 / 187 | −1.7 |
| knob at L, brace | rear corner, B(−217.30, 12.86, 17.83) | – / 215 / 220 | +2.1 | root line | – / 184 / 183 | −0.8 |
| knob at L, rear stop | rear plan corner | – / 250 / 258 | +3.2 | root line | – / 170 / 168 | −1.7 |

Mesh: L2 153 767 TET10, 1710 s, **peak 3.14 GB** (L1 2.30, L0 1.32).

**Margins (7075-T6; 6061-T6 in brackets), finest mesh, real peaks only:**

| Setting, knob | part | 154 gr shot E40, MPa / margin | rear stop E40 | one dry fire at the cam's limit | largest dry-fire EA without yield, kN |
|---|---|---|---|---|---|
| (b), knob at B | root | 233 / 2.16 (1.18) | 165 / 3.06 | 232 / 2.17 (EA 271) | 1020 (354) |
| (b) | wing | 322 / 1.56 (0.86) | 134 / 3.76 | 321 / 1.57 | 534 (183) |
| (c), knob at C | root | 386 / **1.30** (0.72) | 233 / 2.16 | 358 / 1.40 (EA 266) | 439 (143) |
| (c) | wing | 440 / **1.14** (0.63) | 175 / 2.88 | 409 / 1.23 | 365 (111) |
| (c), knob 2 mm down the leg (cable 2 mm long) | root | 414 / **1.21** (0.67) | 210 / 2.40 | 385 / 1.31 | 396 (124) |
| (c), knob 2 mm down the leg | wing | **445 / 1.13** (0.62) | 151 / 3.34 | 413 / 1.22 | **361** (109) |
| (c), knob at the leg end L | root | 402 / 1.25 (0.69) | 208 / 2.42 | 373 / 1.35 | 414 (132) |
| (c), knob at L | wing | 335 / 1.50 (0.82) | 135 / 3.73 | 311 / 1.62 | 551 (196) |

Every case passes in 7075-T6 with margin ≥ 1.13; the Tensioner takes a dry fire without yield up to EA 361 kN,
above the cam's 266–271 (the crossbow's limit stays the cam). In 6061-T6 every (c) case fails at a shot (0.62–0.72).

**Singular points: none left on this geometry.** Every real peak above converges (< 5 %, finite radii).

**Bearing zone (r ≤ 4.5 mm about the knob), reported apart as in TENS-ROOT**: the modelled shank traction is spread
over the slot wall within 3.6 mm of the knob axis; its peaks sit on the slot wall at the patch edge (r 3.05–3.66 mm)
and depend on that model: (b) 267, (c) at C 208, knob at L 232, **knob 2 mm down the leg 331 MPa per kN** at
B(−198.33, 42.71, 17.27), on the bend's R3.05 arc about C, 3.66 mm from the knob axis, i.e. 0.61 mm clear of the
Ø6 shank (no contact there physically) and 0.06 mm outside the modelled patch; it grew +10 % on the last halving
(patch-edge signature). At leg positions the cable pulls almost along the leg (d · leg = −0.98): the knob is held there
by the M6 clamp friction, as TENS-OPT designed the take-up leg along the hand-force iso-line, and if it slipped it would
seat at C, the (c) setting, with the same hand force. The contact itself is AS-SIZE's hand check, restated in section 7
(projected bearing 90 MPa at (c), margin 5.6).

**Sensitivity (rule 2), on the governing wing peak:** couple pressure law −0.1 % (negligible, checked); washer R6 → R9
−7 % (not used); knob along the leg: C / leg 2 / L = 240.7 / 243.0 / 183 per kN (all run); cable tension on the leg
≤ C's within 1 % (`assumed`); limb stiffness: E40 is the band's stiff end (loads ∝ E). Not rerun: the support model
(TENS-ROOT's clamp; the wing peak is 25 mm from it; the root's rear plan corner is 6 mm from the clamped face, margin
1.21–1.30 there). The governing margin 1.13 holds for a 7075 plate yield down to 445 MPa.

## 4. Every Tensioner function, before and after (item 3; TENS-OPT §11's list)

| Function (why it is there) | Today's part | TENS-OPT's wing (T1', T2') on today's S root | **This task (WL + N4 root fixed, 7075-T6)** |
|---|---|---|---|
| Fixed point of the cable (CableKnob groove z 20.0) | B(−188.19, ±27.68) | (b) B(−190.50, 38.50 / −38.60); (c) B(−196.95, 39.99 / −40.09) | unchanged from TENS-OPT |
| Choice of anchor | – | one slot carries (b), (c) and every point between | unchanged |
| Cable take-up | 5.07 mm straight slot, ≈ 4.5 mm of cable | (b): dial, 0.77 mm cable per mm, 2 mm in 2.6 mm; (c): leg, 1.00 mm per mm, 5 mm at constant hand force | unchanged (leg kept at 5.0 mm; Ws, which shortened it, was rejected) |
| Slot width / ends | 6.1, R3.05 | 6.1, R3.05, Ø6 cutter along F–C–L, 40.4° bend | unchanged |
| Cable path over the wing into the groove | nose R7.45 about the knob | nose R7.45 about every point of the slot | R7.45 about F and C (unchanged where the cable leaves at every setting: section 2), **R9.45 about L** (behind the knob, under the washer side) |
| Knob flange overhang on the top flat | 1.04 mm | same | unchanged |
| Clearances, every pose (CAD export pack, Load/Preload; the neighbours do not move between poses) | wing 1.63 / 4.62 mm | wing 1.63 / 4.63, knob/washer swept ≥ 11.7 | root block and grown wing: **1.04** (secondary string), 1.17 (M3×35 slider screw), 1.28 (slider out-plate) (`clearance2.json` "WL"); the wing grows outward-rearward only, ≥ 0.5 kept |
| Strength at a 154 gr shot E40 (worst position) | S root 633 MPa: 0.44 (6061) / 0.80 (7075), fails | S root 1269 MPa at (c): fails | **wing 445 MPa, 1.13 (7075)**; root 414 MPa, 1.21 |
| Rear stop E40 | 208 MPa: 1.33 / 2.41 | fails at (c) | ≥ 2.16 (7075) |
| Dry fire, largest EA without yield | 7075: 152 kN (root) | < 75 kN at (c) | **361 kN** (7075), above the cam's 266–271 |
| Slot-end bearing / ligament shear-out (hand, AS-SIZE) | 64 / 36 MPa at 154 gr (1311 N) | – | 90 / 51 MPa at (c) 1830 N: 5.6 / 5.7 (7075, section 7) |
| Assembly: knob from above, M6×16 countersunk 10.9, washer and nut under the wing; cable eye over the knob | – | unchanged, nut reached from below at every setting (≥ 11.7 mm) | unchanged: the lower block is inboard of the wing's root line (y ≤ 17.03, ≥ 20 mm from the slot), and the M6 washer (R6) stays inside the outline at every knob position (R7.45 / R9.45 edges) |
| Mounting to the body: rear block, M4×30 cross hole, riser M4 screws, M3 countersinks, central plate bores | – | not touched | not touched (the plate's holes are today's; the root block covers none) |
| Machining | S-joggle: not 2.5D (needs 3D milling or a tilted set-up) | – | 2.5D, two flat set-ups + today's side hole (section 5) |
| Mass (whole part) | 32.3 g (6061) / 33.6 g (7075) | 38.0 / 39.6 g | **45.1 g (7075)** (+11.5 g on today in 7075: +6 g the force-line wing, +4 g the solid root, +1.3 g the leg-end nose) |
| Look | S-joggle | wider wing | 2.5D block in place of the S; the wing's rear edge 5.0° steeper (75.4° to x instead of 70.7°), its leg-end arc 2 mm larger |

Nothing is removed. Moved: the lower block's front face (2 mm rearward, internal), the wing's rear edge (outward).

## 5. Machinable lying flat (item 4; DESIGN_LOCK §6)

Stock: 7075-T6 (T651) plate ≥ 12 mm (finished z 12.9–23.0, 10.1 thick). Tool axis along z in both set-ups.
Every internal vertical corner of the profile is ≥ R1.5 (checked on the three plan layers: no concave corner tighter
than R1.1 except a Ø1.6 round feature of today's central plate on the centre line, unchanged). Nothing is hidden from both z
directions: the part is three z-prisms (plate z 17.9–23.0, wing + lower block z 12.9–18.0, rear block z 13.5–17.9).

| Set-up | holding | features |
|---|---|---|
| **1, top up** (z +) | vise / fixture on the bottom face, as today | face z 23.0; the plate + root top block profile, z 23.0 → 17.9 (Ø3 flat end mill, plan corners R1.5 / R2.0 / R3.0); the wing top z 18.0 (5.0 deep pocket floor outboard of the block); **r_out R1.5** along the block's outer face y 19.5 on the wing top (Ø6 R1.5 corner-radius cutter, a straight run between two convex corners); the wing outline and the block's rear face through to z 12.9 (one profile: the lower block's rear face is flush with the top block's); the knob slot through (Ø6 along F–C–L, one offset pass to 6.1); today's vertical holes and M3 countersinks; top 1 × 45° chamfers (wing outline, slot) |
| **2, bottom up** (z −) | flipped, located on two expanding pins in through holes (Gabriel's rule), top face on parallels | face z 12.9; the rear block bottom z 13.5; the plate underside pocket z 12.9 → 17.9 inboard of the lower blocks and in front of them; the lower block's inner face y 13.9, front face x −203.5 and the root-line face y 17.03 with **r_in R1.5** in the same pass (Ø6 R1.5 corner-radius cutter; the R3.0 concave plan corner equals the tool radius); bottom 1 × 45° chamfers; 0.3 mm edge break on the lower block's convex corner |
| 3, on its side | vise on the side faces, as today's part | the M4×30 cross hole Ø4.08 along y (today's feature, unchanged) |

Today's S-joggle could not be made in these set-ups (curved in the y–z section); the new root can.

## 6. Frame-B CAD change list for CAD-A3 (item 5)

+Y half; −Y is the mirror about y −0.05. Adds to TENS-OPT §12 (T1', K1, S2'', P1 kept as written there). Edit the
original sketches and features (DESIGN_LOCK §6): the wing profile sketch for T2'', the S-joggle's feature becomes the two
root blocks (R1, R2) as plan sketches extruded along z.

| # | Change | Design-intent dimensions (frame B, mm) |
|---|---|---|
| T1' | Knob slot, dog-leg | **unchanged from TENS-OPT §12**: centre line F B(−189.98, 38.38) → C B(−196.954, 39.990) (7.158, 167.005°) → L B(−201.393, 37.687) (5.000, −152.580°), width 6.1, R3.05 ends |
| **T2''** | Wing outline (replaces T2'; CCW from the rear root point) | root line y 17.03 from x −216.54 to −195.50 (today's); inner edge, line at 55.761° (today's T2') to the tangent point B(−183.79, 34.24); **arc R7.45 about F** to B(−188.35, 45.65); line parallel to the dial (167.005°) to B(−195.32, 47.26); **arc R7.45 about C** to B(−197.50, 47.42); line tangent to both arcs, 183.84° to x, 4.60 long, to B(−202.09, 47.11); **arc R9.45 about L** to B(−210.56, 39.98); rear edge, **line at 75.394° to x** (tangent to the R9.45 arc) back to B(−216.54, 17.03). Dimension: the arcs by radius about the slot points, the lines by tangency; ligament round the slot ≥ 4.40 (6.40 round L) |
| **R1** | Root top block (extends the central plate at full thickness, z 17.90–23.00) | plan: from the plate's front edge at y 9.0 (x −201.45) line to **B(−201.20, 13.00)** (concave corner there **R3.0**), line to the inner-edge line at **B(−196.54, 15.50)**, along the wing's inner-edge line (55.761°) to **y 19.50** (x −193.82); **outer face y 19.50** back to the wing's rear-edge line (x −215.90); **rear face on the rear-edge line (75.394°)** down to the plate's side y 10.5 (x −218.24), concave corner **R2.0**; other concave corners where it meets today's plate outline **R1.5**. Front at y ≤ 13.0 kept 0.5 mm clear of the slider out-plate |
| **R2** | Root lower block (z 12.90–18.00, flush with the wing bottom) | plan: **inner face y 13.90** from the rear-edge line (x −217.36) to the **front face x −203.50**; front face from y 13.90 to 17.03, convex corner at (−203.50, 13.90) sharp + 0.3 edge break; concave corner **R3.0** into the wing's root line y 17.03; **rear face on the rear-edge line (75.394°)**, flush with R1's rear face and the wing's rear edge, from y 13.90 up to the wing |
| **F3** | Fillets of the root | **r_in R1.5** on the plate underside (z 17.90) along R2's inner face y 13.90, front face x −203.50, the R3.0 corner and the wing's root-line face y 17.03 up to the plate's front edge (x −195.50); **r_out R1.5** on the wing top (z 18.00) along R1's outer face y 19.50 from the rear face to the inner edge |
| T3' | Material | **7075-T6** (was 6061-T6 in the CAD); density 2.81 g/cm³; mass 45.1 g without chamfers |
| F1 | Chamfers to restore | 1.0 × 45° on the top and bottom edges of the whole wing outline (as today) and on the slot's top edge; 0.3 edge break on R1/R2's convex vertical edges |
| F2 | Fillets to restore | the plan corners above (R1.5 / R2.0 / R3.0); the slot by the Ø6 cutter (outside of the bend R3.05, inside a 139.6° material edge broken by the slot chamfer) |
| D1 | Removed | today's S-joggle (x −216.5 … −199.5): replaced by R1 + R2 + F3 (edit its feature; the S must not be kept under the block) |

Not changed: central plate and its holes, rear block, M4×30 cross hole, riser holes, M3 countersinks, CableKnob,
M6×16 countersunk 10.9, M6 washer and nut (K1), cables (S2'').

## 7. AS-SIZE's Tensioner rows restated (item 6)

AS-SIZE's table, Tensioner rows, at a 154 gr shot (AS-SIZE's own load column) and at this task's loads:

| AS-SIZE row | AS-SIZE (today's part, 6061-T6, hand) | Restated |
|---|---|---|
| ear root 15.2 × 5.1, bending + in-plane + torsion | 123 MPa / 2.25; largest EA 720 kN | **withdrawn** (TENS-ROOT): today's S root 633 MPa at 154 gr E40, 0.44 (6061), largest EA < 75 kN (6061) / 152 kN (7075), FE converged. **New part (7075-T6): root 414 MPa / 1.21 and wing 445 MPa / 1.13 at a shot at (c), knob 2 mm down the leg; largest EA 361 kN** (FE, section 3) |
| slot-end bearing of the M6 shank, 6 × 5.1, × 1.5 | 64 MPa / 4.30 | (c) 1830 N: 90 MPa, **5.6 (7075)**; (b) 1708 N: 84 MPa, 6.0; dry fire at the cam's limit 1700 N: 83 MPa, 6.0 (hand, same formula) |
| ligament shear-out 2 × 4.1 × 4.40 | 36 MPa / 4.38 | at C and F the ligament is 4.40 (unchanged): (c) 1830 N: 51 MPa vs 7075 shear yield 290 (0.577 × 503), **5.7**; round L 6.40 (hand) |
| Tensioner dry-fire capability | EA 720 kN (ear root) | **EA 361 kN** in 7075-T6 (wing at the leg end, knob 2 mm down the leg); PX2's dry-fire limit stays the cam (266–271 kN at (b)/(c), TENS-OPT §9) |
| Fatigue (10⁵ shots), ear root | 1.69 (hand) | AS-SIZE's method (0 → max at a 154 gr shot at E35, Goodman Su 572, S 240 MPa at 10⁵, all `assumed`) on the FE peaks: **(b) wing 1.28**; (c) wing 0.83 (knob at C) / **0.81** (2 mm down the leg), root 1.0 / 0.91, knob at L root 0.95: **the 10⁵-shot life holds at (b), not at (c)** (open, section 8; not in this task's acceptance, which is one shot and one dry fire) |

## 8. Open, for later tasks

- **10⁵-shot life at (c): 0.81** (wing, knob 2 mm down the leg, AS-SIZE's Goodman method, section 7); (b) passes (1.28). (c) is used only for limbs measured at E ≤ 37 (TENS-OPT §8), so the life question opens only if the bench test picks (c). The cheapest lever seen here: nose R9.45 everywhere + a DIN 9021 washer (about −20 % on the wing peak, section 2), or a 10⁵ re-check at the measured E.
- The support model (clamp vs bolts) on the root's rear plan corner: not rerun (6-run budget).

## Decisions

1. **Root front corner: lower block's front face moved back 2.0 mm (x −201.5 → −203.5).** Alternatives: round its convex
   plan corner R2.0 (tried: the fillet chain's facets made the mesher fail, and it does not move the toe off the plate's
   edge), make the lower block flush with the plate's front (it would run into the M3×35 slider screw head, x ≥ −197.83
   at y ≤ 15.4). Moving the face back costs 0.03 g and gives the fillet a ≥ 0.7 mm plate ledge; the peak became the
   plate's own R3.0 corner, converged at 289 MPa per kN (rear stop), margin 2.16.
2. **r_in 1.6 → 1.5 and the lower block's concave plan corner 2.5 → 3.0**: one standard Ø6 R1.5 corner-radius cutter
   makes r_in, r_out and the corner. Alternative: keep R1.6 (no standard cutter). The fillet does not carry a governing
   peak (root peaks are at the R2.0 rear corner and r_out).
3. **Wing fix: WL, nose R9.45 about the leg end only.** Alternatives (one FE each, section 2): W0 + large washer (0.99),
   shorter leg (0.98, loses 2.5 mm of take-up reserve), nose R9.45 everywhere (1.31, +2.3 g, changes the cable's path
   over the nose and comes 0.55 mm from the string in the export pose). WL is the lightest option that passes and the
   only one that changes nothing where the cable leaves the knob.
4. **Knob positions down the take-up leg checked (2 mm and the leg end), not only C.** The cable for (c) is cut 0 to
   +2 mm long (TENS-OPT §8), so the knob sits up to 2 mm down the leg; that case governs (445 MPa, 1.13).
5. **The final series started at L1 from WL's L0** (same geometry), to stay inside the spec's 6 FE runs; the leg cases
   were first solved at L1 (with a 4 mm / 0.3 mm ball round L) and their convergence is L1 → L2 (≤ 3.2 %).
6. **Bearing zone kept out of the FE margins, as TENS-ROOT and AS-SIZE did**: its peaks sit at the edge of the modelled
   shank traction patch (r 3.05–3.66 mm) and grow with refinement; the contact is checked by AS-SIZE's bearing and
   shear-out formulas (section 7). Alternative: a contact model of the shank; not needed at bearing margins of 5.6.
7. **Material 7075-T6 (T3')**: every (c) case fails in 6061-T6 (0.62–0.72). Coordinator's direction, confirmed here.
8. **M6 washer kept** (DIN 9021 would add 7 % on the wing): margins pass without it; no hardware change.
9. **L2 run at 3.14 GB**, slightly over the "about 3 GB" line (10 load cases on one mesh); free RAM was checked first
   (3.2 GB free, page file 10 GB).
