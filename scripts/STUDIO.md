# Video Edit Lab Studio

Open a rough cut in a browser, change it and render those decisions against the originals. The browser uses lower-resolution copies and does not upload them. Keep the project private. It contains full source previews, including footage outside the selected ranges.

## First edit

From the repository root install the [standard dependencies](README.md#setup). Then try the two included recordings.

```sh
python3 scripts/studio.py --clips showcase/05_kinetic-type-depth-masking.mp4 showcase/07_cinematic-4stem-sound-design.mp4 --out-dir out/studio
```

Open `out/studio/index.html` in a desktop browser with H.264 support. Choose an interesting moment and click **Split here**. Use **Move earlier**, **Move later**, **Remove shot** and **Undo** to refine the sequence. Start and end are source times in seconds. Set a role and record why the shot belongs. Save changes with **Export story** before closing the tab. The page has no autosave.

Move the downloaded `story.json` into the repository root for the command below. The renderer matches each filename against explicitly supplied sources.

```sh
python3 scripts/run_pipeline.py --clips showcase/05_kinetic-type-depth-masking.mp4 showcase/07_cinematic-4stem-sound-design.mp4 --story story.json --out-dir out/master
```

Use `--story story.json` to reopen an edit with Studio in a new output directory. Use the same `--fps` for preview and render (default 24). Studio shows the source aspect ratio and approximate motion cues. Check the final grade, crop, typography and frame timing on the MP4. For short projects `--embed` includes the previews inside one HTML file. The editor needs the original clips for a full-resolution render.

## Find moments and choose a cutaway

Each source range is sampled up to three times a second, capped at 60 samples. Click a time to inspect the largest picture change or a detected face. A change could be a camera move, a cut or a flash.

`--landmarks` enables optional pose and face geometry checks. Use a compatible Python environment with `mediapipe==0.10.21` and NumPy 1.x. The sample checks look for a raised hand, inverted shoulders, an open mouth or lifted mouth corners. These are fallible visual hints. They do not identify a person, judge emotion or decide where to cut.

For a cutaway, supply a folder with `--broll` to both commands. Give files unique names. Add descriptions using `--tags tags.json`.

```json
{
  "wide.mp4": "floorwork hand landing",
  "detail.mp4": "closeup of the hand landing",
  "pour.mp4": "milk pouring into coffee"
}
```

Studio ranks filenames and tags by words shared with the source description, reason and overlapping transcript. The suggestion shows the matching terms. The editor chooses the insert. No candidate is forced when nothing matches. Changing the shot text or splitting a shot requires reopening the exported story to recompute suggestions.

Set **At** relative to the start of the shot, **Length** for the insert and **Source** for the first second inside the cutaway. The renderer fits the insert to the output and keeps A-roll sound. It writes picture inserts to V2 of OTIO and FCPXML. The basic EDL represents the primary cuts. A moving callout has a label and two positions, expressed as percentages in the editor and fractions in the story. The ring moves between these points over the specified interval. It is burned into the MP4 and marked in the timeline. It does not track an object automatically.

```json
{"shots":[{"clip":"wide.mp4","in":0,"seconds":4,"role":"action","why":"Follow the supporting hand.",
  "insert":{"clip":"detail.mp4","at":2,"in":1,"seconds":1.5},
  "callout":{"label":"Support arm","at":2,"seconds":1.2,"from":[0.54,0.64],"to":[0.49,0.64]}}]}
```

## Spoken edits

Install `faster-whisper` and supply a local CTranslate2 Whisper model directory with `--transcribe /path/to/model`. The CPU transcription writes per-source `speech-N.json` and SRT files. Check words, especially names and amounts. Edit wording in the browser and choose **Export captions** for final timeline times. If a split crosses a phrase, revise that boundary before exporting captions. Pass the corrected file to the renderer with `--captions captions.srt`. The exported story does not include transcript corrections. Keep the SRT too.

- For isolated left and right microphones use `--split-speakers`. The louder channel must dominate for a label to be assigned. Mixed stereo, music and cross-talk can mislead this check.
- For a mixed interview, optionally install `pyannote.audio` with its compatible dependencies. Use `--diarize /path/to/local/pipeline` with a fully provisioned pipeline. Labels describe anonymous turns within a recording. Check overlaps and assign actual names yourself.
- Both options require `--transcribe`. Uncertain turns are labelled UNKNOWN. The rough cut tool can read the generated segment JSON.

## Learn from feedback

Select **Save taste** only when you approve the sequence. Use the downloaded `taste.json` with `--taste taste.json` on future Studio runs. Each approval adds shot durations, roles and matched words for offered and chosen cutaways. These words may include personal terms. Keep the file private. It adjusts the ranking among relevant options and offers median duration by role. Applying a duration is optional. This file is separate from the command-line editor's `--preferences` profile.

To inspect retention, supply `--retention audience.csv` for the same sequence that generated the analytics. Convert times to elapsed seconds and values to percentage points. The following rows are illustrative.

```csv
seconds,retention_percent
0,100
1,99
2,85
3,92
```

Studio lists changes of at least five percentage points and the original shots spanning each interval. These annotations remain on the original timeline after a reorder. No edits are made from audience data alone.

## Blind comparison

```sh
python3 benchmarks/blind_review.py first.mp4 second.mp4 --out out/trial --embed
python3 benchmarks/tally.py review-viewer_07.csv
```

The first command shuffles the pair. Open `out/trial/review/index.html` to inspect it. Share only the review page for an embedded trial. Keep the answer key private. Without `--embed`, keep both MP4 files next to the page. Check the frames for visible identifiers. Each reviewer saves a separate CSV. Combine rows under a single header with distinct reviewer aliases before using the second command for a group. A generated pack contains no votes until reviewers supply them.
