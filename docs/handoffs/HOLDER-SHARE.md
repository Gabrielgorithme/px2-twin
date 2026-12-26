# HOLDER-SHARE: one 8 mm steel dowel instead of the middle screw carries the pull; the two screws left only clamp

## Result (session 2, 2026-12-26)
Status: ready.
**Pick `m8l`: holder `t1r2e`; the middle M4 becomes one stock Ø8 m6 hardened dowel, reamed through holder and riser together; the front and rear screw holes go from Ø4.1 to Ø4.3 with a 0.2 mm chamfer under the heads.** Friction 0.1 (worst, assumed); holder judged on 276 MPa.
- Dry fire 3920 N, simulated: worst 231 / 230 MPa, **u 0.84**, at the dowel hole's mouth (30 k / 40 k nodes, both equally coarse at that hole; with it refined, `m8` gave 212 / 210). Rear screw's rim 227 / 225, 0.82; front counterbore 220 / 219, 0.80. No strain in the holder. HOLDER-SLIP had 1.1-1.8 % strain when one screw touched first.
- Shot 1608 N, simulated, one density: worst 209 MPa, **u 0.76**, the thin edge behind the rear screw (0.79 on 264 at 25 000 cycles, assumed); dowel hole 129 MPa.
- Dowel hole's mouth in the riser: 387 MPa, u 0.84 on 460 on the light meshes; 276 MPa, u 0.60 on the 51 k one.
- **Hole play:** the dowel has nothing to share. A screw must still not touch: in the Ø4.1 holes one that does reaches u 1.04 with 0.03 % strain. Seated on its lip while drilled, Ø4.3 leaves 0.10 mm typical, 0.03 mm worst (assumed shop errors); the holder moves 0.042 mm. In the very worst stack a shank touches for the last 0.01 mm (about 280 N by hand, not solved).
- **Over 0.85, not judged:** the sharp rim of the first bonded thread in the riser, 495 MPa here (u 1.08), at most 0.18 % strain on any dowel mesh. HOLDER-SLIP left the same model edge unjudged (0.4-0.5 % there).
Auditor first: `docs/dryfire/holder_share/results.json` (`holder_scan`, `riser_scan`), then `model.py` (`KINDS`).

## Numbers
Simulated on assumed friction, preload and yield curves; dry fire unless said; holder on 276 MPa, riser on 460. k = thousand nodes.
| Holes and pins (key in results.json) | Worst in the holder | Strain | Dowel hole, holder | Riser at the pin |
|---|---|---|---|---|
| HOLDER-SLIP, one screw alone, 0.1 mm play | yields | 1.1-1.8 % | - | - |
| Three screws drilled together, front 0.02 mm early (`screws:0-2-2`) | 326 MPa, 1.18 | 0.21 % | - | - |
| Two Ø4 between the screws (`dowels`, two meshes) | 306 / 309, 1.11 / 1.12 | 0.10 / 0.06 % | same spot | 300 / 308 |
| Two Ø4 further back (`d4s`, `d4t`), two Ø3 (`d3`) | 258-315, 0.94-1.14 | 0-0.30 % | - | 387-470 |
| One Ø5 / Ø6 instead of the middle screw (`m5`, `m6`) | 298 / 309, 1.08 / 1.12 | 0.35 / 0.13 % | same spot | 567 / 455 |
| One Ø8 (`m8`, 19 k / 51 k), sharp screw holes Ø4.1 | 242 / 252, 0.88 / 0.91, rear screw's rim | 0 | 212 / 210 | 377 / 276 |
| + 0.3 mm chamfer under the heads (`m8c`, 30 k / 39 k) | 218 / 223, 0.79 / 0.81; rear rim 218 / 218 | 0 | 218 / 203 | 378 / 384 |
| `m8c`, front screw already touching (30 k) | 287, 1.04, its hole at the joint | 0.03 % | 178 | 224 |
| `m8c`, rear screw already touching (30 k) | 209, 0.76 | 0 | 185 | 330 |
| **`m8l`: Ø4.3 holes, 0.2 mm chamfer (30 k / 40 k)** | **231 / 230, 0.84**; rear rim 227 / 225, 0.82 | **0** | 231 / 230 (same mesh there) | 387 / 387 |
| `m8l`, shot 1608 N (30 k) | 209, 0.76 | 0 | 129 | 155 |

M4 12.9 in the dry fire (`m8l`): 0.42 front, 0.43 rear (8.8: 0.71, 0.74). Dowel 300 MPa. It carries 2720 N of the 3920.

| Play along the limb (`hand.py`; shop figures assumed) | Typical | Worst |
|---|---|---|
| Between two holes, holder and riser drilled in separate set-ups | 0.07 mm | 0.24 mm |
| Between two holes, drilled together, then tapped | 0.025 mm | 0.05 mm |
| Left ahead of a shank, holder seated on its lip, Ø4.1 | 0 | touches |
| The same, Ø4.3 | 0.10 mm | 0.03 mm |

So HOLDER-SLIP's 0.1 mm case is realistic for three screws, not extreme.

## For HOLDER-CAD
- Holder: `t1r2e`, without the middle Ø4.1 hole and its Ø7.5 counterbore; a Ø8 H7 through hole there (s -43.0, on the centre line), 0.1 mm deburr at the joint. Front and rear holes Ø4.3 with a 0.2 mm x 45° chamfer at the counterbore floor (Ø4.7).
- Riser: the middle M4 hole becomes Ø8 H7, through into the pocket (7.5 mm), 0.1 mm deburr. Outside shape unchanged.
- Dowel: Ø8 m6, 11 mm long, 0.5 mm under the holder's outer face (n +8.0 to -3.0). One 8 x 24 cut in two serves both holders.
- **How he drills it:** screw the holder on with the front and rear M4 while pushing it forward, lip hard against the riser's rear end; open the middle to Ø7.8 through both parts in one set-up, ream Ø8 H7 through both; take apart, deburr 0.1 mm, fix the dowel in the riser with retaining compound.
- 8 m6 x 24 hardened is a stock size (web listings, 12-26); no French or European price read. The reamer set on his list covers 2-10 mm; the drill set stops at 6 mm, so Ø7.8 is milled.

Geometry: both CAD files' SHA-256 (holder 17202465..., riser c74f2efe...) match `data/cad_sync/derived.json`, checked 12-26.

## Decisions
- 2026-12-26 Decided: one Ø8 dowel instead of the middle screw; alternatives: screws drilled together, two Ø3 or Ø4, one Ø5 or Ø6; why: the only one with no strain, and one pin has nothing to share.
- 2026-12-26 Decided: 0.2 mm chamfer under the heads; why: the sharp rim was at u 0.91 and rose with a finer mesh.
- 2026-12-26 Decided: screw holes Ø4.3 (reverses this morning's Ø4.1); why: a screw touching in Ø4.1 marks the holder (u 1.04), and the dowel now locates it.
- 2026-12-26 Decided: `m8c` and `m8l` meshed fine at the rims only; why: a full 51 k solve took 41 min. Three waiting full meshes were pulled from the queue (files renamed `cancelled_req_*`).
- 2026-12-26 Withdrawn: a two-dowel case with 0.1 mm play in a 0.01 mm fit (the pins overlapped the holder).

## Open for Gabriel
"Are you okay for changing the middle screw of each rear limb holder to an 8 mm steel pin, so the pull no longer lands on one small screw?" Picture: `docs/cards/HOLDER-SHARE_pin.png`. It costs one dowel and a hole reamed through both parts.
