# Style Bible — Dark Cinematic "What If" Escalation

Measured from 3 full-length reference videos (`1280×720`, `30 fps`, ~15–19.5 min each) and 8 keyframe stills. Use this for **craft, pacing, lighting, composition, and cinematography only** — never copy another channel's characters, logos, scripts, or exact frames.

---

## 1. The Core Visual Principle: Hero Contrast
- **Minimalist iconic protagonist** (clean shapes, bold dark outline, expressive eyes/brows, low surface noise) placed inside **grounded, atmospheric, textured sci-fi worlds** alongside **more detailed, angular supporting characters**.
- Result: your eye locks onto the protagonist in `< 0.1s` even in chaotic rubble, rain, crowds, or wide establishing shots.

## 2. Linework & Shading
- **Outline ink:** Dark charcoal-obsidian `#141821` (never muddy gray, rarely pure `#000000`).
  - Foreground hero / hands: `2.8–4.0 px` at `720p` (`4.2–6.0 px` at `1080p`).
  - Midground props / supporting cast: `2.0–3.0 px` at `720p`.
  - Distant architecture / crowds: `1.0–1.8 px` or un-inked haze silhouettes.
- **Cel shading (2-tone hard edge):**
  - Base fill + single cool-tinted shadow crescent on the side away from the key light (cool slate-blue / lavender shift, *never* muddy black).
  - Thin warm/tier-colored rim highlight (`2–4 px`) on the edge facing strong key lights, explosions, or doorways.
- **No sterile flat rects:** Architectural backgrounds include panel seams, corner rivets, subtle surface grime/rust blotches, diagonal cracks, or debris chunks so environments feel lived-in and heavy.

## 3. Four Escalating Lighting Tiers
Always keep **~65–75% of the frame in cool/dark shadow values** so **one strong warm or saturated key light** carries the drama.

| Tier | Mood | Shadow Base | Secondary Mid | Key Light / Accent | Typical Scenes |
| --- | --- | --- | --- | --- | --- |
| **1 — Containment Steel** | Tense, clinical, quiet dread | `#121826` | `#2C3545` | `#FFD166` / `#38BDF8` | Vault doors, labs, transport bays, power leak |
| **2 — Sunlit Dusk / Arena** | Monumental scale, daylight punch | `#3F3B63` | `#6B668E` | `#F4DEC0` / `#F5B749` | Courtyards, cracked walls, deserts, horizons |
| **3 — Breach / Alert** | Emergency, escalating threat | `#230B14` | `#4D1924` | `#EF4444` / `#FF9E1B` | Red warning corridors, sirens, blast shockwaves |
| **4 — Storm / Cosmic Climax** | Mythic, apocalyptic, awe | `#090E1C` | `#1C2540` | `#FFF3B0` / `#FF9E1B` | Rain city ruins, orbital eject, planets, solar core |

## 4. Environment Depth Layers (3–4 Planes)
1. **Far background (`0.15–0.3×` parallax):** Sky gradient, glowing energy ring/horizon, blurred skyline, clouds, distant crowd wash.
2. **Midground set (`1.0×`):** Inked architecture (vault, arena, corridor, rubble), wall monitors, diagonal volumetric light shafts.
3. **Hero & active props (`1.0×`):** Grounded contact shadow, Kai / Mira / Rexx, glowing effects, debris, projectiles.
4. **Foreground & atmosphere (`1.2–1.5×` parallax):** Optional blurred over-the-shoulder speaker silhouette, low floor fog/steam, rain streaks, floating dust/sparks, subtle vignette.

## 5. Camera Language & Framing Cycle
- **Never hold a dead static frame.** Every shot carries a subtle slow push-in (`zoom 1.00 -> 1.05–1.08`), gentle pan, or pulse.
- **Alternate shot sizes** to prevent jump cuts:
  - `wide` (establishing scale, tiny hero against huge architecture/horizon)
  - `medium` (waist/full-body acting, two-shots, dialogue)
  - `closeup` (head/shoulders emotional reaction, eye twitch, sweat, brow furrow)
  - `ots` (over-the-shoulder with blurred dark foreground speaker silhouette)
  - `extreme_low` / `fall` (hero vs. towering threat, falling streaks)
