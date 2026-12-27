---
name: transcript-rough-cut-semantic-b-roll-assembly
description: Build a paper edit from a transcript, check retakes and pauses, and choose supporting footage for interviews, tutorials and reviews.
---

# Cutting an interview or review

## Establish the story

Read the source in order. Write the question, evidence and answer in the speaker's own terms. Mark changes of mind, qualifications and disagreements. A useful shorter cut still lets the viewer tell who said what and why.

## Build the first pass

With the full checkout, use matching media and a timestamped transcript. A transcript can be a JSON object with a `segments` array or a list of timestamped words. Check speaker identities against the recording.

```sh
python3 scripts/rough_cut_paper_edit.py --input review.mp4 --transcript words.json --retakes review --out-dir out/paper
```

Open `out/paper/review_paper_edit.md` and compare flagged pairs in context. The JSON carries source IDs, timing, reasons and review markers. Without a transcript, the tool can propose speech ranges from sound levels only. Without media, the paper edit is for reading only.

- Choose `review` for interviews, performances, overlapping voices or uncertain labels. It keeps repeated lines. Overlapping lines in one recording share a single media range. Listen at each overlap marker. To remove one voice during a shared moment, work from isolated tracks.
- Default `safe` mode can remove the earlier of two adjacent, identical deliveries of at least five words by the same identified speaker with a gap of zero to two seconds. A performer may repeat a line for emphasis. Restore it with `--keep-beat ID`.
- Preserve “$50” and “$500”, “I would” and “I would not”, and two people giving the same reply. Confirm any intended deletion against the source, then use `--cut-beat ID`.
- Use `--hold-after 3=0.8` to preserve up to 0.8 seconds of source sound after beat 3. The hold ends before the next source line, including an omitted line. Check the actual hold in the report.

## Check the sequence

```sh
python3 scripts/run_pipeline.py --clips review.mp4 --cutlist out/paper/review_cutlist.json --fx auto --out-dir out/review --plan-only
```

Inspect the ordered ranges and reasons in `out/review/edit_decisions.md`. Listen across every join that changes a claim. Keep the question attached to the right answer. Use a cutaway where it shows the action or evidence the speaker refers to. For a software demo, the strongest insert may be the exact error message and the click that clears it. Keep a face visible when the response is the evidence.

The pipeline renders V1 with linked sound. Assemble any separate B-roll, multicamera switches or split audio edits in the editing application. External transcription, speaker identification and visual search tools are optional. Describe only work actually completed.

Rerun without `--plan-only` for a render. Deliver the paper edit, the selected timeline and the requested review video. Call out uncertain interpretations, missing coverage and any skipped checks.
