# Spec for CAD-TOOLS: review how the agents work in SolidWorks, and build a CAD toolbox for future agents

Added 2026-12-03 20:30 by the coordinator. Gabriel's words: "Next CAD task should be meta reviewing Solidworks workflow, since the MCP is barely optimized by us, an agent should take a look at the CAD logs and next time Solidworks is available and setup a toolbox for future agents for cad in general not just the sketches like we already did."

This is the **next SolidWorks task**: every remaining CAD task waits on it.

## What exists
- **The MCP server:** `C:\Users\gabri\Documents\GitHub\GG-SolidWorks-MCP\sw2025\server.py`. It offers `sw_run_script`, `sw_tree`, `sw_screenshot`, `sw_api_lookup` and `sw_job_result`, plus background jobs and a fast mode.
- **The helpers:** `sw_helpers.py`. They include the sketch toolbox (`sketch_define` and the other `sketch_*` functions, commit 782825a, not pushed) and general helpers such as `components`, `features`, `snapshot_positions`, `compare_positions`, `whats_wrong` and `save_dirty`.
- **Agent knowledge:**
  - the skill notes `solidworks-2025-mcp` (find them under `C:\Users\gabri\AppData\Local\Claude-Data\...\skills\solidworks-2025-mcp\SKILL.md`, or ask the coordinator);
  - `docs/cad/sketch_method/METHOD.md`;
  - DESIGN_LOCK section 6.

## Step 1: review (no SolidWorks needed; do it first)
Read the CAD builder transcripts in `C:\PX2work\run2_state\logs\*CAD-*_builder.json`: CAD-S, CAD-C, CAD-D, CAD-D2, CAD-A, CAD-A2, CAD-D3, CAD-B, and CAD-D1 if finished. Also read the `docs/cad/*.md` change logs. They are large: parse them with a script; don't read them whole. Measure:
- **Where the time went:** the duration of each `sw_*` call; the share of time in SolidWorks against reading or thinking; timeouts; hung calls and modal dialogs; restarts.
- **What was rewritten again and again:** boilerplate scripts that recur across tasks (backup, snapshot and compare, open, activate and save, rebuild-error audit, feature creation, materials, mates, interference, mass properties, export, screenshots, finding faces and edges).
- **API dead ends:** calls that failed, needed several tries, or whose signatures had to be looked up, plus the workaround that finally worked.
- **Errors that reached an audit:** what CAD auditors flagged, and which tool would have prevented it.

Write the ranked friction list with numbers: minutes lost, how many tasks were hit.

## Defects Gabriel found that got past the audits (12-03 20:40): diagnose them, and build checks that catch them
His words: "the cams don't have concave filleted grooves anymore after the previous agent modified them, that's not normal, the limb tips are not machineable because of the end cap being slot shaped and creating a 'circle between two walls' impossible corner."
1. **Cam:** the concave fillets in the string or cable grooves are gone after an agent's edit (likely CAD-A). Find which task and which call removed them: the transcript, `docs/cad/CAD-A.md`, and a comparison with the backup zip taken before CAD-A (`C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-A_run2.zip`, opened as a **copy** in `cad_scratch`). Was it a rebuild that silently dropped a fillet, a sketch edit that broke its edge references, or a deliberate change?
2. **Limb tip end cap:** the slot-shaped end leaves a round end between two walls. That is an internal corner a flat end mill can't cut: a "circle between two walls". Find which task drew it (likely CAD-B or AS-SIZE's tip clamp), and why nothing flagged it.
3. **Build the detectors** as toolbox helpers:
   - a **feature and face inventory diff**: fillets, face types, counts and radii, edge counts per body, before and after an edit, which flags any fillet or face that disappeared or changed type;
   - a **manufacturability check** for parts machined lying flat: profile internal corners against the tool radius (≥ R1.1, R0.6 strict minimum, DESIGN_LOCK section 6), slot widths against tool diameters, and pockets or round-ended features a flat end mill can't reach.
