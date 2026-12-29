"""Optional, local picture evidence and editable alternatives. No model downloads."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def unit(vector):
    return vector / max(float(np.linalg.norm(vector)), 1e-10)


class Vision:
    """Score supplied scene descriptions against frames with CLIP ViT-B/32."""

    def __init__(self, folder, concepts):
        import onnxruntime as ort

        ort.disable_telemetry_events()
        from tokenizers import Tokenizer

        self.labels = list(dict.fromkeys(x.strip() for x in concepts if x.strip()))
        if not 1 <= len(self.labels) <= 100:
            raise ValueError("Provide 1 to 100 short scene descriptions.")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2

        def load(name):
            file = Path(folder) / (name + "_model_quantized.onnx")
            if not file.is_file():
                raise ValueError(f"Missing local model {file}")
            return ort.InferenceSession(str(file), opts, providers=["CPUExecutionProvider"])

        tokenizer = Tokenizer.from_file(str(Path(folder) / "tokenizer.json"))
        text = load("text")
        vectors = []
        for label in self.labels:
            ids = tokenizer.encode("a video of " + label).ids
            if len(ids) > 77:
                raise ValueError("Shorten the scene description: " + label)
            vectors.append(unit(text.run(["text_embeds"], {"input_ids": np.array([ids], np.int64)})[0][0]))
        self.vectors = np.stack(vectors)
        self.encoder = load("vision")

    def scores(self, frame):
        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        w, h = image.size
        scale = 224 / min(w, h)
        image = image.resize((round(w * scale), round(h * scale)), Image.Resampling.BICUBIC)
        x, y = (image.width - 224) // 2, (image.height - 224) // 2
        rgb = np.asarray(image.crop((x, y, x + 224, y + 224)), np.float32) / 255
        rgb = (rgb - [0.48145466, 0.4578275, 0.40821073]) / [0.26862954, 0.26130258, 0.27577711]
        feed = rgb.transpose(2, 0, 1)[None].astype(np.float32)
        vec = self.encoder.run(["image_embeds"], {"pixel_values": feed})[0][0]
        return self.vectors @ unit(vec)


def pictures(path, start, duration, vision=None):
    """Keep time, motion and a compact signature. Limit expensive model calls."""
    cap = cv2.VideoCapture(str(path))
    rows = []
    last = None
    try:
        count = min(12, max(3, int(duration * 2)))
        for t in start + duration * ((np.arange(count) + 0.5) / count):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                continue
            small = cv2.resize(
                cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA
            )
            motion = 0 if last is None else cv2.absdiff(small, last).mean()
            last = small
            tile = cv2.resize(small, (9, 8), interpolation=cv2.INTER_AREA)
            bits = np.packbits(tile[:, 1:] > tile[:, :-1]).tobytes().hex()
            row = dict(
                at=round(float(t), 5),
                motion=round(float(motion), 2),
                fingerprint=bits if small.std() > 8 else "",
                light=round(float(small.mean())),
            )
            if vision:
                scores = vision.scores(frame)
                i = int(scores.argmax())
                if scores[i] >= 0.22:
                    row.update(label=vision.labels[i], score=round(float(scores[i]), 4))
            rows.append(row)
    finally:
        cap.release()
    if not rows:
        raise ValueError(f"No picture evidence from {path}")
    return rows


def drafts(shots, media, fps, pacing):
    """Propose different coverage without rewriting dialogue or reviewed effects."""

    def build(mode):
        out = []
        for s in shots:
            m = media[s["source"]]
            row = dict(
                clip=m["clip"],
                role=s["role"],
                why=s["why"],
                seconds=s["seconds"],
                **{"in": s["start"]},
                **{k: s[k] for k in ("insert", "callout", "focus", "transition") if k in s},
            )
            samples = s["pictures"]
            if (
                mode == "full"
                or s["role"] in {"dialogue", "proof", "reaction", "payoff", "tension", "setup"}
                or m["speech"]
                or "insert" in s
                or "callout" in s
                or s["seconds"] < 1
            ):
                out.append(row)
                continue
            peak = max(samples, key=lambda p: p["motion"])
            if mode == "action":
                chosen = peak
                role = "action"
                reason = f"Largest sampled change near {peak['at']:.2f}s"
                lead = 0.38
                length = 1.65
            else:
                chosen = max(samples, key=lambda p: p.get("score", 0) - min(0.18, p["motion"] / 500))
                role = "detail"
                reason = f"Hold a clear view near {chosen['at']:.2f}s"
                lead = 0.55
                length = 2.8
            if chosen.get("label"):
                reason += f" · possible {chosen['label']}"
            # Preserve the supplied sequence. Differ by which moment and how long it holds.
            target = min(length * 1.4, max(length * 0.6, pacing.get(role, length)))
            frames = round(s["seconds"] * fps)
            n = max(1, min(round(target * fps), round(frames * (0.50 if mode == "action" else 0.85))))
            offset = max(0, min(frames - n, round((chosen["at"] - s["start"]) * fps - lead * n)))
            row.update(role=role, why=reason, seconds=round(n / fps, 6))
            row["in"] = round(s["start"] + offset / fps, 6)
            out.append(row)
        return out

    result = {}
    seen = set()
    for name in ("full", "action", "detail"):
        rows = build(name)
        key = tuple((x["clip"], x["in"], x["seconds"]) for x in rows)
        if key not in seen:
            result[name] = rows
            seen.add(key)
    return result


def speech_data(spec):
    """Source-relative corrections survive reordering and repeated shots."""
    data = spec.get("speech", {})
    if not isinstance(data, dict):
        raise ValueError("Invalid saved transcript")
    for name, rows in data.items():
        if not isinstance(rows, list):
            raise ValueError("Invalid saved transcript for " + name)
        end = 0
        for r in rows:
            if (
                not isinstance(r, dict)
                or not isinstance(r.get("text"), str)
                or not all(type(r.get(k)) in (int, float) and np.isfinite(r[k]) for k in ("start", "end"))
                or not end <= r["start"] < r["end"]
            ):
                raise ValueError("Invalid transcript cue in " + name)
            end = r["end"]
    return data


def timeline_cues(spec, segments):
    speech = speech_data(spec)
    rows = []
    for seg in segments:
        start = seg["source_in_s"]
        end = start + seg["duration_s"]
        for r in speech.get(Path(seg["media_path"]).name, []):
            if r["start"] >= end or r["end"] <= start:
                continue
            if r["start"] < start - 0.02 or r["end"] > end + 0.02:
                raise ValueError("A cut crosses a phrase. Move the cut to a phrase boundary.")
            rows.append(
                dict(
                    start=seg["timeline_in_s"] + max(0, r["start"] - start),
                    end=seg["timeline_in_s"] + min(end, r["end"]) - start,
                    text=r["text"],
                )
            )
    if not rows:
        raise ValueError("No saved speech overlaps the edit.")
    return rows


def sound_plan(segments, catalog, vision):
    """Use only named assets from the supplied folder, never paths in the story."""
    import json
    from collections import Counter

    rules = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(rules, list) or not rules:
        raise ValueError("Use a list of sound rules.")
    base = catalog.resolve().parent
    assets = []
    for rule in rules:
        if (
            not isinstance(rule, dict)
            or rule.get("kind") not in ("room", "action")
            or not isinstance(rule.get("scene"), str)
        ):
            raise ValueError("Sound rules need scene, kind and file.")
        file = (base / rule["file"]).resolve()
        if (
            file.parent != base
            or not file.is_file()
            or file.suffix.lower() not in (".wav", ".flac", ".mp3", ".m4a")
        ):
            raise ValueError("Keep approved sound files next to the sound map.")
        assets.append((file, rule["kind"], rule["scene"]))
    cues = []
    last = -100
    for s in segments:
        if "insert" in s:
            continue
        rows = pictures(s["media_path"], s["source_in_s"], s["duration_s"], vision)
        counts = Counter(r["label"] for r in rows if "label" in r)
        if not counts:
            continue
        label, count = counts.most_common(1)[0]
        if count < 2 or count <= len(rows) / 2:
            continue
        peak = max((r for r in rows if r.get("label") == label), key=lambda p: p["motion"])
        for kind in ("room", "action"):
            file = next((f for f, k, l in assets if k == kind and l == label), None)
            if not file:
                continue
            start = s["timeline_in_s"]
            duration = s["duration_s"]
            if kind == "action":
                offset = max(0, peak["at"] - s["source_in_s"])
                if peak["motion"] < 6 or start + offset - last < 2 or s["role"] == "dialogue":
                    continue
                start += offset
                duration = min(1.5, duration - offset)
                if duration < 0.08:
                    continue
                last = start
            if duration >= 0.08:
                cues.append(
                    dict(
                        path=str(file),
                        kind=kind,
                        at=round(start, 6),
                        seconds=round(duration, 6),
                        scene=label,
                        db=(-26 if kind == "room" else -16) - (5 if s["has_audio"] else 0),
                    )
                )
    return cues


def mix_cues(source, dest, cues):
    import subprocess

    args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source)]
    filters = []
    labels = ["[0:a]"]
    for i, cue in enumerate(cues, 1):
        if cue["kind"] == "room":
            args += ["-stream_loop", "-1"]
        args += ["-i", cue["path"]]
        length = cue["seconds"]
        fade = min(0.08, length / 3)
        delay = round(cue["at"] * 48000)
        filters.append(
            f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={length},"
            f"asetpts=PTS-STARTPTS,volume={cue['db']}dB,afade=t=in:d={min(0.008, fade)},"
            f"afade=t=out:st={length - fade}:d={fade},adelay={delay}S:all=1[cue{i}]"
        )
        labels.append(f"[cue{i}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[out]")
    subprocess.run(
        args + ["-filter_complex", ";".join(filters), "-map", "[out]", "-c:a", "pcm_f32le", str(dest)],
        check=True,
    )


def beat_sheet(beats, shots, media, labels):
    """Follow the editor's order. Never fabricate a missing beat or remove dialogue."""
    if not isinstance(beats, list) or not beats:
        raise ValueError("Supply an ordered list of visual beats.")
    used = set()
    selection = []
    missing = []
    for i, beat in enumerate(beats, 1):
        if (
            not isinstance(beat, dict)
            or beat.get("scene") not in labels
            or beat.get("role") not in ("setup", "action", "detail", "proof", "payoff", "reaction", "tension")
            or not isinstance(beat.get("why"), str)
            or not beat["why"].strip()
        ):
            raise ValueError(f"Beat {i} needs a known scene, role and reason.")
        label = beat["scene"]
        candidates = []
        for s in shots:
            src = s["source"]
            if (
                src in used
                or media[src]["speech"]
                or s["role"] == "dialogue"
                or "insert" in s
                or "callout" in s
            ):
                continue
            hits = [p for p in s["pictures"] if p.get("label") == label]
            if len(hits) < 2 or len(hits) <= len(s["pictures"]) / 2:
                continue
            best = max(hits, key=lambda x: x["motion"] if beat["role"] == "action" else x["score"])
            candidates.append((sum(x["score"] for x in hits) / len(s["pictures"]), s, best))
        if not candidates:
            missing.append(dict(beat=i, scene=label, why=beat["why"]))
            continue
        _, s, best = max(candidates, key=lambda x: x[0])
        used.add(s["source"])
        selection.append(
            dict(
                clip=media[s["source"]]["clip"],
                role=beat["role"],
                why=f"{beat['why']} Check the match for “{label}” near {best['at']:.2f}s.",
                seconds=s["seconds"],
                **{"in": s["start"]},
                **{k: s[k] for k in ("focus", "transition") if k in s},
            )
        )
    return selection, missing
