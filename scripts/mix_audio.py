"""
mix_audio.py — Synthesize an escalating sci-fi drone + riser + impact booms, mix with voice,
and master the finished MP4 to -14 LUFS using ffmpeg.

Usage:
    python mix_audio.py episode.json --voice voice.mp3 --video work/video_silent.mp4 --out out/final.mp4
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf


def make_sci_fi_bed(scenes: list[dict], sr: int = 44100) -> np.ndarray:
    total_dur = sum(float(s.get("duration", 3.0)) for s in scenes)
    n = max(sr, int(round(total_dur * sr)))
    t = np.arange(n, dtype=np.float32) / sr

    # Build smooth tension curve from scene scale_progress
    tension = np.zeros(n, dtype=np.float32)
    cur = 0
    for s in scenes:
        dur = float(s.get("duration", 3.0))
        cnt = int(round(dur * sr))
        end = min(n, cur + cnt)
        p = float(s.get("scale_progress", 0.5))
        tension[cur:end] = p
        cur = end
    # Smooth tension slightly
    k = min(sr, max(1, n // 40))
    tension = np.convolve(tension, np.ones(k, dtype=np.float32) / k, mode="same")

    # Dark sub-drone + rising harmonic fifth
    drone = (
        0.34 * np.sin(2 * np.pi * (46.0 + 18.0 * tension) * t)
        + 0.16 * np.sin(2 * np.pi * (69.0 + 27.0 * tension) * t)
        + 0.08 * np.sin(2 * np.pi * (110.0 + 55.0 * tension) * t) * (0.3 + 0.7 * tension)
    )
    bed = drone * (0.14 + 0.16 * tension)

    # Cut impacts + brief risers on milestone cuts
    rng = np.random.default_rng(7)
    cur = 0
    for idx, s in enumerate(scenes):
        dur = float(s.get("duration", 3.0))
        shake = float(s.get("shake", 0.0))
        if shake >= 0.25 or idx > 0:
            imp_len = min(int(0.55 * sr), n - cur)
            if imp_len > 10:
                it = np.arange(imp_len, dtype=np.float32) / sr
                freq = 92.0 * np.exp(-it * 5.2) + 32.0
                phase = 2 * np.pi * np.cumsum(freq) / sr
                boom = np.sin(phase) * np.exp(-it * 5.8) * (0.28 + 0.36 * shake)
                bed[cur:cur + imp_len] += boom
        # Short riser right before next major cut
        if shake >= 0.45 and cur > int(0.45 * sr):
            r_len = int(0.45 * sr)
            rt = np.arange(r_len, dtype=np.float32) / sr
            rf = 140.0 + 480.0 * (rt / 0.45) ** 2
            rp = 2 * np.pi * np.cumsum(rf) / sr
            riser = (0.12 * np.sin(rp) + 0.06 * rng.standard_normal(r_len).astype(np.float32)) * (rt / 0.45) ** 2
            bed[cur - r_len:cur] += riser
        cur += int(round(dur * sr))

    peak = float(np.max(np.abs(bed))) + 1e-6
    bed = bed / max(1.0, peak / 0.85)
    return bed.astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", help="Path to episode.json")
    ap.add_argument("--voice", default="", help="Optional voice.mp3/wav path")
    ap.add_argument("--video", required=True, help="Silent rendered MP4")
    ap.add_argument("--out", required=True, help="Output final MP4")
    ap.add_argument("--bed-db", type=float, default=-14.0, help="Music bed level relative to full scale (under voice)")
    args = ap.parse_args()

    episode = json.loads(Path(args.episode).read_text(encoding="utf-8"))
    out_mp4 = Path(args.out)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    bed_wav = out_mp4.parent / "_bed_temp.wav"

    bed = make_sci_fi_bed(episode["scenes"])
    sf.write(str(bed_wav), bed, 44100)

    if args.voice and Path(args.voice).exists():
        # Mix voice + quieter bed, duck bed slightly, loudnorm to -14 LUFS
        fc = (
            f"[1:a]aresample=44100[v];"
            f"[2:a]volume={args.bed_db}dB[b];"
            f"[v][b]amix=inputs=2:duration=longest:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-i", args.video,
            "-i", args.voice,
            "-i", str(bed_wav),
            "-filter_complex", fc,
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", str(out_mp4),
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", args.video,
            "-i", str(bed_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", str(out_mp4),
        ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    bed_wav.unlink(missing_ok=True)
    if res.returncode != 0:
        print("FFMPEG ERROR:", res.stderr[-800:], file=sys.stderr)
        sys.exit(res.returncode)
    print(f"DONE final master -> {out_mp4}")


if __name__ == "__main__":
    main()
