#!/usr/bin/env python3
"""
Video Edit Lab: Final-Mix Speech Intelligibility & Broadcast Loudness QA (mix_listen_qa.py)

Audits a rendered video or audio mix before publishing:
  1. EBU R128 broadcast loudness (Integrated LUFS, True Peak dBTP, LRA LU)
  2. Speech-band (300 to 3400 Hz) vs rumble (<150 Hz) & harshness (>6000 Hz) balance,
     silence/dead-air gaps, and digital clipping sample count
  3. Final-mix Whisper listen-back check (local faster-whisper) to detect music/SFX
     masking speech, low-confidence words, and Word Error Rate against an optional script

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def measure_ebur128(media_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(media_path),
        "-vn", "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ]
    rc, _out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffmpeg ebur128 failed: {err[-400:]}")

    summary_idx = err.rfind("Summary:")
    block = err[summary_idx:] if summary_idx != -1 else err

    m_i = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", block)
    m_lra = re.search(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU", block)
    m_tp = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", block)
    if not m_tp:
        m_tp = re.search(r"True peak:\s*\n\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", block)

    return {
        "integrated_lufs": round(float(m_i.group(1)), 2) if m_i else None,
        "true_peak_dbtp": round(float(m_tp.group(1)), 2) if m_tp else None,
        "lra_lu": round(float(m_lra.group(1)), 2) if m_lra else None,
    }


def extract_mono_pcm(media_path: Path, sample_rate: int = 16000) -> np.ndarray:
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(media_path),
        "-map", "0:a:0", "-af", "aresample=rematrix_maxval=1",
        "-ac", "1",
        "-ar", str(sample_rate),
        "-f", "f32le",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise RuntimeError(f"PCM extraction failed: {proc.stderr.decode('utf-8', errors='ignore')[-300:]}")
    return np.frombuffer(proc.stdout, dtype=np.float32)


def native_levels(media_path: Path) -> Tuple[float, int]:
    """Measure clipping on the actual channels before resampling or mixing to mono."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(media_path),
           "-map", "0:a:0", "-f", "f32le", "pipe:1"]
    peak, clipped, count = 0.0, 0, 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        while chunk := proc.stdout.read(262144):
            levels = np.abs(np.frombuffer(chunk, dtype="<f4"))
            count += levels.size
            peak = max(peak, float(levels.max()))
            clipped += int(np.count_nonzero(levels >= 0.999))
    if proc.returncode or not count:
        raise RuntimeError("Could not decode the original audio channels for clipping checks.")
    return round(20 * math.log10(max(peak, 1e-9)), 2), clipped


def analyze_spectrum_and_dynamics(samples: np.ndarray, sr: int = 16000) -> Dict[str, Any]:
    if samples.size == 0:
        return {
            "duration_s": 0.0,
            "rms_dbfs": -120.0,
            "peak_dbfs": -120.0,
            "clipped_samples": 0,
            "speech_band_pct": 0.0,
            "rumble_band_pct": 0.0,
            "harsh_band_pct": 0.0,
            "speech_to_rumble_db": 0.0,
            "silence_gaps": [],
        }

    duration_s = float(samples.size) / float(sr)
    abs_samples = np.abs(samples)
    peak = float(np.max(abs_samples))
    rms = float(np.sqrt(np.mean(samples.astype(np.float64) ** 2)))
    peak_dbfs = round(20.0 * math.log10(max(peak, 1e-9)), 2)
    rms_dbfs = round(20.0 * math.log10(max(rms, 1e-9)), 2)
    clipped_samples = int(np.sum(abs_samples >= 0.999))

    try:
        from scipy.signal import welch
        freqs, psd = welch(samples, fs=sr, nperseg=min(4096, samples.size))
    except Exception:
        window = np.hanning(samples.size)
        spec = np.abs(np.fft.rfft(samples * window)) ** 2
        freqs = np.fft.rfftfreq(samples.size, d=1.0 / sr)
        psd = spec

    total_energy = float(np.sum(psd)) + 1e-18
    rumble_e = float(np.sum(psd[(freqs >= 20.0) & (freqs < 150.0)]))
    speech_e = float(np.sum(psd[(freqs >= 300.0) & (freqs <= 3400.0)]))
    harsh_e = float(np.sum(psd[freqs > 6000.0]))

    speech_to_rumble_db = round(10.0 * math.log10((speech_e + 1e-18) / (rumble_e + 1e-18)), 2)

    hop = int(sr * 0.05)
    n_frames = max(1, samples.size // hop)
    thresh_lin = 10.0 ** (-45.0 / 20.0)
    silent_flags = []
    for i in range(n_frames):
        seg = samples[i * hop : (i + 1) * hop]
        seg_rms = float(np.sqrt(np.mean(seg.astype(np.float64) ** 2))) if seg.size else 0.0
        silent_flags.append(seg_rms < thresh_lin)

    gaps: List[Dict[str, float]] = []
    in_gap = False
    gap_start = 0
    for i, is_sil in enumerate(silent_flags):
        if is_sil and not in_gap:
            in_gap = True
            gap_start = i
        elif not is_sil and in_gap:
            in_gap = False
            dur = (i - gap_start) * 0.05
            if dur >= 0.75:
                gaps.append({
                    "start_s": round(gap_start * 0.05, 2),
                    "end_s": round(i * 0.05, 2),
                    "duration_s": round(dur, 2),
                })
    if in_gap:
        dur = (n_frames - gap_start) * 0.05
        if dur >= 0.75:
            gaps.append({
                "start_s": round(gap_start * 0.05, 2),
                "end_s": round(n_frames * 0.05, 2),
                "duration_s": round(dur, 2),
            })

    return {
        "duration_s": round(duration_s, 2),
        "rms_dbfs": rms_dbfs,
        "crest_db": round(peak_dbfs-rms_dbfs, 2),
        "peak_dbfs": peak_dbfs,
        "clipped_samples": clipped_samples,
        "speech_band_pct": round(100.0 * speech_e / total_energy, 1),
        "rumble_band_pct": round(100.0 * rumble_e / total_energy, 1),
        "harsh_band_pct": round(100.0 * harsh_e / total_energy, 1),
        "speech_to_rumble_db": speech_to_rumble_db,
        "silence_gaps": gaps,
    }


def normalize_words(text: str) -> List[str]:
    text = unicodedata.normalize("NFC", text.casefold().replace("’", "'"))
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)


