# PX2 Digital Twin: Interface Design Director Brief

You are the design director for the final interface of the PX2 digital twin. You decide what it looks like and you build it. This brief explains what the interface has to achieve and why. How to get there is up to you.

Gabriel (owner) reviews your design direction once before you build it out (see section 6). Other than that, use your own judgment.

---

## 1. What PX2 is

PX2 is a pistol-scale, reverse-draw compound crossbow that Gabriel designed and is machining himself, mostly in 7075-T6 aluminium. It targets about 100 lb of draw weight over a ~150 mm power stroke. The main subsystems are:

- **Limbs**: split pultruded E-glass limbs, four in total, with the cam axle held in double shear between paired tips.
- **Cams**: an 8 mm string track and a 16 mm cable track, riding on HK0608 needle bearings.
- **Riser**: two halves split along the centreline.
- **Trigger group**: a rolling nut, an intermediate sear and a trigger blade, with hardened contact inserts.
- **Cocking mechanism**: a lever drives a midarm, which pulls linked sliders that draw the string back to the nut.

Over the past weeks a fleet of agents built a digital twin of all of this. Each subsystem has its own simulation, and every one was independently audited. The audits checked the starting assumptions as well as the results. The twin found enough design flaws to save several physical prototypes. It is now close to finished, and most subsystems are validated.

The engineering work is done. Your job is to make that work visible.

## 2. The intent

Gabriel's wording: **a Tony Stark workstation, but for his crossbow.** It should look like serious engineering. It should not look like a toy or a science-fiction film prop.

The real test is this: **a simulation engineer scrolling LinkedIn stops and stares for 30 seconds.** Within that time they should understand that this is not a one-afternoon AI demo. It is a dashboard that pulls together many coupled, validated simulations of a real mechanism, and it was built over weeks.

The audience, in order of importance:
1. Simulation, mechanical and manufacturing engineers. They will look for the signs that the work is real.
2. Recruiters and engineering managers. They need to get it in about 3 seconds, without any explanation.
3. Gabriel himself. This is also his working engineering tool. The showcase and the tool are one and the same, so nothing you add should make it less useful for engineering.

## 3. What makes an engineer believe it is real

Generic sci-fi dashboards fail with expert viewers because they show *decoration*. Experts trust *evidence*. Design around these signals:

- **One timeline drives everything.** A single scrubber or playback position should move the 3D view, the trigger section view, every curve cursor and every readout together. The strongest proof that the simulations are aggregated is seeing many views agree with each other at the same instant. Treat this synchronisation as the backbone of the whole interface.
- **Curves that show the physics.** The draw force curve with its let-off valley, cam rotation against draw, limb strain against the fatigue limit, and contact forces at the sear and nut through the shot. Each should have a live cursor at the current timeline position. Show limits and margins as lines on the plots, not only as text.
- **Cross-checks shown openly.** The ballistic launch is modelled two ways, as an energy balance and in the time domain. Showing both, with the difference between them, is very convincing to an expert. Use the same treatment anywhere two models or two sources are compared.
- **Validation status as a feature.** Include a compact matrix of subsystems with their audit status: validated, or open with the reason. That is what distinguishes a twin from an animation. Do not hide any red items; honest status earns more trust than a wall of green.
- **Units, real values and real part names everywhere.** Use N, mm, %, m/s and J. Use the real geometry. Give the actual safety margins, not vague "OK" labels.
- **The trigger as a live section view.** A side window should show a 2D section through the nut, sear and trigger, moving in sync with the timeline. Show the contact points, the contact force vectors and the engagement depth. The trigger parts are 2.5D (stacked layers), so make the layers readable; the current twin does not show them well. Experts will look at this window the longest.
- **Energy accounting.** Show where the stored energy goes during the shot: into the bolt, the string, the limbs and the cams, plus losses. A stacked bar or a flow diagram makes the physics visible at a glance.

Anything the data cannot support should not appear on screen.

## 4. Layout direction (a starting point, not a specification)

