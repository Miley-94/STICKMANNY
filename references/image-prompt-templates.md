# Hybrid Mode — Image Plate Prompt Templates

Use these templates when generating scene plates for `"mode": "hybrid"` episodes (via `generate_image` or any external cloud image generator). Save plates under `<project>/plates/<scene_id>.png` at **16:9 (`1280×720` or `1920×1080`)** — or `9:16` for Shorts.

The renderer (`scripts/render_cosmic.py`) automatically composites **camera push-ins, shake, whip blurs, volumetric rain/steam/sparks, energy glows, diegetic monitors/timers, optional vector cast actors, and `-14 LUFS` audio** on top of your plates.

---

## 1. Universal Style Lock (Append to EVERY Prompt)
```text
2D dark graphic-novel anime-style background illustration, crisp dark charcoal-obsidian ink outlines (#141821), hard 2-tone cel shading with textured concrete/metal grime and subtle weathering, high-contrast cinematic lighting with ~70% cool dark shadow tones pierced by ONE strong warm or saturated key light, atmospheric depth haze, subtle shallow depth of field on far background, clean 16:9 wide composition, NO text watermarks, NO UI cards, NO logos, NO subtitles
```

## 2. Negative Prompt (Whenever Supported)
```text
photorealistic 3D render, glossy plastic CGI, blurry low-res, muddy flat gray, watermark, logo, YouTube UI, speech bubble, subtitles, extra floating text boxes, white stickman with swirl hair tuft, golden halo superhero, chibi anime sparkles
```

---

## 3. Environment Plate Templates (Leave Midground Clean for Vector Hero Compositing)

### A. Containment Vault / Lab Origin (Tier 1)
```text
Interior of a cavernous underground physics containment vault, massive circular steel blast door swung open on the left with black-and-yellow hazard stripes around the frame, riveted steel wall panels with rust stains and grime streaks, cool slate-blue shadows (#1C2538), single dramatic diagonal warm golden light shaft (#FFD166) pouring through the doorway onto a cracked concrete floor, empty central floor zone for character compositing, dark wall monitor frame on upper right, [Universal Style Lock]
```

### B. Breached Arena / Hall (Tier 2)
```text
Wide interior shot of a monumental stone testing arena hall, tiered stone bleacher rows receding into cool violet-lavender shadow (#4E4A73), diamond-lattice tall windows casting hard diagonal warm cream-gold sunbeams, huge jagged blast hole smashed straight through the thick stone back wall with floating hand-inked rubble chunks and dust haze revealing bright sunlit horizon outside, empty midground floor for character placement, [Universal Style Lock]
```

### C. Red Alert Corridor / Gantry (Tier 3)
```text
Wide low-angle interior of a colossal steel industrial containment chamber during emergency lockdown, deep burgundy-crimson shadowed walls (#2B0E18), twin dramatic red triangular warning light cones (#EF4444) sweeping across the metal bulkhead, cool pale-blue steam and fog hugging the reflective concrete floor, overhead dark gantry display frame centered near top for diegetic timer overlay, clear central standing area, [Universal Style Lock]
```

### D. Stormy Ruined City Night (Tier 4)
```text
Dramatic cinematic street-level view of a shattered modern city at night during heavy rain, towering dark indigo skyscrapers (#0D1426) with scattered warm yellow lit office windows receding into misty fog, jagged foreground concrete rubble slabs and bent rebar forming an uneven ground plane, moody blue-gray atmosphere ready for diagonal rain streaks and glowing energy rings, open center-left framing for hero silhouette, [Universal Style Lock]
```

### E. Dusty Desert Horizon / Megastructure (Tier 2 / 4)
```text
Vast desolate desert plateau under a warm dusty cream-peach twilight sky (#F3DFC1) fading to soft violet-slate overhead, dramatic crisp geometric cast shadows across the flat sandy ground, distant colossal broken ring or ruined mega-facility silhouette along the horizon, clean lower-third foreground for standing character, [Universal Style Lock]
```

### F. Deep Ocean Trench (Tier 3)
```text
Atmospheric underwater cross-section of a colossal dark abyssal ocean trench, towering jagged basalt canyon walls closing inward on left and right, deep cyan-navy water gradient (#082038 to #02050B), faint caustic shafts from far above, hydrothermal cracks on the rocky floor, clean vertical center shaft for rising steam plume and glowing core, [Universal Style Lock]
```

### G. Orbital / Planetary Scale (Tier 4)
```text
Epic cinematic space vista viewed from just above Earth's curved horizon limb, glowing thin plasma-cyan atmospheric rim against deep obsidian starfield (#05070D), giant banded gas planet looming off-center in the right background illuminated by harsh warm solar rim light, clean space in center-left for energy arc or character silhouette, [Universal Style Lock]
```

---

## 4. Full-Scene Character + Plate Rule
When you want the image generator to draw the hero/mentor/rival **directly inside the plate** (instead of compositing the vector rig on top):
1. Paste the **exact Identity Anchor** from `references/character-bible.md`.
2. In `episode.json`, set `"mode": "hybrid"`, `"plate": "plates/<id>.png"`, and omit `"actors"` so the vector rig doesn't double-draw on top.
3. Let `render_cosmic.py` still drive **camera push-in, shake, whip-pan blur, rain/sparks/steam/glow overlays, and diegetic monitors/timers**!

## 5. Multi-Layer Parallax (Optional Upgrade)
If you have separate background and foreground transparent PNGs:
```json
{
  "id": "s04_ruins",
  "mode": "hybrid",
  "plate_bg": "plates/s04_bg.png",
  "plate": "plates/s04_mid.png",
  "plate_fg": "plates/s04_fg.png",
  "fx": ["rain", "sparks", "vignette"]
}
```
The renderer scrolls `plate_bg` at `0.35×`, `plate` at `1.0×`, and `plate_fg` at `1.35×` for effortless 2.5D cinematic depth on CPU.
