#!/usr/bin/env bash
# Run from the repository root after installing the pipeline and Chromium.
set -eu
dest=$(mktemp -d "${TMPDIR:-/tmp}/vel-check.XXXXXXXX")
echo "Rendered files and QA reports will be under $dest"
render() {
    name=$1
    shift
    python3 scripts/run_pipeline.py --no-whisper --library-db "$dest/$name-db.json" \
        --clips "$dest/$name.mov" --out-dir "$dest/$name" --max-duration 10 "$@"
}
# Remove the baked-in comparison labels and preserve the bottom of the dance frame.
prepare() {
    ffmpeg -v error -ss 0 -i showcase/"$1"_*.mp4 -vf crop=1792:1008:64:72 \
        -t "$2" -c:v libx264 -crf 15 -preset fast -c:a pcm_s16le "$dest/$3.mov"
}
prepare 05 3.916667 dance
prepare 07 4 water
# Hold the first clear interview frame over the earlier transition, without shifting speech.
ffmpeg -v error -ss 3.958333 -i showcase/08*mp4 -vf 'crop=1472:828:448:0,trim=start_frame=5,setpts=PTS-STARTPTS,tpad=start=5:start_mode=clone,setpts=N/(24*TB)' -r 24 -fps_mode cfr -t 8.541667 -c:v libx264 -crf 15 -preset fast -c:a pcm_s16le "$dest/voice.mov"
status=0
render dance --title "Floorwork" --subtitle "Watch the left hand" || status=1
render water --title "From falls to foam" --style room-tone || status=1
render voice --captions examples/interview.srt --style editorial-talking-head || status=1
exit "$status"