4. **Run both detectors read-only on every part the agents have touched** (`docs/cad/*.md` lists them). Use copies if a check needs to modify anything. List every defect found, with part, feature, what's wrong and the likely cause.

5. **Fillets and chamfers that survive a profile change** (Gabriel, 12-03 21:00): "change the boss shape and get the fillets and chamfers to work again. This last part is something [the] SolidWorks toolkit agent should take good care of."
   - Build a helper that **records a part's fillets and chamfers** (feature, radius or size, which edges by their geometric role), and **re-applies or repairs them after a sketch or profile edit**, matching the new edges by role, not by stale IDs.
   - It reports every fillet or chamfer that couldn't be re-applied, using the inventory diff above.
   - Test it on a **copy of the Tensioner** in `cad_scratch`: reshape a wing boss (any plausible change), then show the fillets and chamfers come back and the inventory diff is clean.
   - CAD-A3 uses this helper when it reshapes the real Tensioner wings along the cable force (TENS-OPT).

**CAD-FIX** (a separate task, after this one) fixes them in the real CAD using your tools. Your list is its input: write it to `docs/cad/toolbox/defects_found.md`.

## Step 2: toolbox (SolidWorks, when it is free)
Add tested helpers to `sw_helpers.py`, or to a new module it imports such as `cad_tools.py`, for the top items of the friction list. Likely candidates (let the data decide):
- **Session safety:**
  - backup zip;
  - snapshot and compare in every configuration;
  - a check for a modal dialog before and after calls;
  - safe open, activate and close;
  - save after each feature, with a verify;
  - a `with_dim_input_off` wrapper.
- **Feature builders that take a defined sketch:** extrude or cut (blind or through), revolve, fillet and chamfer by edge selection, simple holes and patterns, mirror. Each returns the feature, its error code and the volume delta.
- **Selection helpers:** a face or edge by position, normal or radius, in part or assembly context, with stable names.
- **Checks:**
  - a rebuild-error and What's-Wrong audit;
  - an interference check between named components;
  - mass and volume per part;
  - mates' health in every configuration;
  - a "nothing moved" report.
- **Outputs:** STEP export; PDF of a simple dimensioned drawing from a template (it will be needed for quote packs); standard-view screenshots.
- **Timing:** a `timed` log per call, so future reviews can measure.

Test every helper on **copies** of PX2 parts in a scratch folder (`C:\PX2work\cad_scratch\`), never on the live CAD, and keep the test script so it can be re-run. Commit to a **new local branch** in GG-SolidWorks-MCP (no push). Keep the existing functions compatible: agents already rely on them.

## Step 3: how-to for agents
Write `docs/cad/toolbox/CAD_TOOLBOX.md`. It must be short and practical:
- each helper: what it does, a call example, and its pitfalls;
- the standard opening and closing recipe for a CAD task (backup, snapshot, work, check, save, compare);
- the API dead ends to avoid.
Propose one paragraph for DESIGN_LOCK section 6 that points every CAD task to it. The coordinator applies it.

## Rules
- SolidWorks is one job at a time. Gabriel does not use it while agents work.
- If it hangs on a dialog, say so in the result; the coordinator may restart it.
- Change no PX2 CAD file: only copies in `cad_scratch`.
- Touch nothing outside `C:\PX2work`, the OneDrive PX2 folder and the GG-SolidWorks-MCP repo. Never push.

## Output
- `docs/handoffs/CAD-TOOLS.md`: the friction list with numbers; what was built; the test results; before and after timing for one typical operation; `## Decisions`.
- `docs/cad/toolbox/CAD_TOOLBOX.md`.
- `docs/cad/toolbox/defects_found.md`: the scan results, the input to CAD-FIX.
- Why the CAD audits missed these defects, and a proposed audit checklist item.
- The GG-SolidWorks-MCP branch name and commit.