- **Whip-pan transitions:** Horizontal box-blur sweep (`hblur`) **only on location jumps** (never spam on same-room cuts).
- **Impact shake:** Decaying high-frequency shake (`shake 0.3–1.0`) + brief `0.12s` additive white/amber flash on breach/blast/punch beats.
- **Letterbox framing:** Optional subtle black bars (`8–10%` top/bottom) strictly on peak dramatic reaction close-ups (`"letterbox": true`).

## 6. Diegetic Telemetry & Typography (Default: `"hud_style": "diegetic"`)
- **Do NOT clutter every shot** with 4 corner cards + headline + comparison pill + huge subtitle box.
- Place numbers **inside the world** whenever possible:
  - Containment wall displays (`REGEN 1.0 s`, `LOAD 8.4 GW`)
  - Overhead digital gantry clocks (`RUN 24:00:00`, `HOUR 14`)
  - Stenciled bay/door numbers (`BAY 04`, `SECTOR 7`)
  - Clean infographic cutaway beats (silhouette comparisons, thermometers, orbital scale bars)
- **Optional subtle milestone chip:** Show a crisp compact timestamp pill *only* on major escalation jumps (`"show_timestamp": true` or when `timestamp` changes).
- **Typography:**
  - Telemetry / clocks: Bold monospace (`Consolas`, `Cascadia Mono`, `DejaVu Sans Mono`).
  - Headlines / milestones: Bold geometric sans (`Segoe UI Bold`, `Arial Bold`, `DejaVu Sans Bold`).
  - Keep burned-in captions OFF in clean cinematic mode unless explicitly requested (`"show_captions": true`), or concise 1-line bottom-safe text when enabled.
- Classic floating corner HUD remains available via `"hud_style": "telemetry"` for backward compatibility.

## 7. Measured Pacing & Cut Rhythm
Measured across the first 180s of all 3 reference videos (deduplicated cuts ≥ `0.45s` apart):
- `100x Gravity`: **99 cuts / 180s** → **`1.82s` avg shot (~33 cuts/min)**
- `Magic School`: **99 cuts / 180s** → **`1.82s` avg shot (~33 cuts/min)**
- `100 Years of Training`: **81 cuts / 180s** → **`2.22s` avg shot (~27 cuts/min)**

**Production targets:**
- **Hook (first 60s):** `1.8s–2.6s` per shot (~23–33 cuts/min), starting straight inside the incident at `0.0s`.
- **Body:** `2.4s–4.2s` per shot (~15–25 cuts/min), faster during escalation bursts (`0.8s–1.8s`).
- **Action clusters:** Optional `0.1–0.3s` flash/whip beats on heavy impacts.
- **Narration rate:** `~145–158 wpm`.

## 8. Laptop CPU Budget (i5-3437U, 8 GB RAM, iGPU)
- **Default preview spec:** `1280×720` (`--res 720`) at **`30 fps`**.
- **Final master:** `1920×1080` (`--res 1080`) at **`30 fps`** *only* after `sheet.jpg` approval.
- **Mandatory optimizations:**
  - Pre-bake static background, multiply light mask, and additive glow map **once per shot** with overscan padding (`PADX=180, PADY=110` at 720p / scaled for 1080p).
  - Run full-frame bloom (quarter-res), vignette, LUT grade, and whip-pan `hblur` in **numpy** (zero per-frame full-screen Skia `MaskFilter.MakeBlur`).
  - Render **per-shot cached MP4 segments** (`work/segs720/0000.mp4` + `.ok` hash) so tweaking one scene never re-renders the whole video.
