---
name: whatif-cosmic-escalation
description: Create high-contrast, dark cinematic "What If" exponential escalation animated videos (16:9 YouTube or 9:16 Shorts) inspired by timestamped physics thought experiments (e.g., absorbing 1% of the Sun's power, doubling energy every hour, cosmic scale jumps from lab accidents to planets and stars). Features a locked original cast (Kai, Dr. Mira Vex, Rexx), rich multi-plane environments (containment vaults, breached arena, rain city ruins, desert megastructures, orbital limb), diegetic in-world telemetry, and dual-mode rendering (pure vector or hybrid image-plate compositing with 2.5D parallax and Skia FX) using skia-python + numpy + soundfile + edge-tts/ElevenLabs/ai33 + faster-whisper + ffmpeg locally with zero paid APIs required.
compatibility: opencode
license: MIT
metadata:
  domain: video-production
  style: dark-cinematic-escalation
  renderer: dual-mode-skia-hybrid-ffmpeg
---

# What-If Cosmic Escalation

Turns a sci-fi/physics hypothetical premise into a finished **16:9 (or 9:16) dark cinematic escalation video** with timestamped milestones, locked original characters, diegetic in-world monitors/gantry timers, atmospheric lighting tiers, synced narration, synthesized sci-fi risers/booms, and `-14 LUFS` audio mastering.

**Runs locally on modest hardware.** Powered by `skia-python`, `numpy`, `soundfile`, `faster-whisper`, and `ffmpeg` — optimized for dual-core laptops (e.g., i5-3437U, 8 GB RAM) via `--res 720` previews (`1280×720 @ 30 fps`) and pre-baked shot layer caching.

---

## Dual Rendering Modes (`"mode"` in `episode.json`)
1. **`"mode": "vector"` (Default & 100% Local):**
   - Zero-API, instant rendering using pure code Skia + Numpy.
   - Illustrated multi-layer sets (`containment_vault`, `breached_arena`, `red_alert_gantry`, `ruined_city_rain`, `desert_megastructure`, `oceanic_trench`, `orbital_limb`).
   - Dynamic original cast rigs (Kai, Dr. Mira Vex, Rexx) with poses, expressions, lip-sync, and tier-colored rim lighting.
2. **`"mode": "hybrid"` (Image Plates + 2.5D Motion):**
   - Use pre-generated cinematic scene plates (saved in `<project>/plates/<id>.png`).
   - The renderer automatically drives **camera push-ins, parallax drift, impact shake, whip-pan blurs, environmental rain/steam/sparks, energy glows, diegetic wall monitors, and optional vector character compositing** on top of the plates.
   - See `references/image-prompt-templates.md` for consistent generation prompts.

---

## Locked Original Cast (NEVER redesign per episode)
See `references/character-bible.md` and `references/character_sheet.png`:
- **KAI (Hero / "YOU"):** Minimalist pale ivory-slate oval head, twin swept-back charcoal-navy bangs, slate utility bodysuit, steel-olive shoulders, reactive neck collar ring + chest LED shifting across energy tiers (`#38BDF8` cyan -> `#F5A623` amber -> `#EF4444` red -> `#FFF3B0` solar).
- **DR. MIRA VEX (Mentor / Scientist):** Taller angular semi-realistic silhouette, warm deep-brown skin, silver-streaked braided bun, slim rectangular glasses, indigo-slate high-collar science coat with ivory trim & brass badge.
- **REXX (Containment Agent / Rival):** Broad muscular boxy silhouette, olive-tan skin, ash-blond buzz cut, steel-olive jumpsuit with hazard-yellow strap & wrist cuff, optional glowing amber tactical visor.

---

## Hard Rules
1. **Original scripts, characters, and visuals only.** Copy the *structure, pacing, lighting, and craft* from references — never another channel's exact character design, logo, watermark, script, or frames.
2. **Real physics first.** Check scientific constants (Sun luminosity `3.83 × 10^26 W`, Earth mass `5.97 × 10^24 kg`, Hiroshima yield `~63 TJ`, Mariana Trench depth `~10,984 m`). Clearly acknowledge where real physics ends and sci-fi containment begins.
3. **MANDATORY VOICE GATE (Step 3):**
   - Check boolean existence of `ELEVENLABS_API_KEY`, `AI33PRO_API_KEY`, `AI33_API_KEY`, `OPENAI_API_KEY` (never print or write keys).
   - If a premium TTS API is connected: tell the user which one was detected and **automatically proceed** to voice generation + `faster-whisper` word alignment.
   - If NOT connected: **STOP after `script.txt`** and give the clean copyable script so the user can bring back external audio (`voice.mp3`/`wav`/`m4a`) or connect an API, or explicitly opt into free `edge-tts`.
4. **Work in a separate project folder** (e.g., `cosmic_videos/<slug>/`), never inside this skill directory. Treat this skill folder as the engine.
5. **Respect laptop CPU limits:**
   - Default preview spec: `--res 720` (`1280×720 @ 30 fps`).
   - Final master: `--res 1080` (`1920×1080 @ 30 fps`) *only* after contact-sheet approval.
   - Pre-bake static backgrounds and lighting masks once per shot. Run bloom, vignette, and whip blurs in numpy.
6. **Look before full render:** Always inspect `sheet.jpg` (`--stills`) before running the full MP4 render.
7. **Clean diegetic UI:** Default to in-world monitors/timers (`"hud_style": "diegetic"`). Avoid corner-card clutter across every shot.

---

## Step-by-Step Workflow

### Step 0: Setup & Dependency Check
Skill root:
- Windows: `%USERPROFILE%\.config\opencode\skills\whatif-cosmic-escalation`
- Working project: `cosmic_videos\<slug>\` inside your workspace root.

Verify dependencies once:
```powershell
python -c "import skia, numpy, scipy, soundfile, edge_tts, faster_whisper; print('ALL OK')"
ffmpeg -version | Select-Object -First 1
```

### Step 1: Design the Escalation Ladder
Read `references/escalation-formula.md`.
Choose:
1. **Premise** (e.g. absorbing 1% of the sun, doubling gravity, stopping momentum).
2. **Format:** 16:9 YouTube (3 min, 5 min, 8 min) or 9:16 Short (30–60s).
3. **Pacing targets:**
   - Hook (first 60s): **1.8s–2.6s** avg shot.
   - Body: **2.4s–4.0s** avg shot.
   - Speech: **~145–158 wpm**.

### Step 2: Write `script.txt`
- Second-person (`"you"`), present tense, cinematic short sentences (6–14 words).
- Start at `0.0s` directly inside the origin incident (no `"welcome back"` or `"what if"` intro).
- Save to `<project>/script.txt`.

### Step 3: Voiceover & Timings (MANDATORY VOICE GATE)
Check for connected TTS APIs:
```powershell
foreach ($v in @('ELEVENLABS_API_KEY','AI33PRO_API_KEY','AI33_API_KEY','OPENAI_API_KEY')) {
  Write-Output ("$v set: " + [bool]([Environment]::GetEnvironmentVariable($v)))
}
```

**Branch cleanly:**
1. **If a premium TTS API IS connected:**
   - Auto-generate `<project>/voice.mp3` and run `faster-whisper` word alignment:
     ```powershell
     python "<skill>/scripts/make_voice_and_timing.py" "<project>/script.txt" "<project>" --provider auto
     ```
   - Proceed straight to `episode.json` without stopping.
2. **If NO premium TTS API is connected:**
   - **STOP after saving `<project>/script.txt`** and give the clean copyable script to the user.
   - Ask if they want to:
     - **(A)** Generate audio externally (ElevenLabs web, ai33.pro, mic) and bring back `voice.mp3` -> resume with:
       ```powershell
       python "<skill>/scripts/make_voice_and_timing.py" "<project>/script.txt" "<project>" --audio "<project>/voice.mp3"
       ```
     - **(B)** Set an API key (`ELEVENLABS_API_KEY`, etc.) and auto-continue.
     - **(C)** Explicitly opt into free built-in `edge-tts`:
       ```powershell
       python "<skill>/scripts/make_voice_and_timing.py" "<project>/script.txt" "<project>" --provider edge --voice en-US-AndrewNeural --rate +4%
       ```

### Step 4: Build `<project>/episode.json`
Sync scene durations directly to `words.json`.
Example:
```json
{
  "title": "What If You Absorbed 1% of the Sun?",
  "fps": 30,
  "hud_style": "diegetic",
  "scenes": [
    {
      "id": "s01_vault_origin",
      "mode": "vector",
      "duration": 2.2,
      "set": "containment_vault",
      "tier": "cyan",
      "accent": "#38BDF8",
      "shake": 0.35,
      "whip_out": true,
      "actors": [
        { "id": "kai", "x": 640, "y": 540, "h": 310, "pose": "recoil", "emotion": "shocked" }
      ]
    },
    {
      "id": "s02_breach_scale",
      "mode": "vector",
      "duration": 3.4,
      "set": "breached_arena",
      "tier": "amber",
      "accent": "#F5A623",
      "whip_in": true,
      "actors": [
        { "id": "kai", "x": 680, "y": 550, "h": 290, "pose": "ready", "emotion": "focused" },
        { "id": "mira", "x": 380, "y": 550, "h": 348, "pose": "explain", "emotion": "calm" }
      ]
    }
  ]
}
```

### Step 5: Contact Sheet Preview Check (`--stills`)
```powershell
python "<skill>/scripts/render_cosmic.py" "<project>/episode.json" --out "<project>/work" --stills --res 720
```
Inspect `<project>/work/sheet.jpg`. Verify staging, acting poses, and lighting tiers before rendering video.

> **HARD RULE — never run the full render before `sheet.jpg` is approved.** Stills cost
> ~1s total; a wasted full render costs minutes of CPU. Iterate on `--stills` only.

### Scene field reference (`episode.json`)
| Field | Default | Meaning |
| --- | --- | --- |
| `mode` | `vector` | `vector` (pure Skia) or `hybrid` (image plate + compositing) |
| `set` | `containment_vault` | One of the 7 illustrated sets (legacy `visual_kind` names still resolve) |
| `plate` | — | Hybrid only: plate path relative to the project dir |
| `duration` | `3.0` | Shot length in seconds — sync to `words.json` |
| `hud_style` | `diegetic` | `diegetic` (in-world monitors) or `telemetry` (corner cards) |
| `metric_label` / `metric_value` / `comparison` | — | Top-right telemetry card. **Presence of `metric_value` opts the shot into the full telemetry overlay** (headline, caption, progress bar) — legacy episodes do this automatically; omit them for clean cinematic shots |
| `headline` | — | Upper-center banner, max ~4–5 words, snaps in on the cut (telemetry overlay only) |
| `caption` | — | Bottom subtitle pill (telemetry overlay only, or set `"show_captions": true` alone) |
| `shake` | `0.0` | Impact shake `0.0–1.0`; `>= 0.6` auto-triggers the flash beat |
| `flash` | auto | Additive hit for first `0.12s`; auto `0.55` when `shake >= 0.6`, else `0` |
| `flash_color` | `#FFF3B0` | Flash tint (use `#EF4444` on red-alert beats) |
| `bloom` | `0.35` | Highlight bloom amount (quarter-res, numpy) |
| `vignette` | `0.55` | Corner darkening `0–1` |
| `contrast` / `lift` | `0.98` / `0.015` | Grade; raise contrast to `1.05–1.12` for harder noir |
| `whip_in` / `whip_out` | `false` | Whip-pan blur — **only on location jumps**, never same-room cuts |
| `letterbox` | `false` | `8–10%` bars, peak reaction close-ups only |
| `timestamp` + `show_timestamp` | — | Milestone pill, only on escalation jumps |
| `scale_progress` | `0.5` | `0–1` escalation position; drives the `mix_audio.py` tension curve |
| `shot` | `medium` | Framing: `wide` / `medium` / `closeup` / `extreme_low` — alternate sizes so cuts never feel static |
| `actors[]` | auto-Kai | `id, x, y, h, pose, emotion, face, visor, walking, mouth` |

Measured on this machine at `1280×720 @ 30 fps`: **~70 ms/frame**, ~11 s for a
108-frame preview, ~19 s for the same at `1080p`, **0.1 s** on a cached re-run.

### Step 6: Render Video (Per-Shot Cached Segments)
```powershell
# Fast 720p @ 30 fps preview
python "<skill>/scripts/render_cosmic.py" "<project>/episode.json" --out "<project>/work" --res 720

# HD 1080p master (optional after sheet approval)
python "<skill>/scripts/render_cosmic.py" "<project>/episode.json" --out "<project>/work" --res 1080
```
Produces `<project>/work/video_silent.mp4`.

### Step 7: Synthesize Sci-Fi SFX + Music & Master (`-14 LUFS`)
```powershell
python "<skill>/scripts/mix_audio.py" "<project>/episode.json" --voice "<project>/voice.mp3" --video "<project>/work/video_silent.mp4" --out "<project>/out/final.mp4"
```

### Step 8: Deliver
Verify stream with `ffprobe` and deliver the master path with duration, cut count, and scientific anchors checked.

---

## Files in This Skill
- `references/character-bible.md` — Locked cast specifications & image-gen prompt anchors
- `references/character_sheet.png` — Visual turnaround & expression sheet
- `references/style-bible.md` — Cinematography, lighting tiers, linework, and cut rhythm measured from references
- `references/image-prompt-templates.md` — Consistent prompt templates for hybrid image plates
- `references/escalation-formula.md` — Exponential narrative arc & physics anchors
- `references/audio-and-pacing.md` — Narration cadence & sound design
- `scripts/cast.py` — Locked character rigs & character-sheet generator
- `scripts/sets_cosmic.py` — Multi-layer illustrated sci-fi sets
- `scripts/render_cosmic.py` — Dual-mode (vector + hybrid) camera, lighting, and per-segment renderer
- `scripts/make_voice_and_timing.py` — Mandatory Voice Gate + faster-whisper alignment
- `scripts/mix_audio.py` — Escalating sub-drone/riser generator & -14 LUFS audio mastering
