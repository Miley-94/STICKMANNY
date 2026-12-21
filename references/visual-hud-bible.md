# Visual & Telemetry HUD Bible — Dark Cosmic Style

## 1. Color Palette (High-Contrast Dark Telemetry)
The background stays dark so glowing energy, gauges, and crisp white typography carry all visual focus.

| Token | Hex | Use |
| --- | --- | --- |
| `bg_deep` | `#05070D` | Outer space / deep void |
| `bg_panel` | `#0E1626` | Lab walls, HUD pills, metric panels |
| `grid_line` | `#1C2942` | Subtle schematic grid, horizon lines |
| `text_primary` | `#F8FAFC` | Main numbers, headlines, captions |
| `text_muted` | `#94A3B8` | Labels, baseline ticks |
| `solar_amber` | `#FF9E1B` | Primary heat / solar escalation |
| `core_gold` | `#FFD166` | Peak intensity / white-hot rims |
| `plasma_cyan` | `#38BDF8` | Containment, lab origin, ocean depth |
| `critical_red` | `#EF4444` | Danger thresholds, blast waves, nuclear tier |

## 2. Four Lighting Tiers (Escalate Across the Episode)
1. **Tier 1 — Containment Lab (`#38BDF8` cyan → `#FF9E1B` amber leak):** Cool industrial lines, warning strobe, first molten glow at the center.
2. **Tier 2 — Critical Surge (`#FF9E1B` → `#EF4444`):** Concentric blast waves, vibrating HUD frame, bright core expansion, red danger ring.
3. **Tier 3 — Deep Earth / Orbit (`#0EA5E9` trench teal → `#05070D` orbital night):** Strong silhouettes, curved horizon glow, depth/altitude telemetry bars.
4. **Tier 4 — Solar / Cosmic (`#FFD166` white-gold → `#F97316` corona):** Blazing radial arcs, planetary scale discs, full-scale energy meter maxed out.

## 3. HUD Safe Zones (16:9 `1920×1080` or scaled `1280×720`)
Keep the **center 35%–70% vertical band** clear for the hero visual!

- **Top-left badge:** Milestone Timestamp (`HOUR 03 · 03:00 AM`) — crisp monospace/bold pill.
- **Top-right card:** Metric Label + Oversized Value (`CORE OUTPUT` / `8.4 GW`). Accent border matches scene intensity.
- **Upper-center (optional):** Short punchy `headline` (max 4–5 words) that snaps in on the cut.
- **Bottom-center:** Subtitle/caption pill (max 1–2 short lines, high-contrast white on translucent dark pill).
- **Very bottom bar:** Continuous **Scale Progress Meter** (`0.0` → `1.0`) showing how close you are to `1% SUN`.

## 4. Motion & CPU Performance Rules
- **Shot length:** `2.0s–3.8s` average for Shorts/hooks; `3.0s–5.5s` for longer YouTube segments.
- **Continuous motion:** Every shot should slowly push in (`zoom` `1.00 -> 1.06`) or pulse — never a dead static frame.
- **Impact shake:** Use `shake` (`0.0`–`1.0`) on shockwave, blast, sneeze, and containment-breach cuts; decays exponentially after the first `0.45s`.
- **Fake bloom cheaply on CPU Skia:** Instead of expensive full-frame Gaussian blurs, draw 2–3 stacked translucent strokes/circles (`alpha 0.12`, `0.26`, `0.95`) with decreasing radius. Keeps 720p/1080p renders fast on 2-core laptops!
- **One idea per frame:** Never crowd more than 1 hero graphic + 1 timestamp badge + 1 metric readout + 1 caption line.