def compute_wer(ref_words: List[str], hyp_words: List[str]) -> Tuple[float, List[str]]:
    if not ref_words:
        return 0.0, []
    m, n = len(ref_words), len(hyp_words)
    # Only the previous row is required, even for a long interview.
    previous = list(range(n + 1))
    for i in range(1, m + 1):
        row = [i]
        for j in range(1, n + 1):
            cost = 0 if ref_words[i - 1] == hyp_words[j - 1] else 1
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + cost))
        previous = row
    missing = Counter(ref_words) - Counter(hyp_words)
    return round(previous[n] / m, 4), list(missing)[:30]


def pick_local_whisper_model(requested: str) -> Tuple[str, bool]:
    """Return (model_name, local_only_hint). Prefer cached models to avoid slow downloads."""
    hf_hub = Path.home() / ".cache" / "huggingface" / "hub"
    cached = set()
    if hf_hub.exists():
        for p in hf_hub.glob("models--Systran--faster-whisper-*"):
            cached.add(p.name.replace("models--Systran--faster-whisper-", ""))
    if requested in cached:
        return requested, True
    if requested == "base" and "small.en" in cached:
        return "small.en", True
    if requested == "base" and "tiny.en" in cached:
        return "tiny.en", True
    return requested, False


def run_whisper_listen_back(
    samples_16k: np.ndarray,
    model_name: str,
    expected_script: Optional[str],
) -> Dict[str, Any]:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return {"available": False, "reason": "faster-whisper not installed"}

    chosen_model, local_only = pick_local_whisper_model(model_name)
    try:
        model = WhisperModel(
            chosen_model,
            device="cpu",
            compute_type="int8",
            local_files_only=local_only,
        )
    except Exception as exc:
        return {"available": False, "reason": f"model load failed ({chosen_model}): {exc}"}

    try:
        segments_iter, info = model.transcribe(
            samples_16k.astype(np.float32),
            word_timestamps=True,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        words_all: List[Dict[str, Any]] = []
        masked_words: List[Dict[str, Any]] = []
        transcript_parts: List[str] = []

        for seg in segments_iter:
            if float(getattr(seg, "no_speech_prob", 0.0)) >= 0.45 or float(getattr(seg, "avg_logprob", 0.0)) < -1.0:
                continue
            txt = (seg.text or "").strip()
            if txt:
                transcript_parts.append(txt)
            if seg.words:
                for w in seg.words:
                    prob = float(getattr(w, "probability", 1.0))
                    entry = {
                        "word": w.word.strip(),
                        "start_s": round(float(w.start), 2),
                        "end_s": round(float(w.end), 2),
                        "prob": round(prob, 3),
                    }
                    words_all.append(entry)
                    if prob < 0.55:
                        masked_words.append(entry)

        transcript = " ".join(transcript_parts).strip()
        mean_conf = (
            round(sum(w["prob"] for w in words_all) / len(words_all), 3)
            if words_all else None
        )

        result: Dict[str, Any] = {
            "available": True,
            "model": chosen_model,
            "language": getattr(info, "language", None),
            "word_count": len(words_all),
            "mean_word_confidence": mean_conf,
            "low_confidence_words": masked_words[:25],
            "low_confidence_count": len(masked_words),
            "transcript": transcript,
        }

        if expected_script:
            ref_words = normalize_words(expected_script)
            hyp_words = normalize_words(transcript)
            wer, missed = compute_wer(ref_words, hyp_words)
            result["script_wer"] = wer
            result["missed_words"] = missed

        return result
    except Exception as exc:
        return {"available": False, "reason": f"whisper transcription failed: {exc}"}


def evaluate_checks(
    loudness: Dict[str, Any],
    spectrum: Dict[str, Any],
    whisper_res: Dict[str, Any],
    target_lufs: float,
    max_tp: float,
) -> Tuple[str, List[Dict[str, str]]]:
    checks: List[Dict[str, str]] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append({"check": name, "status": status, "detail": detail})

    lufs = loudness.get("integrated_lufs")
    tp = loudness.get("true_peak_dbtp")
    lra = loudness.get("lra_lu")

    if lufs is None:
        add("Integrated Loudness", "FAIL", "Could not measure LUFS")
    else:
        delta = abs(lufs - target_lufs)
        if delta <= 1.5:
            add("Integrated Loudness", "PASS", f"{lufs:.2f} LUFS (target {target_lufs:.1f} +/- 1.5 LU)")
        elif delta <= 2.5:
            add("Integrated Loudness", "WARN", f"{lufs:.2f} LUFS (drifted {delta:.2f} LU from {target_lufs:.1f})")
        else:
            add("Integrated Loudness", "FAIL", f"{lufs:.2f} LUFS (exceeds tolerance from {target_lufs:.1f} LUFS)")

    if tp is None:
        add("True Peak Ceiling", "FAIL", "Could not measure True Peak")
    elif tp <= max_tp:
        add("True Peak Ceiling", "PASS", f"{tp:.2f} dBTP (ceiling <= {max_tp:.1f} dBTP)")
    elif tp <= 0.0:
        add("True Peak Ceiling", "WARN", f"{tp:.2f} dBTP (above {max_tp:.1f} dBTP ceiling, near 0 dBFS)")
    else:
        add("True Peak Ceiling", "FAIL", f"{tp:+.2f} dBTP (digital clipping above 0 dBFS)")

    if lra is None:
        add("Dynamic Range (LRA)", "WARN", "Could not measure LRA")
    elif 0 < spectrum.get("duration_s", 0) < 6:
        # LRA uses three-second short-term loudness windows (EBU R 128 S1).
        # With fewer than two independent windows, keep the reading advisory.
        add("Dynamic Range (LRA)", "WARN",
            f"{lra:.2f} LU. Clip too short for two independent 3 s windows. Check the mix by ear.")
    elif 4.0 <= lra <= 12.0:
        add("Dynamic Range (LRA)", "PASS", f"{lra:.2f} LU (healthy 4.0 to 12.0 LU cinema/social window)")
    elif lra < 3.0:
        # A steady programme can have intact transients. Compare like-for-like
        # mono measurements before replacing the peak with the native channel peak.
        crest = spectrum.get("crest_db")
        if crest is not None and crest < 4:
            add("Dynamic Range (LRA)", "FAIL", f"{lra:.2f} LU and low crest factor {crest:.1f} dB. Inspect limiting.")
        else:
            add("Dynamic Range (LRA)", "WARN", f"{lra:.2f} LU. Steady level. Listen for flattened transients.")
    elif 3.0 <= lra < 4.0 or 12.0 < lra <= 15.0:
        add("Dynamic Range (LRA)", "WARN", f"{lra:.2f} LU (tight or wide dynamic range)")
    else:
        add("Dynamic Range (LRA)", "FAIL", f"{lra:.2f} LU (wide level swings)")

    clipped = spectrum.get("clipped_samples", 0)
    if clipped == 0:
        add("Digital Sample Clipping", "PASS", "0 full-scale clipped samples")
    elif clipped <= 25:
        add("Digital Sample Clipping", "WARN", f"{clipped} clipped samples detected")
    else:
        add("Digital Sample Clipping", "FAIL", f"{clipped} clipped samples detected")

    sp_pct = spectrum.get("speech_band_pct", 0.0)
    rm_pct = spectrum.get("rumble_band_pct", 0.0)
    if rm_pct > 55.0 and sp_pct < 20.0:
        add("Spectral Balance", "WARN", f"Heavy low-end energy ({rm_pct:.1f}% <150 Hz vs {sp_pct:.1f}% speech band)")
    else:
        add("Spectral Balance", "PASS", f"Speech 300-3400 Hz: {sp_pct:.1f}% | Sub <150 Hz: {rm_pct:.1f}% | High >6 kHz: {spectrum.get('harsh_band_pct', 0.0):.1f}%")

    if whisper_res.get("available"):
        wc = whisper_res.get("word_count", 0)
        mean_c = whisper_res.get("mean_word_confidence")
        low_c = whisper_res.get("low_confidence_count", 0)
        if wc == 0 and whisper_res.get("script_wer", 0) > 0:
            add("Whisper Listen-Back", "FAIL", "Expected speech but the recognizer returned no words.")
        elif wc == 0:
            add("Whisper Listen-Back", "PASS", "No spoken dialogue detected (music/SFX bed)")
        else:
            low_ratio = low_c / float(max(1, wc))
            if mean_c is not None and mean_c >= 0.75 and low_ratio <= 0.15:
                add("Whisper Listen-Back", "PASS", f"{wc} words heard | mean confidence {mean_c:.2f} | {low_c} masked")
            elif mean_c is not None and mean_c >= 0.60:
                add("Whisper Listen-Back", "WARN", f"{wc} words heard | mean confidence {mean_c:.2f} | {low_c} low-confidence words")
            else:
                add("Whisper Listen-Back", "FAIL", f"Speech heavily masked: mean confidence {mean_c} ({low_c}/{wc} low-confidence)")

        if "script_wer" in whisper_res:
            wer = whisper_res["script_wer"]
            if wer <= 0.12:
                add("Script Match (WER)", "PASS", f"WER {wer * 100:.1f}% (<= 12%)")
            elif wer <= 0.25:
                add("Script Match (WER)", "WARN", f"WER {wer * 100:.1f}% (some words masked or altered)")
            else:
                add("Script Match (WER)", "FAIL", f"WER {wer * 100:.1f}% (> 25% speech intelligibility loss)")

    else:
        add("Whisper Listen-Back", "SKIP", whisper_res.get("reason", "unavailable"))

    statuses = [c["status"] for c in checks]
    overall = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")
    return overall, checks


def render_markdown(report: Dict[str, Any]) -> str:
    l = report["loudness"]
    s = report["spectrum"]
    w = report["whisper"]
    bt = chr(96)
    lines = [
        f"# Final-Mix Listen & Loudness QA: {report['file']}",
        "",
        f"**Overall Verdict:** **{report['verdict']}**",
        "",
        "## 1. Scorecard",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for c in report["checks"]:
        lines.append(f"| {c['check']} | **{c['status']}** | {c['detail']} |")

    lines.extend([
        "",
        "## 2. EBU R128 Broadcast Loudness",
        f"- **Integrated Loudness:** {bt}{l['integrated_lufs']} LUFS{bt} (target {bt}{report['target_lufs']} LUFS{bt})",
        f"- **True Peak:** {bt}{l['true_peak_dbtp']} dBTP{bt} (ceiling {bt}<= {report['max_tp']} dBTP{bt})",
        f"- **Loudness Range (LRA):** {bt}{l['lra_lu']} LU{bt}",
        "",
        "## 3. Speech Band & Dynamics",
        f"- **Duration:** {bt}{s['duration_s']} s{bt}",
        f"- **RMS / Peak:** {bt}{s['rms_dbfs']} dBFS{bt} / {bt}{s['peak_dbfs']} dBFS{bt}",
        f"- **Clipped Samples:** {bt}{s['clipped_samples']}{bt}",
        f"- **Band Energy:** Speech (300-3400 Hz) {bt}{s['speech_band_pct']}%{bt} | Sub/Rumble (<150 Hz) {bt}{s['rumble_band_pct']}%{bt} | Highs (>6 kHz) {bt}{s['harsh_band_pct']}%{bt}",
        f"- **Speech-to-Rumble Ratio:** {bt}{s['speech_to_rumble_db']} dB{bt}",
        f"- **Dead-Air Gaps (>= 0.75 s):** {bt}{len(s['silence_gaps'])}{bt}",
    ])

    lines.extend(["", "## 4. Whisper Listen-Back"])
    if w.get("available"):
        lines.append(f"- **Model:** {bt}{w['model']}{bt} | **Words Detected:** {bt}{w['word_count']}{bt} | **Mean Confidence:** {bt}{w['mean_word_confidence']}{bt}")
        if "script_wer" in w:
            lines.append(f"- **Script WER:** {bt}{w['script_wer'] * 100:.1f}%{bt}")
            if w.get("missed_words"):
                lines.append(f"- **Missed Words:** {', '.join(w['missed_words'])}")
        if w.get("transcript"):
            lines.append(f"- **Heard Transcript:** \"{w['transcript']}\"")
        if w.get("low_confidence_words"):
            flagged = ", ".join(f"{x['word']}@{x['start_s']}s({x['prob']})" for x in w["low_confidence_words"][:10])
            lines.append(f"- **Low-Confidence / Masked Words:** {flagged}")
    else:
        lines.append(f"- Skipped or unavailable: {w.get('reason', 'disabled')}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Final-mix speech intelligibility, spectral balance, and EBU R128 loudness QA."
    )
    parser.add_argument("input", help="Path to video or audio file to audit")
    parser.add_argument("--script", help="Expected dialogue text or path to a .txt script file")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated loudness in LUFS (default: -14.0)")
    parser.add_argument("--max-tp", type=float, default=-1.0, help="Max true peak ceiling in dBTP (default: -1.0)")
    parser.add_argument("--whisper-model", default="base", help="Whisper model name (default: base; uses local cache when available)")
    parser.add_argument("--no-whisper", action="store_true", help="Skip Whisper listen-back check")
    parser.add_argument("--expect-silence", action="store_true", help="Verify an intentionally silent track")
    parser.add_argument("--json", dest="json_out", help="Optional path to save JSON report")
    parser.add_argument("--md", dest="md_out", help="Optional path to save Markdown report")
    args = parser.parse_args()

    media_path = Path(args.input).resolve()
    if not media_path.exists():
        print(f"ERROR: Input file not found: {media_path}", file=sys.stderr)
        return 1

    if shutil.which("ffmpeg") is None:
        print("ERROR: ffmpeg must be installed on PATH.", file=sys.stderr)
        return 1

    expected_script: Optional[str] = None
    if args.script and (args.no_whisper or args.expect_silence):
        parser.error("Script verification needs a spoken track and Whisper enabled.")
    if args.script:
        sp = Path(args.script)
        try:
            is_file = sp.is_file()
        except OSError:
            is_file = False  # Long pasted scripts can exceed the filesystem's path limit.
        expected_script = sp.read_text(encoding="utf-8") if is_file else args.script
        if not normalize_words(expected_script):
            parser.error("Expected at least one word in the script.")

    loudness = measure_ebur128(media_path)
    samples = extract_mono_pcm(media_path, sample_rate=16000)
    spectrum = analyze_spectrum_and_dynamics(samples, sr=16000)
    spectrum["peak_dbfs"], spectrum["clipped_samples"] = native_levels(media_path)

    if args.no_whisper or args.expect_silence:
        whisper_res: Dict[str, Any] = {"available": False, "reason": "silent export" if args.expect_silence else "disabled by --no-whisper"}
    else:
        whisper_res = run_whisper_listen_back(samples, args.whisper_model, expected_script)

    verdict, checks = evaluate_checks(
        loudness, spectrum, whisper_res, args.target_lufs, args.max_tp
    )
    if args.expect_silence:
        silent = spectrum["peak_dbfs"] <= -170 and loudness["true_peak_dbtp"] is None
        verdict = "WARN" if silent else "FAIL"
        checks = [{"check": "Silent mix", "status": verdict,
                   "detail": "No audio sources supplied. Verify intent." if silent else "Expected a silent track."}]
    elif expected_script and not whisper_res.get("available"):
        verdict = "FAIL"
        checks.append({"check": "Script verification", "status": verdict, "detail": "Requested transcript check unavailable."})

    report = {
        "tool": "video-edit-lab/mix_listen_qa.py",
        "file": media_path.name,
        "path": str(media_path),
        "target_lufs": args.target_lufs,
        "max_tp": args.max_tp,
        "verdict": verdict,
        "checks": checks,
        "loudness": loudness,
        "spectrum": spectrum,
        "whisper": whisper_res,
    }

    if args.json_out:
        jp = Path(args.json_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.md_out:
        mp = Path(args.md_out)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(render_markdown(report), encoding="utf-8")

    print(
        f"[{verdict}] {media_path.name} | "
        f"{loudness['integrated_lufs']} LUFS | {loudness['true_peak_dbtp']} dBTP | "
        f"LRA {loudness['lra_lu']} LU | Clipped={spectrum['clipped_samples']}"
    )
    for c in checks:
        print(f"  - [{c['status']:4s}] {c['check']}: {c['detail']}")
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
