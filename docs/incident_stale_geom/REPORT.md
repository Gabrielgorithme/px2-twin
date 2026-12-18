# Incident 12-18: studies and reviews ran on a stale trigger outline

Copied from `scratch/incident_stale_geom/` on 12-18 (Gabriel: "Do what Fable said"). The helper scripts and JSON in
section 6 stay in `scratch/`, outside git; `scale.png` is beside this file. Fixes queued: CAD-STALE (b), CAD-RESYNC-AUTO
(c), SEAR-CAD coordinator note 3 (a); rule (d) in `run2/DESIGN_LOCK.md`.

Investigator: Fable (read-only on the repo, the run state and the CAD; no SolidWorks opened). Evidence labels:
**checked** = I read it in a file or recomputed it here; **worker** = SEAR-CAD's claim, not re-run by me;
**estimate** = my judgement.

## 1. Plain answer

- The worker did not out-think the reviewers. It was the only one that looked at the real part. Carbon, Fable and the
  judge audited the reasoning; none of them was given, or asked for, a same-day read of the CAD.
- The cause is one frozen file. `docs/trigger_hw/hw_geom.py` (TRIG-HW, 12-03) loads the trigger outline from
  `docs/cad/CAD-D3/trigL_faces_after.json` (read 12-03 17:14). About 25 study scripts import it. SEAR-BUSH re-cut the
  roller pocket in the CAD on 12-16; nothing re-pointed that file.
- A CAD-change guard exists (`tools/cad_sync.py`) and it **did fire**, four times (STOPS-CAD 12-15, SEAR-BUSH 12-16,
  TRIG-STOCK 12-16, LIMB-PATH 12-17). Each task parked its refusal in a git-ignored folder and left the accept to
  "the next task". Nobody owned it.
- Scale: small in the trigger, medium in the sync, small in the run and the process. No new architecture is needed.
- Not everything today was wasted. The release-lock reviews (Carbon, Fable, judge, afternoon) worked on sound geometry
  and their result stands. What was wasted: the pad row of the SEAR-7075D reviews, the pad-alternatives study, two
  questions to Gabriel, SEAR-CAD's A5 pad rows, and part of the first Part B drawing.

## 2. Root cause chain

| # | Link | Evidence |
|---|---|---|
| 1 | Two representations of the trigger exist. The latch twin uses a generated spec; the 2D studies use a frozen CAD read-back through `hw_geom.trigger_faces()` | checked: `px2_twin/sims/latch_contact/`, `docs/trigger_hw/hw_geom.py:57-59` |
| 2 | SEAR-BUSH (12-16) re-cut the roller pocket in Gabriel's CAD and updated the latch twin spec (`docs/sear_bush/searbush_asbuilt_spec.json`). It did not touch the CAD-D3 file. Its session 1 even wrote "the trigger outline is unchanged" (corrected in decision 9) | checked: `docs/handoffs/SEAR-BUSH.md` lines 105, 112-115, 404 |
| 3 | At the pad's contact point B(−205.187, 2.248): the 12-03 spec and the CAD-D3 file put the edge at 0.000 mm; the 12-16 latch twin spec puts it 1.000 mm away; the worker's read-back 1.006 mm. **The right answer was in the repo since 12-16, in the other representation** | checked: `scratch/incident_stale_geom/outline_cmp.py` |
| 4 | The guard compares CAD to `data/cad_sync/reference.json` only: mass (1 %), bores, box, placement. It does not know which outline files, snapshots or STEP copies were derived from a part. The pocket re-cut was −0.88 % mass: under the mass threshold on its own | checked: `tools/cad_sync.py`, `data/cad_sim_deps.json` |
| 5 | The guard refused anyway (other changes). Each CAD task moved its record to `audit_out/` because `tests/test_cad_sync.py::test_reference_holds_every_part_of_the_newest_read` fails if a refusing record is committed. The test rewards hiding the refusal | checked: handoffs STOPS-CAD (lines 88-98), SEAR-BUSH (441-445), TRIG-STOCK (51-53), BOW-CAD (165), LIMB-PATH (85-99) |
| 6 | Handoff "follow-ups" are not queue tasks. The accept backlog reached about 30 parts before LIMB-TWIN got it (12-17, still running). Even when done, an accept does not refresh the outline file | checked: `run2/specs/LIMB-TWIN.md` line 15 |
| 7 | SEAR-7075D (12-17, study, no SolidWorks) computed "cheeks meet the trigger at +9.43°" on the stale outline and designed a 0.30 mm pad | checked: `docs/handoffs/SEAR-7075D.md`, `docs/sear_7075d/close_ear.py` |
| 8 | The review packets held scripts, JSON and handoffs, no CAD. The reviewers were read-only with no SolidWorks. They found stale constants (axle, rest) but took the outline as given. The first judge wrote "what is unknown is the stale geometry" and still meant the constants | checked: `scratch/sear7075d/JUDGEMENT.md` line 11, packets |
| 9 | The SEAR-CAD spec put the read-back last (Part C), after Gate A, the reviews and Gabriel's approvals | checked: `run2/specs/SEAR-CAD.md` lines 21-22, 109-116 |

