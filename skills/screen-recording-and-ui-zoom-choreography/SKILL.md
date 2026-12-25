---
name: "Screen-Recording & UI Zoom Choreography"
description: "Use when editing mobile or desktop screen recordings of AI tools, terminals, or apps to add smooth zoom-ins, spotlight focus, speed-ramped loading trims, and readable layouts."
---

# Screen-Recording & UI Zoom Choreography

## When to use
Use when editing mobile or desktop screen recordings—AI tools (like Claude Code), terminal workflows, web apps, dashboards, or editing software—so small UI text stays readable on phones and every action feels crisp and intentional.

## Technique Families
- Dynamic UI Zoom & Camera Follow
- Masking / Spotlight Focus
- Speed-Ramped Workflow Compression

## Key Techniques
1. **Pacing & Dead-Frame Elimination:**
   - Cut every waiting/loading spinner, typing hesitation, and aimless cursor drift. Speed-ramp long typing or rendering sequences (`3x–8x` with smooth ease-in/ease-out) down to **0.8–1.5 seconds**, then snap back to `1x` for the result.
   - Never hold a full uncropped desktop or phone screen for more than **2.5 seconds** when the viewer only needs to read one button, prompt, or output line.
2. **Zoom Choreography:**
   - Punch in **140%–240%** onto the exact prompt box, terminal command, or button with a **200–320 ms cubic ease-out** zoom (never linear robotic pans).
   - Keep a **picture-in-picture (PiP)** talking head (small rounded corner bubble or clean side panel) during key explanations so human presence stays alive, and hide the PiP whenever full-screen UI detail needs the space.
3. **Visual Hierarchy & Spotlight:**
   - Dim surrounding UI by **25–40%** or draw a crisp **2 px accent border / highlight box** around the active line so the viewer's eye lands in under 0.3 seconds.
   - On 16:9 timelines showing a 9:16 mobile screen recording, place the phone in a clean centered device frame over a subtle dark blurred/textured backdrop, using the left/right margins for numbered step titles or key callouts.
4. **Audio Sync:**
   - Sync subtle mechanical tap, click, or soft whoosh SFX (`-18` to `-14 dBFS`) to zoom-ins and button clicks so screen actions feel tactile without becoming noisy.
   - Keep voiceover leading the screen action by **100–200 ms** so the viewer hears what to look for just before the zoom lands.
5. **Structure:**
   - Establish full interface briefly (0.8–1.2s) -> Zoom to exact input/action -> Speed-ramp processing -> Snap to finished output.

## Retention Rules
- Test every UI frame at small phone-screen size: if a prompt or button can't be read comfortably on a phone, zoom tighter or re-typeset the key line as a clean overlay card.
- Avoid jittery micro-pans; lock onto one clear focal area per beat.

## Output Format
Deliver:
1. **UI Choreography Shot List:** timecode, screen state, zoom % and anchor target, speed-ramp factor, spotlight/box callout, PiP state, and SFX cue.
2. **CapCut / ffmpeg Recipe:** keyframe easing curves, device-frame layout coordinates, speed-ramp curve settings, and vignette/dimming layer values.
3. **Pre-Flight Checklist:** mobile readability check, zero dead loading frames, smooth ease-out zoom curves, and crisp PiP masking.
