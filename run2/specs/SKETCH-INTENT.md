# SKETCH-INTENT: agents draw parts he can edit by hand

## Why
Gabriel 12-23 ~21:55, looking at a cam an agent had drawn with raw lines: "None of the sketches are defined... That was one of the first things we did in the run, establish an agent skill to define everything with easily human editable dimensions... I'm guessing this is the case everywhere in the CAD now. We need to queue going over everything and if needed making a task of getting this skill good". Measured the same evening on copies of his parts: in `LeftCam` all 40 sketches are "fully defined", but the 28 made by agents carry 301 dimensions, 125 of them odd values (4.7439, 12.0886, 3.5805...), every one named D1, D2..., in 28 small patch features. The status is green and nobody can edit it. Cause: agents take the outline from a calculation or an OCC script, draw its coordinates, then `sketch_define` dimensions what is there; its rule "nothing moves" keeps every odd number, and no step looks at whether a person can use the result.

**His correction, 12-23 ~22:10 (this decides the priority):** "I over reacted the agents just defined later on, I thought there was literally no dimensions. Still the CAD is a lot of agglomerated features instead of correcting for earlier on." So the main fault is patch features stacked at the end of the tree instead of the original sketch or feature corrected (his standing rule 12). Odd or unnamed dimensions come second: put right in what is redrawn anyway, no renaming pass for its own sake.

## Inputs to use, not re-derive
- GG-SolidWorks-MCP: `sw2025/sw_helpers.py` (`sketch_*`), `sw2025/docs/SKETCH_METHOD.md`, `skills/solidworks-2025-mcp/SKILL.md`, `skills/solidworks-rehearse-replay`. `docs/cad/sketch_method/`, `docs/cad/CAM-DRYPROOF-CAD/edit.py` (its `sketch()` is the pattern to replace).

## Lock lines
`run2/lock/6_solidworks.md` "every sketch you create or edit ends fully defined" and "Sketches a person can edit" (12-23); `OneDrive/PX2/CLAUDE.md` SolidWorks work 11-17.

## Steps
1. **`sketch_quality(doc)`** in `sw_helpers.py`: per sketch and per part: status, segments, dimensions, odd values (not a multiple of 0.05 mm / 0.5 deg, unless listed as computed with a reason), points located by two bare coordinates, default names (D1, Sketch12, Boss-Extrude4), splines, feature count and features under 0.5 mm3. Reads only, works on a read-only document. A short verdict: editable yes/no and why. Tested on `LeftCam` (must say no) and on a sketch of his own such as its `Sketch1` (must say yes).
2. **Draw from intent, not from coordinates:** `sketch_from_intent(...)` or a small set of calls: the agent lists the lines, arcs, relations and NAMED dimensions with round values (`PostArm_Width = 12`, `WindowCorner_R = 3`), relations first (tangent, concentric, equal, symmetric, offset from an existing edge), each dimension from a real datum (bore, post centre, outer edge). The sketch solves from those; the coordinates are the result, not the input. A value shared by several features is one named dimension or global variable, linked by equation. Dimension text placed clear of the geometry. A number that must stay odd (a track, a fit, a frame coordinate) is named and says why.
3. **Round where the shape is chosen:** a script that turns an optimised outline into round radii, centres and widths within a tolerance (default 0.05 mm) and reports the largest distance and volume change, so the calculation runs on the rounded shape. Never on tracks, bores, fits, frozen parts.
4. **First in importance: correct the original, don't stack.** Before any edit the agent asks which existing sketch or feature makes this wall, and changes that one; a new feature only for a shape no existing one makes or a real separate machining operation. Tool: `patch_audit(doc)` lists the features that only correct an earlier one (a boss filling an earlier cut, a cut trimming an earlier boss, a fillet on a patch edge, a sketch repeating an earlier outline) and the feature each belongs in; and a fold recipe: roll back, edit the original sketch, delete the patch, keep the faces that carry mates or derived parts, compare volume and box. The recipe is proved on a copy of `LeftCam`: a few of its patches folded, same shape within 0.001 mm.
5. **The proof is an edit:** `edit_test(doc, [(dimension, new value)...])` on a copy: change three named dimensions one at a time, rebuild, 0 errors, the shape changes as meant, value restored.
6. **Make it the only road:** builder and auditor prompts, the spec template and both skills say it in a few lines; a CAD task's handoff carries the `sketch_quality` table and the edit test; the auditor fails a CAD task without them. A demo or a throw-away part follows it too.
7. **Show it:** from an empty part, build the base of the left cam (plate, windows, bore, posts, both grooves; no strength patches) with this method, timed, on a new part in `C:/PX2work/sw_jobs/SKETCH-INTENT/`. Then a picture for him: one sketch old (LeftCam's `Sketch_NeckPad`) against the new way, readable dimensions. The script stays so it can be replayed live for him in about a minute.

## Done when
`sketch_quality` says "editable" on the demo cam with 0 odd unnamed values, the edit test passes on it, a second agent given only the skill and a one-paragraph brief for a small bracket gets "editable" too, and the prompts and the audit ask for it.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit (copies and new parts only; none of his files is opened for writing). Audit tier hint: full

## Out of scope; stop and park if
Editing his real parts (CAD-SKETCH-SWEEP). SolidWorks' own "Fully Define Sketch" (his rule: never).
