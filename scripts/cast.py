"""
cast.py — Locked original cast rigs for whatif-cosmic-escalation.

Cast (NEVER redesign per episode):
  - kai  : Minimalist athletic hero ("YOU"), oval ivory-slate head, twin swept-back
           charcoal-navy bangs, slate-charcoal utility bodysuit, steel-olive shoulders,
           diagonal harness, power-reactive neck collar ring + chest core LED.
  - mira : Dr. Mira Vex (mentor/scientist), taller angular semi-realistic build,
           warm deep-brown skin, silver-streaked braided bun, slim rectangular glasses,
           deep indigo-slate high-collar coat with ivory trim & brass badge.
  - rexx : Rexx (rival/containment agent), broad heavy-shouldered angular build,
           olive-tan skin, ash-blond buzz cut, optional glowing amber tactical visor,
           steel-olive containment jumpsuit with hazard-yellow strap & wrist cuff.

Coordinate system: feet at (0, 0), crown of Kai at y = -100 (scaled by height_px / 100).
Usage to regenerate locked reference sheet:
    python cast.py --sheet ../references/character_sheet.png
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import skia

# ------------------------------------------------------------------ colors
INK = "#141821"
WHITE = "#F8FAFC"


def hx(h: str, a: int = 255) -> int:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(a))))


def fp(color: str, a: int = 255) -> skia.Paint:
    return skia.Paint(AntiAlias=True, Color=hx(color, a))


def sp(color: str, w: float, a: int = 255) -> skia.Paint:
    p = skia.Paint(AntiAlias=True, Color=hx(color, a))
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(max(0.4, w))
    p.setStrokeCap(skia.Paint.kRound_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _lerp(a: float, b: float, k: float) -> float:
    return a + (b - a) * k


def _back(u: float, k: float = 1.65) -> float:
    u = _clamp01(u) - 1.0
    return 1.0 + (k + 1.0) * (u ** 3) + k * (u ** 2)


# ------------------------------------------------------------------ cast spec
@dataclass(frozen=True)
class CastSpec:
    id: str
    name: str
    role: str
    scale: float          # relative height vs Kai (1.0)
    skin: str
    skin_d: str
    hair: str
    hair_accent: str
    suit: str
    suit_d: str
    panel: str
    accent: str
    boot: str
    head_rx: float        # unit half-width
    head_ry: float        # unit half-height
    torso_w: float        # unit shoulder width
    style: str            # "kai" | "mira" | "rexx"


CAST: Dict[str, CastSpec] = {
    "kai": CastSpec(
        id="kai", name="KAI", role="HERO / YOU", scale=1.0,
        skin="#EBF0F5", skin_d="#A9B8CF",
        hair="#1B2436", hair_accent="#2E3C56",
        suit="#2B3240", suit_d="#1B202B",
        panel="#5D6673", accent="#38BDF8", boot="#161A23",
        head_rx=13.2, head_ry=14.6, torso_w=27.0, style="kai",
    ),
    "mira": CastSpec(
        id="mira", name="DR. MIRA VEX", role="MENTOR / SCIENTIST", scale=1.20,
        skin="#8C5A3C", skin_d="#633D26",
        hair="#221B1D", hair_accent="#9AA5B4",
        suit="#1F2A44", suit_d="#131B2E",
        panel="#E5E9F0", accent="#D4A94E", boot="#151922",
        head_rx=8.6, head_ry=10.6, torso_w=24.0, style="mira",
    ),
    "rexx": CastSpec(
        id="rexx", name="REXX", role="CONTAINMENT / RIVAL", scale=1.28,
        skin="#C49B74", skin_d="#96704D",
        hair="#C7BCA8", hair_accent="#9E9380",
        suit="#4E5550", suit_d="#333835",
        panel="#2B3030", accent="#EAB308", boot="#181C20",
        head_rx=9.4, head_ry=11.0, torso_w=34.0, style="rexx",
    ),
}

# Tier LED colors for Kai's collar ring + chest core
TIER_COLORS = {
    "cyan": "#38BDF8",
    "amber": "#F5A623",
    "red": "#EF4444",
    "gold": "#FFF3B0",
}

# ------------------------------------------------------------------ arm & pose library
# Left arm coords relative to left shoulder (side=-1). Positive dx moves inward across chest;
# negative dx moves outward away from body. Right arm mirrors automatically.
# (elbow_dx, elbow_dy, hand_dx, hand_dy) in unit space
ARMS = {
    "down":    (-3.2, 14.0, -4.5, 28.5),
    "hips":    (-9.5, 13.0, -1.5, 21.5),
    "explain": (-10.5, 10.0, -15.5, 0.5),
    "present": (-12.0, 5.5, -22.5, -2.5),
    "point":   (-13.5, 1.5, -27.5, -1.0),
    "ready":   (-9.5, 9.5, -14.5, -3.5),
    "punch":   (-11.5, 1.0, -29.5, -2.5),
    "recoil":  (-10.5, 5.0, -17.5, -9.5),
    "brace":   (-9.5, 4.5, 1.5, -9.5),
    "cross":   (-3.5, 10.5, 13.5, 9.5),
    "shrug":   (-10.5, 11.5, -16.5, 2.0),
    "hold":    (-6.5, 12.0, 4.5, 10.5),
    "head":    (-12.5, 0.5, -3.5, -16.5),
    "fall":    (-12.5, -4.5, -19.5, -16.5),
    "tablet":  (-6.5, 11.5, 5.5, 8.5),
}

POSES = {
    "idle":         ("down", "down"),
    "explain":      ("explain", "down"),
    "present":      ("down", "present"),
    "point":        ("down", "point"),
    "shrug":        ("shrug", "shrug"),
    "hips":         ("hips", "hips"),
    "arms_crossed": ("cross", "cross"),
    "ready":        ("ready", "brace"),
    "punch":        ("recoil", "punch"),
    "recoil":       ("recoil", "recoil"),
    "brace":        ("brace", "brace"),
    "fall":         ("fall", "fall"),
    "hold":         ("hold", "hold"),
    "head_clutch":  ("head", "head"),
    "tablet":       ("tablet", "hold"),
}

# (eyes, mouth, brow_lift, brow_tilt, extras)
EMOTIONS = {
    "neutral":   ("oval",   "flat",   0.0,  0.0, {}),
    "calm":      ("half",   "flat",  -0.1,  0.0, {}),
    "stoic":     ("half",   "flat",  -0.25, 0.2, {}),
    "confident": ("half",   "smirk",  0.35, 0.1, {}),
    "smug":      ("half",   "smirk",  0.6,  0.25, {}),
    "focused":   ("narrow", "flat",  -0.2,  0.55, {}),
    "angry":     ("narrow", "grit",  -0.25, 0.95, {}),
    "shocked":   ("wide",   "o",      1.0,  0.0, {"sweat": True}),
    "alarmed":   ("wide",   "open",   0.95, -0.5, {"sweat": True}),
    "worried":   ("oval",   "flat",   0.65, -0.75, {"sweat": True}),
    "tired":     ("half",   "flat",  -0.35, -0.45, {"bags": True}),
    "awe":       ("wide",   "o",      0.7,  -0.15, {"glint": True}),
    "closed":    ("closed", "flat",  -0.1,  0.0, {}),
}


_SEEN_WARNINGS: set = set()


def _warn_once(kind: str, value: str, valid: list):
    """Surface unknown pose/emotion names once instead of silently using idle.

    A typo in episode.json otherwise renders as a dead-pose frame with no
    indication anything went wrong.
    """
    key = (kind, value)
    if key in _SEEN_WARNINGS:
        return
    _SEEN_WARNINGS.add(key)
    print(
        "WARNING: unknown %s %r in episode.json -> falling back to default. Valid: %s"
        % (kind, value, ", ".join(valid)),
        file=sys.stderr,
        flush=True,
    )


def blink_at(t: float, seed: str = "kai") -> bool:
    s = sum(ord(ch) for ch in seed)
    period = 2.7 + (s % 7) * 0.22
    phase = (s % 13) * 0.19
    return ((t + phase) % period) < 0.11


def breathe(t: float, seed: str = "kai") -> float:
    s = sum(ord(ch) for ch in seed)
    return 0.65 * math.sin(t * (1.75 + (s % 5) * 0.12) + s * 0.3)


def _blend_arm(a_name: str, b_name: str, k: float) -> Tuple[float, float, float, float]:
    ea = ARMS.get(a_name, ARMS["down"])
    eb = ARMS.get(b_name, ARMS["down"])
    e = _back(k, 1.5)
    return tuple(_lerp(ea[i], eb[i], e) for i in range(4))  # type: ignore[return-value]


def _draw_shape(c: skia.Canvas, path: skia.Path, fill_hex: str, sw: float, ink_hex: str = INK):
    c.drawPath(path, fp(fill_hex))
    if sw > 0:
        c.drawPath(path, sp(ink_hex, sw))


def _draw_limb(c: skia.Canvas, x0: float, y0: float, x1: float, y1: float, x2: float, y2: float,
               thickness: float, fill_hex: str, sw: float):
    """Draw a smooth inked capsule limb (base ink outline + inner fill stroke)."""
    p = skia.Path()
    p.moveTo(x0, y0)
    p.quadTo(x1, y1, x2, y2)
    c.drawPath(p, sp(INK, thickness + sw * 1.9))
    c.drawPath(p, sp(fill_hex, thickness))


def _draw_glow_dot(c: skia.Canvas, x: float, y: float, r: float, color_hex: str):
    for m, a in [(2.8, 30), (1.8, 65)]:
        c.drawCircle(x, y, r * m, fp(color_hex, a))
    c.drawCircle(x, y, r, fp(color_hex, 255))
    c.drawCircle(x, y, r * 0.45, fp("#FFFFFF", 220))


def _draw_kai_hair(c: skia.Canvas, rx: float, ry: float, spec: CastSpec, face: float, sw: float):
    """Signature twin swept-back angled charcoal-navy bangs (NO swirl tuft!)."""
    fx = face * 2.2
    hp = skia.Path()
    hp.moveTo(-rx * 0.35 + fx, -ry * 0.94)
    hp.cubicTo(rx * 0.15 + fx, -ry * 1.18, rx * 0.92 + fx, -ry * 1.05, rx * 1.24 + fx, -ry * 0.56)
    hp.lineTo(rx * 0.86 + fx, -ry * 0.50)
    hp.lineTo(rx * 1.18 + fx, -ry * 0.18)
    hp.cubicTo(rx * 0.72 + fx, -ry * 0.36, rx * 0.38 + fx, -ry * 0.62, -rx * 0.08 + fx, -ry * 0.72)
    hp.cubicTo(-rx * 0.48 + fx, -ry * 0.66, -rx * 0.72 + fx, -ry * 0.58, -rx * 0.85 + fx, -ry * 0.60)
    hp.cubicTo(-rx * 0.62 + fx, -ry * 0.86, -rx * 0.42 + fx, -ry * 0.90, -rx * 0.35 + fx, -ry * 0.94)
    hp.close()
    _draw_shape(c, hp, spec.hair, sw * 0.9)
    # crisp highlight ridge
    hl = skia.Path()
    hl.moveTo(-rx * 0.05 + fx, -ry * 0.92)
    hl.quadTo(rx * 0.52 + fx, -ry * 0.96, rx * 0.92 + fx, -ry * 0.62)
    c.drawPath(hl, sp(spec.hair_accent, sw * 0.65, 210))


def _draw_mira_hair(c: skia.Canvas, rx: float, ry: float, spec: CastSpec, face: float, sw: float, behind: bool):
    if behind:
        # braided bun behind crown
        bun = skia.Path()
        bun.addCircle(-face * 2.0, -ry * 1.08, rx * 0.58)
        _draw_shape(c, bun, spec.hair, sw * 0.85)
        c.drawArc(skia.Rect(-face * 2.0 - rx * 0.42, -ry * 1.08 - rx * 0.42,
                            -face * 2.0 + rx * 0.42, -ry * 1.08 + rx * 0.42),
                  -140, 120, False, sp(spec.hair_accent, sw * 0.7))
        return
    hp = skia.Path()
    hp.moveTo(-rx * 1.06, -ry * 0.1)
    hp.cubicTo(-rx * 1.15, -ry * 0.98, -rx * 0.45, -ry * 1.18, 0.0, -ry * 1.14)
    hp.cubicTo(rx * 0.65, -ry * 1.16, rx * 1.14, -ry * 0.92, rx * 1.06, -ry * 0.08)
    hp.lineTo(rx * 0.88, -ry * 0.36)
    hp.cubicTo(rx * 0.35 + face * 2.0, -ry * 0.68, -rx * 0.25 + face * 2.0, -ry * 0.52, -rx * 0.88, -ry * 0.34)
    hp.close()
    _draw_shape(c, hp, spec.hair, sw * 0.85)
    # silver streak
    st = skia.Path()
    st.moveTo(rx * 0.12 + face * 1.5, -ry * 1.08)
    st.quadTo(rx * 0.55 + face * 1.5, -ry * 0.78, rx * 0.78 + face * 1.5, -ry * 0.44)
    c.drawPath(st, sp(spec.hair_accent, sw * 0.78))


def _draw_rexx_hair(c: skia.Canvas, rx: float, ry: float, spec: CastSpec, face: float, sw: float):
    hp = skia.Path()
    hp.moveTo(-rx * 0.98, -ry * 0.28)
    hp.lineTo(-rx * 0.92, -ry * 0.86)
    hp.quadTo(0.0, -ry * 1.16, rx * 0.92, -ry * 0.86)
    hp.lineTo(rx * 0.98, -ry * 0.28)
    hp.lineTo(rx * 0.78, -ry * 0.58)
    hp.lineTo(-rx * 0.78, -ry * 0.58)
    hp.close()
    _draw_shape(c, hp, spec.hair, sw * 0.8)
    c.drawLine(-rx * 0.65, -ry * 0.78, rx * 0.65, -ry * 0.78, sp(spec.hair_accent, sw * 0.55, 190))


def _draw_face(c: skia.Canvas, rx: float, ry: float, spec: CastSpec,
               face: float, eyes: str, mouth: str, brow_lift: float, brow_tilt: float,
               extras: dict, sw: float, visor: bool = False):
    fx = face * rx * 0.36
    ey = -ry * 0.04 if spec.style == "kai" else -ry * 0.06
    ex_off = rx * (0.40 if spec.style == "kai" else 0.38)

    # Eyes
    for side in (-1, 1):
        ex = fx + side * ex_off
        far = (face > 0 and side > 0) or (face < 0 and side < 0)
        sq = (1.0 - 0.28 * abs(face)) if far else 1.0
        ew = rx * (0.145 if spec.style == "kai" else 0.125) * sq
        eh = ry * (0.185 if spec.style == "kai" else 0.125)

        if eyes == "closed":
            ep = skia.Path()
            ep.moveTo(ex - ew * 1.25, ey + 0.4)
            ep.quadTo(ex, ey + eh * 0.55, ex + ew * 1.25, ey + 0.4)
            c.drawPath(ep, sp(INK, sw * 0.85))
        elif eyes == "wide":
            # white sclera + crisp small pupil
            oval_r = skia.Rect.MakeXYWH(ex - ew * 1.45, ey - eh * 1.25, ew * 2.9, eh * 2.5)
            c.drawOval(oval_r, fp(WHITE))
            c.drawOval(oval_r, sp(INK, sw * 0.65))
            c.drawOval(skia.Rect.MakeXYWH(ex - ew * 0.55, ey - eh * 0.55, ew * 1.1, eh * 1.1), fp(INK))
            c.drawCircle(ex + ew * 0.25, ey - eh * 0.25, max(0.35, ew * 0.28), fp(WHITE))
        elif eyes == "half":
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(ex - ew * 1.6, ey - eh * 0.18, ew * 3.2, eh * 1.8))
            c.drawOval(skia.Rect.MakeXYWH(ex - ew, ey - eh * 0.88, ew * 2.0, eh * 1.76), fp(INK))
            c.drawCircle(ex + ew * 0.3, ey + eh * 0.12, max(0.3, ew * 0.24), fp(WHITE, 230))
            c.restore()
            c.drawLine(ex - ew * 1.35, ey - eh * 0.18, ex + ew * 1.35, ey - eh * 0.18, sp(INK, sw * 0.82))
        elif eyes == "narrow":
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - ew * 1.15, ey - eh * 0.42, ew * 2.3, eh * 0.84), 0.7, 0.7), fp(INK))
            c.drawCircle(ex + ew * 0.25, ey - eh * 0.12, max(0.28, ew * 0.22), fp(WHITE, 210))
        else:  # oval
            c.drawOval(skia.Rect.MakeXYWH(ex - ew, ey - eh * 0.92, ew * 2.0, eh * 1.84), fp(INK))
            c.drawCircle(ex + ew * 0.30, ey - eh * 0.35, max(0.32, ew * 0.28), fp(WHITE, 240))

        # Tired eye bags
        if extras.get("bags"):
            bp = skia.Path()
            bp.moveTo(ex - ew * 0.95, ey + eh * 1.12)
            bp.quadTo(ex, ey + eh * 1.48, ex + ew * 0.95, ey + eh * 1.12)
            c.drawPath(bp, sp(spec.skin_d, sw * 0.45, 220))

        # Bold horizontal brows
        by = ey - eh * (1.58 if spec.style == "kai" else 1.88) - brow_lift * 1.6
        dy_in = brow_tilt * 1.55
        if side < 0:
            c.drawLine(ex - ew * 1.35, by - dy_in * 0.5, ex + ew * 1.25, by + dy_in * 0.8, sp(INK, sw * (0.95 if spec.style == "kai" else 0.78)))
        else:
            c.drawLine(ex - ew * 1.25, by + dy_in * 0.8, ex + ew * 1.35, by - dy_in * 0.5, sp(INK, sw * (0.95 if spec.style == "kai" else 0.78)))

    # Subtle angular nose line ONLY for realistic supporting cast (Mira & Rexx)
    if spec.style != "kai":
        nx = fx + (0.6 if face >= 0 else -0.6)
        c.drawLine(nx, ey + ry * 0.14, nx - (0.5 if face >= 0 else -0.5), ey + ry * 0.34, sp(spec.skin_d, sw * 0.52, 220))

    # Mira's slim rectangular glasses (centered directly on pupils)
    if spec.style == "mira":
        for side in (-1, 1):
            ex = fx + side * ex_off
            gr = skia.Rect.MakeXYWH(ex - rx * 0.28, ey - ry * 0.14, rx * 0.56, ry * 0.30)
            c.drawRect(gr, fp("#D8ECFF", 42))
            c.drawRect(gr, sp("#1A202E", sw * 0.58))
            c.drawLine(gr.left() + 0.6, gr.top() + 0.4, gr.left() + 1.5, gr.bottom() - 0.4, sp("#FFFFFF", sw * 0.34, 175))
        c.drawLine(fx - rx * 0.10, ey + ry * 0.01, fx + rx * 0.10, ey + ry * 0.01, sp("#1A202E", sw * 0.52))

    # Rexx's optional glowing amber tactical half-visor
    if spec.style == "rexx" and visor:
        vr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx - rx * 0.88, ey - ry * 0.22, rx * 1.76, ry * 0.42), 0.8, 0.8)
        c.drawRRect(vr, fp("#F5A623", 195))
        c.drawRRect(vr, fp("#FFF3B0", 85))
        c.drawRRect(vr, sp(INK, sw * 0.72))
        c.drawLine(fx - rx * 0.55, ey - ry * 0.12, fx - rx * 0.12, ey - ry * 0.12, sp("#FFFFFF", sw * 0.45, 220))

    # Mouth (lip-sync aware)
    mx = fx
    my = ry * (0.44 if spec.style == "kai" else 0.54)
    if mouth == "flat":
        c.drawLine(mx - rx * 0.22, my, mx + rx * 0.22, my, sp(INK, sw * 0.78))
    elif mouth == "smirk":
        d = 1.0 if face >= 0 else -1.0
        mp = skia.Path()
        mp.moveTo(mx - rx * 0.2 * d, my + 0.3)
        mp.quadTo(mx + rx * 0.08 * d, my + 0.9, mx + rx * 0.28 * d, my - 0.8)
        c.drawPath(mp, sp(INK, sw * 0.78))
    elif mouth == "o":
        mr = skia.Rect.MakeXYWH(mx - rx * 0.14, my - ry * 0.12, rx * 0.28, ry * 0.24)
        c.drawOval(mr, fp("#3B141A"))
        c.drawOval(mr, sp(INK, sw * 0.68))
    elif mouth == "mid":
        mr = skia.Rect.MakeXYWH(mx - rx * 0.22, my - ry * 0.07, rx * 0.44, ry * 0.15)
        c.drawOval(mr, fp("#3B141A"))
        c.drawOval(mr, sp(INK, sw * 0.68))
    elif mouth == "open":
        mp = skia.Path()
        mp.moveTo(mx - rx * 0.28, my - ry * 0.08)
        mp.lineTo(mx + rx * 0.28, my - ry * 0.08)
        mp.cubicTo(mx + rx * 0.26, my + ry * 0.24, mx - rx * 0.26, my + ry * 0.24, mx - rx * 0.28, my - ry * 0.08)
        mp.close()
        c.drawPath(mp, fp("#4A161E"))
        c.save()
        c.clipPath(mp, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(mx - rx * 0.3, my - ry * 0.1, rx * 0.6, ry * 0.09), fp("#F1F5F9"))
        c.drawOval(skia.Rect.MakeXYWH(mx - rx * 0.15, my + ry * 0.07, rx * 0.3, ry * 0.18), fp("#D45E6A"))
        c.restore()
        c.drawPath(mp, sp(INK, sw * 0.72))
    elif mouth == "grit":
        gr = skia.Rect.MakeXYWH(mx - rx * 0.26, my - ry * 0.07, rx * 0.52, ry * 0.15)
        c.drawRect(gr, fp("#F1F5F9"))
        c.drawRect(gr, sp(INK, sw * 0.7))
        c.drawLine(gr.left(), my, gr.right(), my, sp(INK, sw * 0.42))

    # Sweat drop
    if extras.get("sweat"):
        sx = (-1.0 if face > 0 else 1.0) * rx * 0.76
        sy = -ry * 0.36
        dr = skia.Path()
        dr.moveTo(sx, sy - 2.1)
        dr.cubicTo(sx + 1.5, sy - 0.1, sx + 1.4, sy + 1.5, sx, sy + 1.5)
        dr.cubicTo(sx - 1.4, sy + 1.5, sx - 1.5, sy - 0.1, sx, sy - 2.1)
        dr.close()
        _draw_shape(c, dr, "#93C5FD", sw * 0.55)


def draw_character(
    c: skia.Canvas,
    char_id: str,
    x: float,
    feet_y: float,
    height_px: float,
    t: float = 0.0,
    pose: str = "idle",
    prev_pose: Optional[str] = None,
    pose_blend: float = 1.0,
    emotion: str = "neutral",
    mouth_override: Optional[str] = None,
    face: float = 0.0,
    light_dir: float = -1.0,
    rim_color: Optional[str] = None,
    tier_color: str = "#38BDF8",
    visor: bool = False,
    walking: bool = False,
    walk_phase: float = 0.0,
    shadow: bool = True,
    blink_enabled: bool = True,
    tilt_deg: float = 0.0,
):
    """Draw a locked character scaled so feet rest cleanly at (x, feet_y)."""
    spec = CAST.get(char_id, CAST["kai"])
    s = (height_px / 100.0) * spec.scale
    sw = max(0.85, 3.0 / max(height_px / 100.0 * 3.0, 1.0))
    sw = 1.05  # crisp ~3px at 300px tall hero height

    bob = breathe(t, char_id)
    if walking:
        bob = abs(math.sin(walk_phase)) * 2.2
        tilt_deg += math.sin(walk_phase) * 2.4

    if pose not in POSES:
        _warn_once("pose", pose, sorted(POSES))
    if emotion not in EMOTIONS:
        _warn_once("emotion", emotion, sorted(EMOTIONS))
    eyes, mouth, brow_lift, brow_tilt, extras = EMOTIONS.get(emotion, EMOTIONS["neutral"])
    if mouth_override:
        mouth = mouth_override
    if blink_enabled and eyes not in ("closed", "wide") and blink_at(t, char_id):
        eyes = "closed"

    p_to = POSES.get(pose, POSES["idle"])
    p_from = POSES.get(prev_pose, p_to) if prev_pose else p_to
    arm_l = _blend_arm(p_from[0], p_to[0], pose_blend) if pose_blend < 1.0 else ARMS[p_to[0]]
    arm_r = _blend_arm(p_from[1], p_to[1], pose_blend) if pose_blend < 1.0 else ARMS[p_to[1]]

    c.save()
    c.translate(x, feet_y)
    c.scale(s, s)

    # Contact ground shadow
    if shadow:
        c.drawOval(skia.Rect.MakeXYWH(-spec.torso_w * 0.72, -2.5, spec.torso_w * 1.44, 5.8), fp("#05070D", 105))

    # Legs + boots
    stride = math.sin(walk_phase) * 9.0 if walking else 0.0
    lift_l = max(0.0, math.cos(walk_phase)) * 4.5 if walking else 0.0
    lift_r = max(0.0, -math.cos(walk_phase)) * 4.5 if walking else 0.0
    leg_w = 8.4 if spec.style == "rexx" else (6.6 if spec.style == "kai" else 5.8)
    hip_y = -38.0 - bob * 0.35
    for side, st, lf in ((-1, stride, lift_l), (1, -stride, lift_r)):
        hx0 = side * (spec.torso_w * 0.24)
        fx0 = hx0 + st * 0.9
        fy0 = -3.0 - lf
        leg_col = spec.suit if spec.style != "mira" else "#181C26"
        _draw_limb(c, hx0, hip_y, (hx0 + fx0) * 0.5 + side * 0.8, (hip_y + fy0) * 0.5, fx0, fy0, leg_w, leg_col, sw * 0.82)
        # Boot
        boot = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx0 - leg_w * 0.62, fy0 - 1.5, leg_w * 1.55, 5.0), 1.8, 1.8)
        c.drawRRect(boot, fp(spec.boot))
        c.drawRRect(boot, sp(INK, sw * 0.78))

    # Torso transform (breathing + tilt)
    c.translate(0.0, -bob)
    c.rotate(tilt_deg)
    tw = spec.torso_w
    sh_y = -69.5 if spec.style == "kai" else -73.0
    waist_y = -36.0 if spec.style != "mira" else -38.0

    # Back arm (depending on face turn)
    arm_order = [(-1, arm_l), (1, arm_r)] if face >= 0 else [(1, arm_r), (-1, arm_l)]

    def draw_arm(side: int, spec_a: Tuple[float, float, float, float]):
        sx0 = side * (tw * 0.48)
        sy0 = sh_y + 4.5
        m = 1.0 if side < 0 else -1.0
        ex0 = sx0 + spec_a[0] * m
        ey0 = sy0 + spec_a[1]
        hx0 = sx0 + spec_a[2] * m
        hy0 = sy0 + spec_a[3]
        thick = 7.4 if spec.style == "rexx" else (5.8 if spec.style == "kai" else 5.0)
        _draw_limb(c, sx0, sy0, ex0, ey0, hx0, hy0, thick, spec.suit, sw * 0.82)
        # Hazard wrist cuff on Rexx
        if spec.style == "rexx":
            c.drawCircle(hx0, hy0 - 0.6, thick * 0.58, fp(spec.accent))
            c.drawCircle(hx0, hy0 - 0.6, thick * 0.58, sp(INK, sw * 0.5))
        # Hand
        c.drawCircle(hx0, hy0, thick * 0.52, fp(spec.skin))
        c.drawCircle(hx0, hy0, thick * 0.52, sp(INK, sw * 0.65))

    draw_arm(*arm_order[0])

    # Torso silhouette
    torso = skia.Path()
    if spec.style == "kai":
        torso.moveTo(-tw * 0.50, sh_y + 2.0)
        torso.quadTo(0.0, sh_y - 3.5, tw * 0.50, sh_y + 2.0)
        torso.lineTo(tw * 0.41, waist_y)
        torso.quadTo(0.0, waist_y + 3.2, -tw * 0.41, waist_y)
        torso.close()
    elif spec.style == "mira":
        # Tailored long lab coat flaring subtly at hem
        torso.moveTo(-tw * 0.48, sh_y + 2.0)
        torso.lineTo(tw * 0.48, sh_y + 2.0)
        torso.lineTo(tw * 0.56, waist_y + 18.0)
        torso.quadTo(0.0, waist_y + 21.0, -tw * 0.56, waist_y + 18.0)
        torso.close()
    else:  # rexx boxy armored silhouette
        torso.moveTo(-tw * 0.52, sh_y + 1.5)
        torso.lineTo(tw * 0.52, sh_y + 1.5)
        torso.lineTo(tw * 0.39, waist_y + 2.0)
        torso.lineTo(-tw * 0.39, waist_y + 2.0)
        torso.close()

    c.drawPath(torso, fp(spec.suit))
    c.save()
    c.clipPath(torso, doAntiAlias=True)
    # Hard 2-tone cel shadow on off-light side
    sh_path = skia.Path(torso)
    sh_path.offset(light_dir * tw * 0.28, -2.0)
    c.drawPath(skia.Op(torso, sh_path, skia.PathOp.kDifference_PathOp), fp(spec.suit_d))
    # Rim highlight on key-light edge
    if rim_color:
        rm_path = skia.Path(torso)
        rm_path.offset(-light_dir * 2.2, 0.5)
        c.drawPath(skia.Op(torso, rm_path, skia.PathOp.kDifference_PathOp), fp(rim_color, 190))

    # Outfit details
    if spec.style == "kai":
        # Steel-olive shoulder panels
        for sx in (-1, 1):
            sp_p = skia.Path()
            sp_p.moveTo(sx * tw * 0.14, sh_y - 2.0)
            sp_p.lineTo(sx * tw * 0.58, sh_y)
            sp_p.lineTo(sx * tw * 0.50, sh_y + 11.5)
            sp_p.lineTo(sx * tw * 0.19, sh_y + 7.0)
            sp_p.close()
            _draw_shape(c, sp_p, spec.panel, sw * 0.65)
        # Diagonal chest harness strap
        strap = skia.Path()
        strap.moveTo(-tw * 0.36, sh_y)
        strap.lineTo(-tw * 0.14, sh_y)
        strap.lineTo(tw * 0.44, waist_y)
        strap.lineTo(tw * 0.24, waist_y)
        strap.close()
        _draw_shape(c, strap, "#3D4656", sw * 0.55)
        # Glowing chest core LED (tier-reactive!)
        led_c = tier_color or spec.accent
        _draw_glow_dot(c, tw * 0.03, sh_y + 13.0, 2.0, led_c)
    elif spec.style == "mira":
        # Ivory high collar V + brass center seam & badge
        v = skia.Path()
        v.moveTo(-tw * 0.22, sh_y - 1.0)
        v.lineTo(0.0, sh_y + 15.0)
        v.lineTo(tw * 0.22, sh_y - 1.0)
        v.close()
        _draw_shape(c, v, spec.panel, sw * 0.6)
        c.drawLine(0.0, sh_y + 15.0, 0.0, waist_y + 19.0, sp(spec.accent, sw * 0.72))
        c.drawRect(skia.Rect.MakeXYWH(tw * 0.15, sh_y + 14.0, 4.4, 2.4), fp(spec.accent))
    else:  # rexx
        # Shoulder pads
        for sx in (-1, 1):
            c.drawRect(skia.Rect.MakeXYWH(sx * tw * 0.26 - (4.5 if sx < 0 else 4.5), sh_y - 1.0, 9.0, 9.0), fp(spec.panel))
            c.drawRect(skia.Rect.MakeXYWH(sx * tw * 0.26 - 4.5, sh_y - 1.0, 9.0, 9.0), sp(INK, sw * 0.55))
        # Hazard-yellow diagonal strap
        strap = skia.Path()
        strap.moveTo(-tw * 0.42, sh_y + 1.0)
        strap.lineTo(-tw * 0.24, sh_y + 1.0)
        strap.lineTo(tw * 0.36, waist_y + 1.0)
        strap.lineTo(tw * 0.18, waist_y + 1.0)
        strap.close()
        _draw_shape(c, strap, spec.accent, sw * 0.6)
        # Belt
        c.drawRect(skia.Rect.MakeXYWH(-tw * 0.42, waist_y - 4.5, tw * 0.84, 4.2), fp(spec.panel))
        c.drawRect(skia.Rect.MakeXYWH(-3.5, waist_y - 4.8, 7.0, 4.8), fp(spec.accent))

    c.restore()
    c.drawPath(torso, sp(INK, sw))

    # Front arm
    draw_arm(*arm_order[1])

    # Neck + signature Kai glowing collar ring
    nk_w = 5.4 if spec.style == "kai" else 4.6
    nk_h = 5.8
    nk = skia.Rect.MakeXYWH(-nk_w * 0.5, sh_y - nk_h + 1.5, nk_w, nk_h)
    c.drawRect(nk, fp(spec.skin))
    c.drawRect(nk, sp(INK, sw * 0.72))
    if spec.style == "kai":
        led_c = tier_color or spec.accent
        collar = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-5.6, sh_y - 1.6, 11.2, 3.0), 1.4, 1.4)
        c.drawRRect(collar, fp("#1C222E"))
        c.drawRRect(collar, sp(INK, sw * 0.55))
        c.drawLine(-4.0, sh_y - 0.1, 4.0, sh_y - 0.1, sp(led_c, sw * 1.15))
        c.drawLine(-3.0, sh_y - 0.1, 3.0, sh_y - 0.1, sp("#FFFFFF", sw * 0.4, 210))
    elif spec.style == "mira":
        collar = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-5.8, sh_y - 3.6, 11.6, 5.2), 1.2, 1.2)
        c.drawRRect(collar, fp(spec.panel))
        c.drawRRect(collar, sp(INK, sw * 0.65))

    # Head group
    head_cy = sh_y - nk_h - spec.head_ry * 0.88 + 1.5
    c.save()
    c.translate(0.0, head_cy)
    c.rotate(math.sin(t * 2.0 + len(char_id)) * 0.8)

    rx, ry = spec.head_rx, spec.head_ry
    if spec.style == "mira":
        _draw_mira_hair(c, rx, ry, spec, face, sw, behind=True)

    # Head shape (sleek oval for Kai; slightly angular jaw for Mira & Rexx)
    head = skia.Path()
    if spec.style == "kai":
        head.addOval(skia.Rect.MakeXYWH(-rx, -ry, rx * 2.0, ry * 2.0))
    elif spec.style == "mira":
        head.moveTo(-rx, -ry * 0.25)
        head.cubicTo(-rx, -ry * 1.05, rx, -ry * 1.05, rx, -ry * 0.25)
        head.cubicTo(rx * 0.96, ry * 0.55, rx * 0.46, ry * 0.92, 0.0, ry * 1.02)
        head.cubicTo(-rx * 0.46, ry * 0.92, -rx * 0.96, ry * 0.55, -rx, -ry * 0.25)
        head.close()
    else:  # rexx square jaw
        head.moveTo(-rx, -ry * 0.35)
        head.cubicTo(-rx, -ry * 1.02, rx, -ry * 1.02, rx, -ry * 0.35)
        head.lineTo(rx * 0.92, ry * 0.58)
        head.lineTo(rx * 0.42, ry * 0.98)
        head.lineTo(-rx * 0.42, ry * 0.98)
        head.lineTo(-rx * 0.92, ry * 0.58)
        head.close()

    # Subtle side ears for supporting cast
    if spec.style != "kai":
        for side in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(side * rx - 1.5, -1.5, 3.0, 4.6), fp(spec.skin))
            c.drawOval(skia.Rect.MakeXYWH(side * rx - 1.5, -1.5, 3.0, 4.6), sp(INK, sw * 0.6))

    c.drawPath(head, fp(spec.skin))
    c.save()
    c.clipPath(head, doAntiAlias=True)
    # Hard cool-tinted cel shadow crescent
    h_sh = skia.Path(head)
    h_sh.offset(light_dir * rx * 0.42, -ry * 0.22)
    c.drawPath(skia.Op(head, h_sh, skia.PathOp.kDifference_PathOp), fp(spec.skin_d))
    # Rim light on opposite edge
    if rim_color:
        h_rm = skia.Path(head)
        h_rm.offset(-light_dir * 2.0, 0.4)
        c.drawPath(skia.Op(head, h_rm, skia.PathOp.kDifference_PathOp), fp(rim_color, 215))
    c.restore()
    c.drawPath(head, sp(INK, sw))

    # Hair cap front
    if spec.style == "kai":
        _draw_kai_hair(c, rx, ry, spec, face, sw)
    elif spec.style == "mira":
        _draw_mira_hair(c, rx, ry, spec, face, sw, behind=False)
    else:
        _draw_rexx_hair(c, rx, ry, spec, face, sw)

    _draw_face(c, rx, ry, spec, face, eyes, mouth, brow_lift, brow_tilt, extras, sw, visor=visor)
    c.restore()
    c.restore()


def draw_crowd_row(c: skia.Canvas, x0: float, x1: float, base_y: float, count: int,
                   height_px: float, color: str = "#6B7C96", alpha: int = 195, seed: int = 7):
    """Cheap distant crowd silhouettes for bleachers / transport bay / street scenes."""
    rng = random.Random(seed)
    step = (x1 - x0) / max(1, count)
    for i in range(count):
        cx = x0 + (i + 0.5) * step + rng.uniform(-step * 0.14, step * 0.14)
        h = height_px * rng.uniform(0.90, 1.08)
        r = h * 0.14
        # Body block
        body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - h * 0.17, base_y - h * 0.72, h * 0.34, h * 0.72), 4, 4)
        c.drawRRect(body, fp(color, alpha))
        c.drawRRect(body, sp(INK, 1.2, int(alpha * 0.7)))
        # Head
        c.drawCircle(cx, base_y - h * 0.85, r, fp(rng.choice(["#C6A78C", "#8C5A3C", "#DFC2A8", "#6B4530"]), alpha))
        # Simple hair cap
        c.drawArc(skia.Rect.MakeXYWH(cx - r * 1.04, base_y - h * 0.85 - r * 1.06, r * 2.08, r * 1.8),
                  180, 180, True, fp(rng.choice(["#1E222B", "#4A3525", "#7B6950"]), alpha))


# ------------------------------------------------------------------ character sheet generator
def make_character_sheet(out_path: Path):
    W, H = 1920, 1080
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType))
    c = surf.getCanvas()

    # Moody dark slate drafting backdrop
    grad = skia.GradientShader.MakeLinear(
        points=[(0, 0), (0, H)],
        colors=[hx("#121826"), hx("#0B0F1A")],
    )
    gp = skia.Paint()
    gp.setShader(grad)
    c.drawRect(skia.Rect.MakeWH(W, H), gp)

    # Subtle blueprint grid
    grid_p = sp("#1F2B44", 1.0, 95)
    for gx in range(0, W + 1, 60):
        c.drawLine(gx, 0, gx, H, grid_p)
    for gy in range(0, H + 1, 60):
        c.drawLine(0, gy, W, gy, grid_p)

    tf_bold = skia.Typeface.MakeFromName("Segoe UI", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault()
    tf_mono = skia.Typeface.MakeFromName("Consolas", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault()

    # Header
    c.drawString("WHATIF-COSMIC-ESCALATION  //  LOCKED ORIGINAL CAST", 72, 74, skia.Font(tf_bold, 38), fp("#F8FAFC"))
    c.drawString("Hero contrast rule: minimalist iconic Kai vs. taller angular supporting cast.  Do NOT redesign per episode.",
                 72, 112, skia.Font(tf_mono, 18), fp("#94A3B8"))
    c.drawLine(72, 134, W - 72, 134, sp("#38BDF8", 2.5, 190))

    # Row 1: Full-body lineup on shared ground plane
    ground_y = 650
    c.drawLine(90, ground_y, 1170, ground_y, sp("#334155", 2.5))
    for i, lbl in enumerate(["0.0x", "0.5x", "1.0x", "1.2x"]):
        yy = ground_y - i * 110
        c.drawLine(90, yy, 1170, yy, sp("#1E293B", 1.2, 160))
        c.drawString(lbl, 94, yy - 6, skia.Font(tf_mono, 14), fp("#64748B"))

    lineup = [
        ("kai",  270, "idle",         "stoic",     0.2,  "#38BDF8", False, "KAI  (1.00×)", "HERO · 'YOU'"),
        ("kai",  510, "ready",        "focused",   0.35, "#F5A623", False, "KAI  (TIER 2)", "AMBER SURGE"),
        ("mira", 785, "explain",      "calm",     -0.25, "#D4A94E", False, "DR. MIRA VEX (1.20×)", "MENTOR / SCIENTIST"),
        ("rexx", 1045, "arms_crossed", "smug",     -0.30, "#EAB308", True,  "REXX  (1.28×)", "AGENT / RIVAL"),
    ]
    for cid, cx, pose, emo, fc, tier, vis, title, sub in lineup:
        draw_character(c, cid, cx, ground_y, 330, t=0.4, pose=pose, emotion=emo,
                       face=fc, light_dir=-1.0, rim_color=tier if cid == "kai" else "#FFD166",
                       tier_color=tier, visor=vis, blink_enabled=False)
        tw = skia.Font(tf_bold, 19).measureText(title)
        c.drawString(title, cx - tw / 2, ground_y + 38, skia.Font(tf_bold, 19), fp("#F8FAFC"))
        sw_ = skia.Font(tf_mono, 13).measureText(sub)
        c.drawString(sub, cx - sw_ / 2, ground_y + 58, skia.Font(tf_mono, 13), fp("#94A3B8"))

    # Right panel: Kai Expressions + Tier Collar Palette
    px, py, pw, ph = 1220, 178, 630, 540
    c.drawRoundRect(skia.Rect.MakeXYWH(px, py, pw, ph), 16, 16, fp("#0F172A", 220))
    c.drawRoundRect(skia.Rect.MakeXYWH(px, py, pw, ph), 16, 16, sp("#334155", 2.0))
    c.drawString("KAI — EXPRESSIONS & REACTIVE TIER LED", px + 28, py + 42, skia.Font(tf_bold, 20), fp("#F8FAFC"))

    expr_grid = [
        ("stoic",   "#38BDF8", "STOIC"),
        ("focused", "#F5A623", "FOCUSED"),
        ("shocked", "#EF4444", "SHOCKED"),
        ("angry",   "#EF4444", "ANGRY"),
        ("awe",     "#FFF3B0", "AWE"),
        ("tired",   "#38BDF8", "TIRED"),
    ]
    for idx, (emo, tc, lbl) in enumerate(expr_grid):
        col_i, row_i = idx % 3, idx // 3
        cx = px + 115 + col_i * 200
        cy = py + 235 + row_i * 210
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(cx - 86, cy - 165, 172, 165))
        draw_character(c, "kai", cx, cy + 160, 320, t=0.0, pose="idle", emotion=emo,
                       face=0.18, light_dir=-1.0, rim_color=tc, tier_color=tc,
                       shadow=False, blink_enabled=False)
        c.restore()
        c.drawLine(cx - 60, cy + 2, cx + 60, cy + 2, sp(tc, 2.0, 175))
        lw_ = skia.Font(tf_mono, 13).measureText(lbl)
        c.drawString(lbl, cx - lw_ / 2, cy + 22, skia.Font(tf_mono, 13), fp("#CBD5E1"))

    # Bottom strip: Color Palette + Tier escalation swatches + Pose row preview (NO overlap)
    by = 742
    c.drawRoundRect(skia.Rect.MakeXYWH(72, by, W - 144, 286), 16, 16, fp("#0F172A", 220))
    c.drawRoundRect(skia.Rect.MakeXYWH(72, by, W - 144, 286), 16, 16, sp("#334155", 2.0))
    c.drawString("POWER-TIER LED PROGRESSION  &  KEY SWATCHES", 104, by + 34, skia.Font(tf_bold, 18), fp("#F8FAFC"))

    swatches = [
        ("#EBF0F5", "KAI HEAD"),
        ("#2B3240", "KAI SUIT"),
        ("#38BDF8", "TIER 1 CYAN"),
        ("#F5A623", "TIER 2 AMBER"),
        ("#EF4444", "TIER 3 BREACH"),
        ("#FFF3B0", "TIER 4 SOLAR"),
        ("#1F2A44", "MIRA COAT"),
        ("#8C5A3C", "MIRA SKIN"),
        ("#4E5550", "REXX SUIT"),
        ("#EAB308", "HAZARD"),
        ("#141821", "INK"),
    ]
    for i, (hx_c, lbl) in enumerate(swatches):
        sx = 104 + i * 158
        sy = by + 50
        c.drawRoundRect(skia.Rect.MakeXYWH(sx, sy, 134, 44), 8, 8, fp(hx_c))
        c.drawRoundRect(skia.Rect.MakeXYWH(sx, sy, 134, 44), 8, 8, sp("#475569", 1.5))
        c.drawString(hx_c, sx, sy + 64, skia.Font(tf_mono, 14), fp("#F8FAFC"))
        c.drawString(lbl, sx, sy + 81, skia.Font(tf_mono, 11), fp("#94A3B8"))

    c.drawLine(104, by + 148, W - 104, by + 148, sp("#1E293B", 1.5))
    c.drawString("KEY ACTION POSES", 104, by + 196, skia.Font(tf_bold, 17), fp("#F8FAFC"))
    c.drawString("Unit rig · anticipation -> strike -> settle", 104, by + 220, skia.Font(tf_mono, 12), fp("#94A3B8"))
    for i, (p_name, emo, lbl) in enumerate([
        ("ready", "focused", "READY"),
        ("punch", "angry", "PUNCH"),
        ("recoil", "shocked", "RECOIL"),
        ("fall", "alarmed", "FALL"),
        ("head_clutch", "shocked", "HEAD CLUTCH"),
    ]):
        px_i = 680 + i * 240
        draw_character(c, "kai", px_i, by + 258, 102, pose=p_name, emotion=emo,
                       tier_color="#F5A623", rim_color="#F5A623", shadow=True, blink_enabled=False)
        lw_ = skia.Font(tf_mono, 12).measureText(lbl)
        c.drawString(lbl, px_i - lw_ / 2, by + 276, skia.Font(tf_mono, 12), fp("#CBD5E1"))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    snap = surf.makeImageSnapshot()
    out_path.write_bytes(bytes(snap.encodeToData(skia.kPNG, 100)))
    print(f"WROTE character sheet -> {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default="", help="Generate locked character_sheet.png at this path")
    args = ap.parse_args()
    if args.sheet:
        make_character_sheet(Path(args.sheet))
    else:
        print("Available cast:", ", ".join(CAST.keys()))
