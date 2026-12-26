---
name: screen-recording-and-ui-zoom-choreography
description: Use when editing mobile or desktop screen recordings of AI tools, terminals, web apps, or software demos with smooth ease-out UI zooms, clean studio window framing, speed-ramped dead-frame removal, and mobile-first readability.
---

# Screen-Recording & UI Zoom Choreography

## When to use
Use when editing mobile or desktop screen recordings, AI tools, terminal workflows, web apps, dashboards, or editing software, so real UI stays crisp and readable on phones, zooms feel smooth and intentional, and presentation matches real studio software demos (Linear, Notion, Figma, Framer) with zero AI-generic HUD clutter.

## Technique Families
- Dynamic UI Zoom & Camera Follow
- Clean Window Framing & Soft Layered Depth
- Speed-Ramped Workflow Compression

## Key Techniques
1. **Real High-Resolution Capture & Presentation:**
   - Capture the actual interface at `2x` device scale (`>= 1440x900` desktop or native mobile), never redraw UI as fake coded rectangles.
   - Present recordings either full-bleed or inside a clean minimal browser/window frame (`18–24 px` radius, subtle `1 px` hairline `rgba(0,0,0,0.08)` or `rgba(255,255,255,0.08)`, soft multi-layered drop shadow). Match light UI to a warm off-white canvas (`#F3F0EA` / `#FAFAFA`) and dark UI to a near-black canvas (`#0A0A0B`).
   - **BANNED:** Never wrap screen recordings in glowing cyan/green borders, sci-fi corner brackets, HUD grids, scan lines, or fake monospace telemetry bars.
2. **Pacing & Dead-Frame Elimination:**
   - Cut every waiting/loading spinner, typing hesitation, and aimless cursor drift. Speed-ramp long typing or rendering sequences (`3x–8x` with smooth ease-in/ease-out) down to **0.8–1.5 seconds**, then snap back to `1x` for the result.
   - Never hold a full uncropped desktop screen for more than **2.5 seconds** when the viewer only needs to read one button, prompt, or output line.
3. **Zoom Choreography:**
   - Punch in **140%–240%** onto the exact prompt box, command, or button with an **18–30 frame (`600–1000 ms` cinematic or `200–320 ms` snappy) cubic ease-in-out / ease-out** zoom (never linear robotic pans).
   - On 9:16 vertical exports, size the UI window to **85–90% of frame width** so real text remains readable on phones; keep any system cursor moving on natural arcs.
   - Keep a **picture-in-picture (PiP)** talking head clean and unobtrusive during explanations, and hide PiP whenever full-screen UI detail needs the space.
4. **Visual Hierarchy & Focus:**
   - Draw the viewer's eye through **framing, subtle surrounding dimming (20–35%), or gentle depth-of-field blur**, never loud neon highlight boxes.
   - Keep supporting copy outside the UI to a single short headline (`Inter`, `Geist`, or `Instrument Serif`) and at most one brief supporting line.
5. **Audio Sync:**
   - Sync subtle, realistic tap, click, or soft whoosh SFX (`-18` to `-14 dBFS`) to zoom-ins and clicks so actions feel tactile without sounding synthetic.
   - Let voiceover lead the screen action by **100–200 ms** so the viewer hears what to look for just before the zoom lands.

## Retention Rules
- Test every UI frame at 6-inch phone size: if a button or line isn't readable, zoom tighter rather than slapping a coded card over it.
- Avoid jittery micro-pans; lock onto one clear focal area per beat.

## Output Format
Deliver:
1. **UI Choreography Shot List:** timecode, real screen state, zoom % and anchor target, speed-ramp factor, focus dimming/blur, PiP state, and SFX cue.
2. **CapCut / Premiere / Remotion / ffmpeg Recipe:** cubic ease-out keyframe curves, clean window-frame radius/hairline/soft-shadow specs, speed-ramp settings, and `-14 LUFS` audio master.
3. **Pre-Flight Checklist:** real `2x` capture readable at mobile size, zero dead loading frames, smooth ease-out zoom curves, zero neon borders/HUD brackets, and unobstructed PiP.