One honest caveat on the worker's finding: its read-back (`trigL_faces_rb_s8.json`) is of the **working copy with its
own hook attempt drawn** (face area 920 mm² against 717 mm² for the plain half; checked). The 1.0 mm at the contact
point is confirmed by the independent source in row 3. "The cheeks never touch from −1° to +14°" should be re-run once
on a read of Gabriel's untouched file. I expect the same result (the hook adds material, it does not remove any there:
estimate).

The axle move (v −1.00) is a separate matter. It was dropped because SEAR-CAD sets the trigger rest per build, not
because of stale geometry.

## 3. Scale: inventory of geometry sources

CAD times are file times in `OneDrive\PX2` (read as metadata only). 175 CAD files; 53 were saved after the twin's
mesh set (12-14); 13 after the last full read (12-17 06:43), all at 12-17 23:02 (content not checked by anyone).

| # | Source the twin or the studies read | Read on | CAD file now | Status |
|---|---|---|---|---|
| 1 | `docs/cad/CAD-D3/trigL_faces_after.json` (trigger outline, via `hw_geom`, ~25 scripts) | 12-03 | TriggerLeft 12-16 21:55 | **stale**: pocket 1.0 mm, TRIG-STOCK slot, spring channel, keyhole |
| 2 | `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` (frame plate silhouettes, `hw_geom.plates()`, drift) | 11-30 | six plates 12-16 22:15 | **stale**: STOPS-CAD boss (top z 23.0 → 25.4), new Ø3 holes, Ø6.5 → 6.0 |
| 3 | `docs/trigger_fix/trigfix_spec.json` (sear body and roller in `hw_geom.sear_B()`, `roller_B()`) | 12-03 | Sear 12-16 09:33 | **stale** for the sear body and the Ø7 bush; pivots right |
| 4 | `data/cad_sync/reference.json` (the guard's reference) | 12-05 to 12-17 | — | **stale**: about 25 parts with a real change (volume or material), e.g. Sear +25 %, TriggerLeft −2.2 %, Tensioner +26.8 %, six plates. LIMB-TWIN is on it |
| 5 | `data/meshes/px2_2026-12-14` (the twin's 3D mesh and FE mapping) | 12-14 | 53 files newer | **stale** (look and FE mapping; limb exemption known) |
| 6 | `docs/fe/inputs/*.step` plates (FE-COCK fields) | 12-04 / 12-09 | plates 12-16 | may be stale near the new boss and holes |
| 7 | Tensioner FE (TENS-ROOT2 recipe, accepted 12-12 at 15 594 mm³) | 12-12 | Tensioner 12-14, 19 773 mm³ | may be stale: recipe not re-run on the drawn part (BOW-CAD next step) |
| 8 | Latch twin spec `searbush_asbuilt_spec.json`: springs, rest, stop bolt | 12-16 11:07 | TriggerSpring, Plunger, StopBolt 12-16 21:5x | may be stale: TRIG-STOCK's follow-up "re-run the latch twin" never ran |
| 9 | `data/string_spec.json` | 12-10 | string parts 12-17 04:xx | may be stale (+0.03-0.05 % volume; LIMB-TWIN) |
| 10 | Latch twin spec: contact outlines and pivots | 12-16 | pivots equal the 12-17 read to 0.0001 mm | current (checked) |
| 11 | `docs/sear_chk/cad_profiles.json` (sear plates, S12, close sweep) | 12-16 14:47 | Sear 12-16 09:33 | current |
| 12 | NutV2 (frozen) | 12-03 | 12-03 20:25, the lock's time | current |
| 13 | `data/limb_path/*` | 12-17 | limbs 12-17 03:44 | current |
| 14 | Cam export `2026-12-14_TWIN-MESH_cam` | 12-14 | LeftCam 12-14 23:28 (volume +0.00 %) | current |

Stale 5, may be stale 4, current 5. Legacy 11-30 / 12-01 latch polygons used by drift and old tests are low risk.

### Results and decisions that rest on stale geometry

| Risk | Result or decision | Why |
|---|---|---|
| **High** | Close-stop pad: SEAR-7075D row (0.30 mm pad, gap 0.185 → 0.09-0.16), pad-alternatives study, SEAR-CAD A5 rows, Gabriel's two pad answers of 12-18 (clearance rule; "pad 0.25 bore-datum") | source 1. Already superseded by the worker. The two answers are void and should be withdrawn in the spec |
| **High** | Trigger hook: `hook_fe.py` meshes the hook on `trigger_faces()` (271 / 335 MPa row), `partb_geom.json` drives the Part B drawing | source 1; the hook's channel is in the pocket region. The worker saw a 1.14 mm mismatch when drawing. Gabriel will be asked to approve this trigger change |
| **High** | Hook centre band against the frame mid plates above z 0 (SEAR-7075D left it "to confirm in CAD") | source 2: the plates grew a boss there on 12-15 |
| **High** | Latch rows (pull floor ≥ 15 N, cap, creep) after TRIG-STOCK | source 8: spring +6.5 %, plunger +14.8 % in volume; the floor margin is 0.99 N |
| Medium | SEAR-7075C route choice (R3) and SEAR-CHK rows that use the trigger outline | source 1, after 12-16 |
| Medium | Tensioner margins at the drawn wing | source 7 |
| Medium | Plate FE fields near the STOPS-CAD boss and holes | source 6 |
| Medium | The guard itself: every new read refuses on the backlog, so a new real change is lost in the noise | source 4 |
| Medium | Twin 3D view of the trigger group, sear, stops | source 5 |
| Low | drift rows and old tests on 11-30 / 12-01 polygons; string spec; cam | legacy or tiny |

**Today's release-lock numbers** (dip 16.06-20.49°, +3.7° greased, DESIGN_LOCK line 162): they come from the latch
twin's per-build specs (design `l2cad_v-0.52`), not from `hw_geom`. Contact = frozen nut on the Ø3 nose dowel. Pivots
match the 12-17 CAD read; the nose dowel hole was checked against the CAD on 12-16 (`reread_check.json`). **Geometry
sound.** The friction values stay estimates, as the judgement says.

Tasks before 12-16 that used `hw_geom` (TRIG-STOPS, TRIG-STOPS2, SEAR-7075, SEAR-7075B, TRIG-REVIEW-CHK, FE-TRIG) ran
when the file still matched the CAD within 0.05 mm (worker). Not at risk from this cause.

## 4. Fixes by layer

| Layer | Fix | Effort | Prevents | Priority |
|---|---|---|---|---|
| (a) Trigger | SEAR-CAD, already in rework: read Gabriel's untouched TriggerLeft/Right and the mid plates; re-run the close sweep, `hook.py`, `hook_fe.py`, `partb_geom.py` and the hook-vs-plate check on them; mark the pad rows and the two pad answers void in the spec | S | drawing the hook on a wrong edge; a third pad question | 1 |
| (a) Trigger | Run TRIG-STOCK's follow-up: latch twin and TRIG-CHK1 rows on the final springs and stop | S | cutting with an unchecked pull floor | 1 |
| (d) Process | Rule in COORDINATOR.md and the builder / reviewer prompts: before a geometry question goes to Gabriel, and before an outside review of a geometric margin, the finding is reproduced on a same-day CAD read-back by the SolidWorks worker (about 10 min). Specs put the read-back first, not in Part C | S | the whole incident | 1 |
| (d) Process | Review packets list each geometry input with its file and CAD date; the judge checks inputs before arithmetic | S | reviewers auditing a wrong input | 2 |
| (b) Sync | A small manifest: each derived geometry file (outline, snapshot, STEP, mesh set, spec) names its CAD part and that file's SHA-256 at read. `cad_sync stale` hashes the OneDrive files (no SolidWorks) and lists what is behind. `hw_geom` loads through it and refuses a stale outline unless told | M | any frozen file outliving its CAD; covers ~25 scripts at one point | 2 |
| (b) Sync | Finish the accept backlog (LIMB-TWIN). Change the test so a refusing record is committed with a "pending" list, not hidden in `audit_out/` | S | the guard crying wolf; lost refusals | 2 |
| (c) Run | When a `needs_sw` task that saved CAD merges, the orchestrator queues a short CAD-RESYNC task for the parts it touched (accept, refresh derived files, re-run named recipes) | S | "the next task will do it" | 3 |
| (c) Run | One dashboard line from the stale command: "N geometry files behind the CAD" (for the coordinator, not a Gabriel card) | S | silent backlog | 3 |
| (c) Run | CUT-READY (queued) gets one acceptance line: stale list empty, or each entry explained | S | cutting on an unsynced part | 3 |

Not recommended: automatic re-ingest of everything on every CAD save, a hash gate that blocks all tasks, or more
reviewers. Hobby project: the four S items and one M item cover it.

## 5. Trust now, and re-check before cutting

Trust now:
- Release-lock decision (lubricated) and its numbers.
- The 300-draw latch batch for contact geometry (no-latch 0 of 300, engagement).
- Sear plates, S12 two-half result (sear read 12-16, after its last save).
- The frozen nut. The limb path (12-17).
- Everything in the trigger group decided before 12-16.

Re-check before cutting (next week):
1. Trigger hook rows and Part B geometry on the real trigger outline.
2. Hook centre band against the mid plates with the STOPS-CAD boss.
3. Close sweep on Gabriel's untouched trigger (confirm "no contact").
4. Latch rows after TRIG-STOCK (springs, plunger, stop bolt).
5. Tensioner FE recipe on the drawn part.
6. The 13 files saved 12-17 23:02: one read to confirm nothing moved.

## 6. Files

- `scratch/incident_stale_geom/outline_cmp.py`: the three-outline check (CAD-D3, read-back, latch twin specs).
- `scratch/incident_stale_geom/ref_vs_read.py`, `ref_vs_1217_read.json`: reference against the 12-17 read (volume and
  material lines are reliable; box and placement lines are noisy, the read is in another pose).
- `scratch/incident_stale_geom/scale.png`, `scale_pic.py`: the picture.
