# Audio, Voice & Pacing Guide

## 1. Voice Workflow Priority (Mandatory Gate)
Always check for a connected premium TTS provider **before** generating audio:
1. **Auto-proceed with connected premium TTS API:**
   - **ElevenLabs** (`ELEVENLABS_API_KEY`, optional `ELEVENLABS_VOICE_ID`)
   - **ai33.pro** (`AI33PRO_API_KEY` or `AI33_API_KEY`, or connected ai33.pro MCP/tool)
   - If detected, tell the user which provider is used and proceed automatically to generate `voice.mp3` + `words.json`.
2. **External audio handoff (ask first when no premium API is connected):**
   - Stop after `script.txt`, hand over the clean spoken script in a copyable block with word count and estimated duration, and **wait** for the user to bring back `voice.mp3` / `voice.wav` / `voice.m4a`.
   - Resume with `--audio "<path>"` so `faster-whisper` aligns `words.json` directly to their real audio.
3. **Free built-in `edge-tts` (explicit choice only):**
   - Use `python -m edge_tts` only when the user explicitly opts in or runs a quick test.
   - Recommended narrators:
     - `en-US-AndrewNeural` (warm, documentary storytelling)
     - `en-US-ChristopherNeural` (deeper sci-fi/dramatic cadence)
     - `en-US-BrianNeural` (crisp, fast-paced explainer)
     - `en-GB-RyanNeural` (calm British science narrator)
   - Recommended rate: `+3%` to `+8%` for crisp escalation momentum without sounding rushed.

## 2. Word Timing Clock
Run `scripts/make_voice_and_timing.py` to produce `words.json` via `faster-whisper` (CPU `int8` mode — works smoothly on 8 GB RAM with the `tiny` or `base` model).

- Default Whisper model for modest laptops: `--whisper-model tiny` (fast on CPU, accurate enough for English narration timing). Use `base` or `small` if you want tighter word splits.
- Map each scene's `duration` in `episode.json` directly to the speech segment span in `words.json`, plus `0.15s–0.35s` breath room on major milestone jumps.

## 3. Sound Design (`scripts/mix_audio.py`)
Every cut should feel *heavy*:
- **Escalating sub-drone bed:** Starts dark and quiet (~55 Hz sine + filtered fifth harmonic), gradually lifts brightness and tension as `scale_progress` moves `0.0 -> 1.0`.
- **Pre-cut risers:** Short sweeping sine/noise swell (`0.45s`) leading into major jump cuts (`blast_wave`, `orbit_eject`, `planet_scale`, `solar_core`).
- **Cut impact boom:** Low punch (`95 Hz -> 34 Hz` exponential pitch drop) triggered at the start of every high-shake scene.
- **Ducking & mastering:** Voice sits clearly on top; music bed ducks to roughly **-18 to -21 dB under voice**. Final master normalized with `ffmpeg loudnorm=I=-14:TP=-1.5:LRA=11`.
