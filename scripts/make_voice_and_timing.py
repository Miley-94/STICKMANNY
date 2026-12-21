"""
make_voice_and_timing.py — Voiceover generation (ElevenLabs / ai33.pro / OpenAI / edge-tts / external audio)
and word-level timing alignment (faster-whisper).

MANDATORY VOICE GATE RULES:
  1. Check boolean existence of ELEVENLABS_API_KEY, AI33PRO_API_KEY, AI33_API_KEY, OPENAI_API_KEY.
     NEVER print or log secret key values.
  2. If a premium TTS API is connected: tell the user which provider was detected and proceed
     automatically to audio generation + faster-whisper word alignment.
  3. If NO premium TTS API is connected: STOP after script.txt and give clean copyable script
     so the user can bring back voice.mp3/wav/m4a or connect their key, or explicitly run --provider edge.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Tuple


def get_connected_tts_provider() -> Tuple[str, str]:
    """Check boolean existence of known TTS env vars without printing secret values."""
    if os.environ.get("ELEVENLABS_API_KEY", "").strip():
        return "elevenlabs", "ELEVENLABS_API_KEY"
    if os.environ.get("AI33PRO_API_KEY", "").strip():
        return "ai33", "AI33PRO_API_KEY"
    if os.environ.get("AI33_API_KEY", "").strip():
        return "ai33", "AI33_API_KEY"
    if os.environ.get("OPENAI_API_KEY", "").strip():
        return "openai", "OPENAI_API_KEY"
    return "", ""


async def synth_edge(text: str, out_mp3: Path, voice: str, rate: str):
    import edge_tts
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def synth_elevenlabs(text: str, out_mp3: Path, voice_id: str, model_id: str):
    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY environment variable is not set.")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = json.dumps({
        "text": text,
        "model_id": model_id,
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.78},
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_mp3.write_bytes(resp.read())


def synth_openai(text: str, out_mp3: Path, voice: str = "onyx", model: str = "tts-1"):
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
    url = "https://api.openai.com/v1/audio/speech"
    payload = json.dumps({
        "model": model,
        "voice": voice,
        "input": text,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_mp3.write_bytes(resp.read())


def synth_ai33(text: str, out_mp3: Path, voice_id: str):
    api_key = (os.environ.get("AI33PRO_API_KEY", "") or os.environ.get("AI33_API_KEY", "")).strip()
    if not api_key:
        raise RuntimeError("AI33PRO_API_KEY or AI33_API_KEY environment variable is not set.")
    # Standard compatible endpoint for ai33 / OpenAI-compatible audio speech
    url = "https://api.ai33.pro/v1/audio/speech"
    payload = json.dumps({
        "model": "tts-1",
        "voice": voice_id or "alloy",
        "input": text,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_mp3.write_bytes(resp.read())


def align_words(audio_path: Path, model_size: str) -> dict:
    try:
        import av
        orig = av.open
        av.open = lambda *a, **k: orig(*a, **{x: y for x, y in k.items() if x != "metadata_errors"})
    except Exception:
        pass

    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(audio_path), word_timestamps=True, vad_filter=True)
    words = []
    segs = []
    for seg in segments:
        segs.append({"start": round(seg.start, 3), "end": round(seg.end, 3), "text": seg.text.strip()})
        for w in seg.words or []:
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    return {"duration": round(info.duration, 3), "language": info.language, "segments": segs, "words": words}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script", help="Path to script.txt")
    ap.add_argument("out_dir", help="Project output folder")
    ap.add_argument("--provider", default="auto", choices=["auto", "elevenlabs", "ai33", "openai", "edge"])
    ap.add_argument("--voice", default="en-US-AndrewNeural", help="TTS voice name")
    ap.add_argument("--rate", default="+4%", help="edge-tts speech rate")
    ap.add_argument("--eleven-voice-id", default=os.environ.get("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB"))
    ap.add_argument("--eleven-model", default="eleven_multilingual_v2")
    ap.add_argument("--audio", default="", help="Use an existing external voice file instead of TTS")
    ap.add_argument("--whisper-model", default="tiny", help="tiny (fastest CPU), base, or small")
    ap.add_argument("--skip-whisper", action="store_true", help="Skip word alignment step")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    script_text = Path(args.script).read_text(encoding="utf-8").strip()

    if args.audio:
        audio_path = Path(args.audio)
        if not audio_path.exists():
            print(f"ERROR: audio file not found: {audio_path}", file=sys.stderr)
            sys.exit(1)
        print(f"Using external audio -> {audio_path}")
    else:
        audio_path = out_dir / "voice.mp3"
        provider = args.provider
        if provider == "auto":
            detected_prov, env_var_name = get_connected_tts_provider()
            if detected_prov:
                provider = detected_prov
                print(f"[VOICE GATE] Connected TTS API detected via {env_var_name} -> proceeding with {provider}")
            else:
                print(
                    "NO_PREMIUM_TTS_DETECTED: Stop after script.txt. Provide external audio via --audio, "
                    "set ELEVENLABS_API_KEY/AI33PRO_API_KEY/OPENAI_API_KEY, or explicitly run with --provider edge.",
                    file=sys.stderr,
                )
                sys.exit(2)

        if provider == "elevenlabs":
            print(f"Synthesizing TTS with ElevenLabs ({args.eleven_model})...")
            synth_elevenlabs(script_text, audio_path, args.eleven_voice_id, args.eleven_model)
        elif provider == "openai":
            print("Synthesizing TTS with OpenAI (onyx)...")
            synth_openai(script_text, audio_path, voice=args.voice or "onyx")
        elif provider == "ai33":
            print("Synthesizing TTS with ai33.pro...")
            synth_ai33(script_text, audio_path, voice_id=args.voice or "alloy")
        else:
            print(f"Synthesizing TTS with free edge-tts {args.voice} ({args.rate})...")
            asyncio.run(synth_edge(script_text, audio_path, args.voice, args.rate))
        print(f"WROTE {audio_path}")

    if not args.skip_whisper:
        print(f"Aligning words with faster-whisper ({args.whisper_model}, CPU int8)...")
        data = align_words(audio_path, args.whisper_model)
        wpath = out_dir / "words.json"
        wpath.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"WROTE {wpath} ({len(data['words'])} words, {data['duration']:.2f}s)")


if __name__ == "__main__":
    main()