Gabriel pictures a large central 3D view, surrounded by smaller synchronised windows: the live trigger section, force curves and the like. One possible arrangement:

- **Centre**: the 3D assembly with a realistic look and an engineering look, plus toggles for force vectors, the string path and load colouring.
- **Side windows**: the trigger section; the draw force curve; limb strain; contact forces; ballistic energy split.
- **Bottom**: the master timeline for the whole cycle (cocking → latched → shot → after the shot), with marked events such as nut lock, sear release, string leaving the nut and bolt leaving the string.
- **A strip or corner**: the validation matrix and the key readouts at the current timeline position.

Feel free to challenge this layout. Gabriel's existing intent for the twin still applies: one timeline of the full cycle, zoomed views of sub-mechanisms, a switch between realistic and engineering looks, and toggles for force vectors and similar overlays.

## 5. Visual language

- Aim for an **instrument, not a movie prop**. Good references are flight test telemetry, motorsport data acquisition, high-end CAE post-processing and mission control. Each of these is dense, calm and precise, with a clear visual hierarchy.
- A dark theme is fine. Use colour to carry *meaning*, for example load intensity, a margin to a limit, or which subsystem a curve belongs to. Do not use colour as decoration.
- Keep the density high but organised. Experts enjoy dense displays, as long as the hierarchy is clear: a clear focal point, secondary windows, then detail.
- Use a monospace or tabular font for numbers, so that live values do not jitter while they change.
- **Avoid**: fake scrolling hexadecimal or code, glow and bloom everywhere, scan lines, fake HUD brackets with nothing in them, generic admin-template cards, default AI-style purple gradients, emoji, and numbers that move without meaning anything.
- If a frontend design skill is available, use it.

## 6. How to proceed

1. **Survey before designing.** Read the current twin interface code and list every data stream that is actually available: each simulation's outputs, their time bases, units and audit status. Note which views or charts the data can genuinely support, and which ones it cannot.
2. **Design checkpoint.** Produce one or two concrete layout directions as rendered screenshots of the real interface with real data, not sketches. Add a short note for each explaining what it shows and why. Notify Gabriel and wait for his choice or corrections before building everything out.
3. **Build** the chosen direction into the twin page.
4. **Self-review against the 30-second test** (section 8) using screenshots, and fix what fails.

## 7. Hard rules

- **No invented data.** Every number, curve and vector on screen must come from the twin's simulations or from the CAD. If a view you want is missing data, either leave it out or flag it to Gabriel as a gap. Never fake a placeholder that looks like a result.
- **Do not change the simulations, the solver results or the CAD.** You change only the presentation layer. If you find a bug in a simulation, report it; do not patch around it in the display.
- **Do not change the existing engineering functions.** Gabriel can still edit inputs (strings and anchors, limbs, bolt, friction, tolerances) and see all the downstream results update.
- **Performance.** Scrubbing the timeline must stay smooth with every window open. Laggy synchronisation ruins the effect completely.
- Explain any issues to Gabriel in plain mechanical terms. Do not use internal task codes.
- Archive old files instead of deleting them. The twin code lives in the `px2-twin` repository.

## 8. Deliverables

1. **The redesigned twin page**, fully working, with all windows synchronised to the master timeline.
2. **A presentation mode**: no editing controls, a clean composition, and a fixed resolution suitable for capture. It should work in 16:9 and in a 4:5 crop for the LinkedIn feed.
3. **A record mode**: a scripted camera path and timeline playback for a 30–60 second video of the full cycle. It should start on the whole assembly, push in on the trigger section during the shot, and end on the validation matrix. Assume viewers watch muted on a phone, so the video must be readable without sound and on a small screen.
4. **Three hero stills**: the full workstation; the trigger close-up at the moment of sear release; the ballistic and energy view.
5. **A short README** that lists every window with its data source, its validation status and what it shows.

**Definition of done:** show a still to someone who has never seen the project. Within 3 seconds they should say "what is this?". Within 30 seconds an engineer should have found at least three things that convince them the work is real: synchronised views, cross-checked models and honest validation status. If the screen only looks pretty, it is not done.
