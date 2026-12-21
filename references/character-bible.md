# Character Bible — Locked Original Cast

These three original characters are **permanently locked** across every video produced by `whatif-cosmic-escalation`. Never redesign them per episode, and never copy any reference channel's character silhouette, hair swirl, halo, logo, or costume.

Reference turnaround & expression sheet: `references/character_sheet.png` (generated from `scripts/cast.py --sheet`).

---

## 1. KAI — Main Hero ("YOU", second-person protagonist)

- **Role:** Viewer stand-in, escalating conduit/subject, stoic-to-overwhelmed emotional anchor.
- **Style role:** Minimalist, ultra-readable silhouette that pops instantly inside complex sci-fi/ruined worlds.
- **Height / proportions:** `1.00×` baseline (`~1 : 3.1` stylized athletic head-to-body ratio; unit height = `100` from feet `y=0` to crown `y=-100`).
- **Head:** Soft rounded-oval (slightly taller than wide, NOT a pure circle), matte pale ivory-slate `#EBF0F5`, cool cel-shade crescent `#A9B8CF`, **no nose**.
- **Signature hair:** **Twin swept-back charcoal-navy angled bangs** (`#1B2436`) framing the upper-right temple (instant silhouette recognition, zero swirl tuft).
- **Face:** Bold dark horizontal brows (`#141821`), large expressive oval/pill eyes with crisp white glint ticks, minimal line/oval/open mouth shapes.
- **Outfit:**
  - Fitted slate-charcoal utility bodysuit `#2B3240` (cel shadow `#1C212C`).
  - Muted steel-olive shoulder panels `#5D6673`.
  - Single diagonal chest harness strap `#404959` with subtle buckle.
  - Dark tactical boots `#181C26`.
- **Signature Brand Detail (Diegetic Escalation):**
  - **Reactive neck collar ring + tiny chest core LED** that shifts color with the scene's energy tier:
    - Baseline / Tier 1: `#38BDF8` (plasma cyan)
    - Surge / Tier 2: `#F5A623` (solar amber)
    - Critical / Tier 3: `#EF4444` (breach crimson)
    - Cosmic / Tier 4: `#FFF3B0` (white-gold)
- **Ink:** `#141821`, crisp bold uniform contour.

**Hybrid Image-Gen Identity Anchor (copy verbatim into prompts):**
> `minimalist 2D cel-shaded stylized protagonist named Kai, sleek rounded-oval pale ivory-slate head (#EBF0F5) with no nose, twin swept-back dark charcoal-navy angled hair bangs on the upper side, large dark oval eyes with crisp white specular ticks, bold horizontal dark eyebrows, wearing a fitted dark slate-charcoal utility bodysuit with steel-olive shoulder panels, a single diagonal chest harness strap, dark tactical boots, and a thin glowing [cyan/amber/red/white-gold] neck collar ring and tiny chest core LED; clean bold dark ink outlines (#141821), hard cool-blue crescent cel shading`

---

## 2. DR. MIRA VEX — Mentor / Scientist / Authority

- **Role:** Explains the physics, warns about limits, anchors human stakes against cosmic numbers.
- **Style role:** Taller, sharper, semi-realistic proportions contrasting Kai's simplicity.
- **Height / proportions:** `1.20×` Kai (`~1 : 5.2` angular stylized-realistic ratio).
- **Skin:** Warm deep brown `#8C5A3C` (cel shadow `#663F29`).
- **Hair:** Dark espresso `#221B1D` pulled into a neat **silver-streaked braided bun** (`#9AA5B4` streaks).
- **Face:** Angular jawline, subtle cheekbones/collar lines, calm authoritative eyes, slim rectangular dark-frame glasses with soft white diagonal glint.
- **Outfit:**
  - Tailored deep indigo-slate high-collar science coat `#1F2A44` (cel shadow `#131A2D`).
  - Crisp ivory high collar trim `#E5E9F0`.
  - Subtle brass-gold center seam & chest ID badge `#D4A94E`.
  - Dark slacks & low boots `#181B24`.

**Hybrid Image-Gen Identity Anchor:**
> `tall angular 2D cel-shaded female scientist Dr. Mira Vex, warm deep-brown skin, silver-streaked dark braided bun hair, slim rectangular dark glasses with slight specular glint, sharp jawline and calm analytical expression, wearing a tailored deep indigo-slate high-collar lab coat with crisp ivory inner collar trim and subtle brass chest seam badge; clean dark ink outlines, hard 2-tone cel shading`

---

## 3. REXX — Rival / Containment Agent / Skeptic

- **Role:** Physical threat, containment enforcer, skeptical counterpoint, scale comparison against Kai's power.
- **Style role:** Broad, heavy-shouldered angular silhouette contrasting both Kai and Mira.
- **Height / proportions:** `1.28×` Kai (`~1 : 4.8` muscular boxy silhouette, wide shoulders).
- **Skin:** Muted olive-tan `#C49B74` (cel shadow `#9B7554`).
- **Hair:** Short ash-blond buzz cut `#C7BCA8`.
- **Face:** Square jaw, heavy brow ridge, optional **glowing amber tactical half-visor** (`#F5A623` on `visor=True` / breach scenes).
- **Outfit:**
  - Heavy matte steel-olive containment jumpsuit `#4E5550` (cel shadow `#343936`).
  - **Hazard-yellow (`#EAB308`) wrist cuff & diagonal chest strap.**
  - Charcoal shoulder pads & heavy dark boots `#1D2126`.

**Hybrid Image-Gen Identity Anchor:**
> `broad-shouldered angular 2D cel-shaded male containment agent Rexx, square jaw, ash-blond buzz-cut hair, olive-tan skin, optional glowing amber tactical half-visor across eyes, wearing a heavy matte steel-olive armored jumpsuit with dark shoulder pads, a hazard-yellow diagonal strap and wrist cuff, heavy dark boots; clean dark ink outlines, hard 2-tone cel shading`

---

## 4. Shared Rig Vocabulary (`scripts/cast.py`)
- **Poses:** `idle`, `explain`, `present`, `point`, `shrug`, `hips`, `arms_crossed`, `ready`, `punch`, `recoil`, `brace`, `fall`, `hold`, `head_clutch`, `walk`
- **Emotions:** `neutral`, `calm`, `stoic`, `smug`, `focused`, `shocked`, `alarmed`, `angry`, `tired`, `worried`, `awe`, `confident`
- **Lip-sync shapes (driven by audio RMS + `words.json`):** `closed`, `mid`, `open`, `o`
- **Acting rules (always active):**
  - Subtle continuous breathing (seeded per character)
  - Deterministic blinking every `2.6–4.0s`
  - Pose transitions ease with overshoot (`back()`) — anticipation → strike → settle
  - Tier-matched rim light on the key-light edge when inside high-contrast scenes
