# DRY-FIX: does today's bow bend or break in a dry fire, and the smallest change that makes it survive

Part 2 of the dry-fire study, after DRY-LOADS (loads, cutter envelope, stop places) and FE-1212 (the cam's final corner).
A study: no CAD edit, nothing applied. Gabriel's request is quoted in `run2/specs/DRY-LOADS.md`.

Two different questions, always answered separately:
- **No yield:** every part stays elastic. This is the rule in DESIGN_LOCK section 2. Its "EA 1200 kN" is a band no real cord
  reaches (STR-SIZE: 289 kN at most), so judge at today's string, 222.5 kN, and the top of its band, 270.2 kN. Report
  1200 kN as one scaled line. Whether the rule itself changes is Gabriel's decision.
- **No break:** a part may take a permanent mark but nothing cracks, folds or lets go of the string, and the bow is safe to
  uncock and inspect.

## 0. Inputs (coordinator 12-13 00:40)
- **The cam is FE-1212's trial 7**, final on stress (357.2 MPa, margin 1.41 in the 154 gr shot, simulated). FE-1212 is not merged
  (it waits for Gabriel's CAD edit), so read from its branch: `git show run2/FE-1212:docs/fe/inputs/LeftCam_2026-12-12_trial7.step`,
  `docs/fe/fe1212/cam1212_trial7.json`, `run_cam1212.py` and the session 8-9 notes in `docs/handoffs/FE-1212.md`. Copy
  what you need into `docs/dryfire/`; don't merge that branch and don't edit its files.
- **Winder** solves until 08:30 on 12-13; no long solve there after 07:30, then solves run on this PC (memory limits below). Do the
  big cam solves first. FE-1212 may use the same runner: one solve at a time.

## 1. Today's parts, at DRY-LOADS' true peak loads
- The cam as Gabriel last saved it (or FE-1212's approved shape), the Tensioner of 12-12, and the LimbClamp wall (until
  now a hand calculation). Riser, cable knob and cables: scale the existing converged results, re-solve only if a scaled
  margin is under 1.2.
- First elastic. For a part past yield, an elastic-plastic solve: permanent shape change at the string and cable seats,
  peak plastic strain against a sourced 7075-T6 figure, and the load at which the part folds. FE-BOW put the old
  Tensioner's fold at about 2575-3209 N, inside the range of the expected cable load, so do the Tensioner first.
- Two mesh densities on whatever decides a verdict, the plastic ones included. A single-mesh number is indicative.

## 2. Options, each on its own and then combined
1. **Cam within the cutter's envelope** (DRY-LOADS B): the widest posts the 3 mm shank allows, the best root rounds, and the
   oval or teardrop post if it helps. FE-CAM's earlier try (post R5.2, H1 boss R10.2) helped the main post (989 → 515 MPa)
   and made the H1 root worse (1365 → 1508 MPa), because the sharp step beside it took the load. That step is rounded now.
2. **Steel in the post, two forms** (Gabriel 12-13, "Oblong cam post is acceptable if it can help wisthand dry fire.  I was
   also thinking steel pin in the post"). So the oval post is accepted if it helps, and steel in the post is his own idea: it is
   to be studied, not decided. Coordinator hand figures below are beam estimates at the post root, not simulated:
   - **(a) A steel core inside the aluminium post.** The groove root is R2.5, so a core above about 3.5 mm leaves under
     0.75 mm of wall. Root stress drops only 3 % with a 3 mm core and 10 % with 4 mm (perfect bond assumed). The groove
     section gains more. An oval post has room for a larger core or two pins: check that too.
   - **(b) The whole post as a hard steel pin**, groove turned on the pin, pressed or bonded into the cam. Same nominal
     stress at 8 mm as today, but steel takes 2-3 times as much, and nothing has to be cut round the post. The weak place moves to the
     socket: check bearing and hoop stress, wall left round the hole, creeping or turning loose over many shots, what holds
     the pin axially, and what keeps the string on it. Give the press fit or the glue with its source.
   - For both: bought dowel or turned part, steel and hardness with a source, mass and inertia, his tools, and whether
     the cam's fixture still works ("the primary post stays solid" was a fixture rule; list what replaces it).
   - Compare (a), (b), the oval post and oval + steel at the same loads: unstopped, and with the stops.
   - The same question for the H1 cable boss (the lowest margin, 0.46), where the fixture hole is.
3. **Tensioner and LimbClamp:** the smallest thickness or root change; also the knob kept to the (b) end of the slot.
4. **A stop**, at DRY-LOADS' best place: the loads that remain on each part, and the stress in the stop and its mount.
5. **A latch that blocks without a bolt:** it makes a dry fire unlikely. It does not count as surviving one.

For each: what is left over or under the limit, mass and inertia change, bolt energy and speed against the 11 J floor,
limb strain, what has to be re-cut or re-made, whether Gabriel can machine it with his tools, and which functions of the
part are kept (list them first). Screen on one mesh, then converge only the recommended set.

## 3. The answer
One table, one recommendation, and the cheapest package for each question (no yield, no break). If no sensible package
reaches "no yield", say so plainly with the best margin found. Write a decision card for Gabriel only for what is his.

## Limits
- Memory: no fine cam solve below 8 GB of free commit, one heavy solve at a time; Winder if it is back.
- Change no test, limit, CAD file or twin default. Label every number simulated, scaled, assumed or measured.

## Hand over
`docs/handoffs/DRY-FIX.md`: a plain summary for Gabriel first, then the table, then `## Decisions`. Scripts and data in
`docs/dryfire/`, FE studies in `data/fe_fields/manifest.d/DRY-FIX.json` only if a field is meant for the twin.
