# Editing benchmarks

## Does a comparison survive?

Run `python3 benchmarks/evaluate.py` from the repository root. The evaluator calls the CLI, checks the V1 source ranges and verifies the review queue. A failed expectation returns exit code 1.

The [two microphone samples](fixtures/mic-ab.json) have the same speaker, timing pattern and words. Their different recordings are the comparison. The previous default kept 2.2 seconds of speech. Both the new default and the optional cleanup keep the two samples, 4.4 seconds before frame rounding. These fixtures supply synthetic timestamps. They do not test speech recognition or sound quality.

The [nine-line example](fixtures/mic-comparison.json) has different prices, two people agreeing, a reversal of opinion and one real retake. Beat 4 is the unwanted take. The default keeps it for confirmation along with the eight wanted lines.

| Run | Intended lines kept | Unwanted deletions | Retakes removed |
|---|---:|---:|---:|
| v1.0.0 at `41d6938` | 5 of 8 | 3 | 1 of 1 |
| Current default | 8 of 8 | 0 | 0 of 1 |
| Optional `--retakes safe` | 8 of 8 | 0 | 0 of 1 (flagged)
| With `"retake_of": 4` on beat 5 in safe mode | 8 of 8 | 0 | 1 of 1 |
| After confirming `--cut-beat 4` | 8 of 8 | 0 | 1 of 1 |

Use `--checkout path/to/older/checkout` to score an older default against the original nine-line target, which expects removal of beat 4. Run `python3 -m unittest discover -s tests -v` for the wider suite.

## What does each detector flag?

Run `python3 benchmarks/compare_retakes.py`. The [12 pairs](fixtures/retake-pairs.json) include four intended removals and eight intentional or distinct deliveries. The emphasis and clean-retake examples deliberately have identical words, speaker and times. Only their intended meaning differs. No text-only detector can distinguish those two examples. This is a small diagnostic set used during development.

| Behavior | Intended removals selected out of 4 | Other pairs selected out of 8 |
|---|---:|---:|
| Video Edit Lab default deletions | 0 | 0 |
| Video Edit Lab review prompts | 4 | 7 |
| Video Edit Lab optional cleanup | 2 | 0 |
| MakeMyClip repeated-phrase proposals | 4 | 6 |

A review prompt asks for a decision. An automatic cut changes the result. In this set optional cleanup trims both incomplete starts and leaves two complete retakes for confirmation. Keep review mode on for performances. No row measures the quality of a finished video.

The external check ran only the [MakeMyClip findRetakes function and its normalization helper](https://github.com/MakeMyClip/editor/blob/24392f8c73b486853c0481833d64b6d2160258fb/src/timeline/transcript.ts) at commit `24392f8` in isolation on Node 24. It receives words without speaker labels. The adapter splits each line at spaces and spreads its words evenly over 2.2 seconds. A match counts only when the proposed range covers exactly the first line. The check leaves out transcription, any agent review and rendering.

To repeat it with a trusted local build of that revision, supply the compiled module exporting `findRetakes`. Use a JSON object mapping each case name to a boolean for other tools.

```sh
node benchmarks/retake_adapter.mjs /path/to/dist/timeline/transcript.js > proposals.json
python3 benchmarks/compare_retakes.py --proposals proposals.json
```

## Does the edit feel natural?

Give every editor the same four input files, the same 12-second limit, and the brief below. These clips come from the existing talking-head showcase. They already contain captions and a four-frame transition to black at 4 seconds. They test what an additional edit does to that material.

> Keep the speaker's original words in order. Use the first three seconds of each take. Preserve the existing captions, pauses and aspect ratio. Add movement only when it makes something easier to follow. Export 1080p at 24 fps.

```sh
python3 benchmarks/make_clips.py --out out/takes
python3 scripts/run_pipeline.py --clips out/takes --fx auto --out-dir out/current --library-db out/current-library.json --no-whisper
```

Use the same `out/takes` directory as input to the other editor. For the original version, run the command above from this checkout with the script path changed to the v1.0.0 checkout and a fresh output folder and library. Then supply the two outputs to the review tool.

```sh
python3 benchmarks/blind_review.py out/current/05_master.mp4 out/other/05_master.mp4 --out out/pair-01
```

- The tool shuffles labels, strips file metadata and puts the answer key outside the reviewer directory. Check for identifying graphics or spoken credits before sharing. Use a new directory for each pair.
- Give reviewers only `review/`. Use both viewing orders across reviewers and ask them to record a timestamp and reason before revealing the key. Rate meaning, pacing, clarity, sound and restraint separately. Report ties, sample size and any missing ratings.
- This test is deliberately narrow. Also try a screen tutorial, an action sequence and a quiet reaction. For a fair comparison, disclose model, editor version, brief, manual changes, output settings and render time.

Before revealing the key, run `python3 benchmarks/tally.py out/pair-01/review/scores.csv`. Use one combined sheet per pair, with a unique ID for each reviewer and one row per cut. The tally compares ratings within each reviewer and reports wins, ties and missing pairs separately for each criterion. Leave missing scores blank.

Both local dialogue renders ran for 288 frames. The black-frame warning matched the source in both. Those measurements do not establish a viewer preference. No human ratings are included.

Use [the browser scorecard](../scripts/STUDIO.md#blind-comparison) to collect CSV ratings. Add `--embed` to blind_review.py to package both short clips in one local page.

## Real footage

The [UCF101 subset](https://huggingface.co/datasets/sayakpaul/ucf101-subset) provides a small repeatable action test. Download the subset archive separately and follow the [local model setup](../scripts/STUDIO.md#match-the-picture). The test reads the archive directly and keeps footage, weights and outputs outside the repository.

```sh
python3 benchmarks/real_footage.py --archive UCF101_subset.tar.gz --vision clip --out out/action-test
```

The test takes the first clip in each of the first two distinct test groups per class, sorted by filename. It replaces filenames with numbers, supplies ten possible scene descriptions, and scores the majority label. It checks coverage, order and frame counts and decodes the three MP4s with FFmpeg. Open `results.json` for the original clip IDs, predictions and durations.

| Local check | Observed |
|---|---|
| Majority label | 19 of 20 matched. Basketball clip g02 c02 was called a dunk. |
| Full sequence | 2,264 frames |
| Movement-focused cut | 733 frames |
| Detail cut | 1,234 frames |

All three test renders used 384 × 216 at 24 fps. This is a technical smoke test on a small, known set of actions. It cannot measure story quality or viewer preference. For independent review, use the blind comparison procedure above and collect actual votes. Keep test footage private.
