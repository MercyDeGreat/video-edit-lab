---
name: Dialogue Post-Audio & Stem Restoration
description: Named "Dialogue Post-Audio & Stem Restoration". Use when salvaging noisy location dialogue, removing room echo and background music via DeepFilterNet/RNNoise/Demucs, leveling multi-speaker recordings, fixing sibilance and plosives, and preparing broadcast-clean voice stems before foley and music mixing.
---

## When to use
Use this skill BEFORE sound design or music mixing whenever raw voice audio has room reverb, street/AC hum, mic handling rumble, overlapping background music, harsh sibilance, or uneven volume across multiple speakers. Great foley and music cannot rescue muddy, fatiguing dialogue.

## Stage 1: Diagnostic Audio Audit
Before touching a single filter, inspect the raw dialogue track:
1. Measure integrated loudness (`LUFS`), true peak (`dBTP`), loudness range (`LRA`), and noise floor (`dBFS`) via FFmpeg `ebur128` / `astats`.
2. Listen on both studio headphones and phone speakers for 5 specific defects: low-end rumble (<80 Hz), constant broadband hiss/fan noise, room echo/reverb, harsh `S`/`T` sibilance (5 to 8 kHz), and clipping/distortion.

## Stage 2: Neural Isolation & Spectral Cleanup (Zero Robotic Artifacts)
Apply cleanup in **light, surgical passes** rather than one heavy destructive pass that makes the voice sound underwater:
1. **Background Music / Overlap Separation (Demucs):** When rescuing a clip that already has baked-in music or street bleed, run **Demucs (`htdemucs` / `htdemucs_ft`)** to extract the clean `vocals` stem. Always verify high-frequency consonant preservation (`t`, `k`, `s`) and blend 5% to 10% of the clean room tone back underneath so cuts never sound sterile.
2. **Broadband Noise & Hum Removal (DeepFilterNet / RNNoise):** Run **DeepFilterNet3** (preferred for studio speech preservation) or **RNNoise** with wet/dry attenuation capped at **12 to 18 dB max**. Over-denoising creates metallic phase artifacts; leaving a faint, steady -58 dBFS room floor sounds far more natural than pumping silence.
3. **De-Reverb & Room Control:** Apply light spectral de-reverb only to trailing room tails (reduction 4 to 8 dB) so the voice steps forward cleanly without losing chest warmth.
4. **High-Pass Filter (Rumble & Plosives):** Apply a clean 18 to 24 dB/oct high-pass filter at **75 to 90 Hz** for deep male voices or **95 to 115 Hz** for higher voices to strip AC rumble, desk bumps, and mic plosives.

## Stage 3: Surgical Voice EQ, De-Essing & Dynamics Chain
Process dialogue in this exact signal order:
1. **Subtractive EQ (Fix Problems First):**
   - Gentle cut (-2 to -3.5 dB, Q 2.5 to 4.0) around **220 to 380 Hz** to clear boxy room mud.
   - Narrow notch only if a resonant nasal frequency rings around 800 to 1,200 Hz.
2. **De-Esser (Control Harshness):** Target **5.5 to 8.5 kHz** (split-band compression, 3 to 5 dB max reduction on sharp `S`/`Sh` spikes) so phone speakers never pierce the listener's ears.
3. **Additive Presence EQ (Subtle Clarity):**
   - Broad shelf or bell (+1.5 to +2.5 dB) around **2.5 to 4.5 kHz** for speech intelligibility over music beds.
   - Optional gentle air shelf (+1.0 to +1.5 dB above 10 kHz) only if the mic is dull and noise-free.
4. **Two-Stage Compression (Natural Broadcast Punch):**
   - **Stage A (Peak Catcher):** Fast attack (3 to 8 ms), fast release (40 to 60 ms), ratio 4:1, catching only the loudest 3 to 5 dB peaks.
   - **Stage B (Leveling / Glue):** Slower attack (15 to 25 ms), medium release (100 to 150 ms), ratio 2.5:1 to 3:1, 2 to 4 dB steady gain reduction.
5. **True-Peak Limiter:** Brickwall ceiling at **-1.5 dBTP** (or -1.0 dBTP max) so codecs (AAC/Opus) never create inter-sample clipping.

## Stage 4: Multi-Speaker Leveling & Stem Delivery
1. **Speaker-by-Speaker Loudness Match:** On podcasts and interviews (segmented via WhisperX speaker diarization), normalize each speaker's isolated stem independently to within **+/- 0.5 LU** of each other before combining, so quiet guests are never drowned out by loud hosts.
2. **Room-Tone Patching:** Capture 3 to 5 seconds of clean room tone from the recording location and loop it gently under every trimmed silence or J-cut gap so the noise floor never drops to dead digital zero.
3. **Platform Loudness & Dynamic Range Targets:**
   - **YouTube / TikTok / X / Reels:** Integrated **-14.0 LUFS** (+/- 0.5 LU), True Peak **<= -1.5 dBTP**, LRA **5 to 8 LU**.
   - **Apple Podcasts / Spotify Spoken Word:** Integrated **-16.0 LUFS** (stereo) or **-19.0 LUFS** (mono), True Peak **<= -1.5 dBTP**.
   - **Broadcast / Streaming Film:** Integrated **-24.0 LKFS** (ATSC A/85) or **-23.0 LUFS** (EBU R128), True Peak **<= -2.0 dBTP**.

## Pre-Flight Checklist
- [ ] Raw dialogue audited for rumble, hiss, reverb, sibilance, and clipping before processing.
- [ ] Neural cleanup (Demucs / DeepFilterNet) sounds completely human with zero metallic/underwater artifacts.
- [ ] Multi-speaker voices matched within +/- 0.5 LU across the entire runtime.
- [ ] Room tone bridges every cut cleanly; zero pumping noise gates or dead-zero digital dropouts.
- [ ] Dialogue passes mono-compatibility and phone-speaker intelligibility check over the final music bed.
- [ ] Final integrated LUFS, True Peak dBTP, and LRA verified via `ebur128` measurement.