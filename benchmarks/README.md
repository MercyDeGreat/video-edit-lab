# Editing benchmarks

## Does a comparison survive?

Run `python3 benchmarks/evaluate.py` from the repository root. You can test a different Video Edit Lab checkout with `--checkout path/to/checkout`. The evaluator runs that checkout's CLI, reads its actual V1 source times and checks the kept beat IDs in order. A mismatch returns exit code 1.

The [nine-line transcript](fixtures/mic-comparison.json) contains two prices, one deliberate retake, two speakers sharing a line and a reversal of opinion. Only beat 4 should go. This is a small regression test, not a general accuracy estimate.

| Version | Correct lines kept | False removals | True retakes removed |
|---|---:|---:|---:|
| v1.0.0 at `41d6938` | 5 of 8 | 3 | 1 of 1 |
| Revised safe mode | 8 of 8 | 0 | 1 of 1 |

The old cut lost the $50 price, the guest's reply and the affirmative statement before the reversal. The new report asks for review on all three pairs. Run the wider suite with `python3 -m unittest discover -s tests -v`.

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

Both local dialogue renders ran for 288 frames. The black-frame warning matched the source in both. Those measurements do not establish a viewer preference. No human ratings are included.
