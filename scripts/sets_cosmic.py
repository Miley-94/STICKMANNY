"""
sets_cosmic.py — Rich multi-layer illustrated environments matching the reference cinematography.

Sets:
  - containment_vault : Riveted steel blast doors, yellow-black hazard ring, diagonal warm key-light beam
  - breached_arena    : Tiered stone bleachers, diamond-lattice window shafts, jagged breach wall, rubble
  - red_alert_gantry  : Emergency lockdown bulkhead, dual red warning light cones, low floor steam, gantry timer
  - ruined_city_rain  : Dark towering indigo skyline, scattered office window lights, diagonal rain streaks, rubble
  - desert_megastructure : Vast peach-slate twilight horizon, broken orbital ring monument, flat ground shadows
  - oceanic_trench    : Deep canyon basalt walls, abyssal cyan-navy gradient, thermal floor fissures
  - orbital_limb      : Earth's curved glowing atmospheric limb, deep starfield, giant gas planet on horizon

Each set draws to an overscanned canvas (PADX, PADY) so camera push-ins and pan drifts
never expose empty edges. Pre-bakes:
  1. Base world art (static layer)
  2. Multiplicative night/shadow mask
  3. Additive glow map (lights, monitors, beacons)
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path
from typing import Dict

import skia

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from cast import fp, hx, sp, INK, WHITE


def draw_grid_decal(c: skia.Canvas, x0: float, y0: float, x1: float, y1: float, step: float, color: str, alpha: int = 70):
    p = sp(color, 1.0, alpha)
    for x in range(int(x0), int(x1) + 1, int(step)):
        c.drawLine(x, y0, x, y1, p)
    for y in range(int(y0), int(y1) + 1, int(step)):
        c.drawLine(x0, y, x1, y, p)


# ------------------------------------------------------------------ 1. Containment Vault
def set_containment_vault(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    # Wall background
    c.drawRect(skia.Rect.MakeWH(w, h), fp("#161E2E"))

    # Steel wall panel grid
    pw, ph = w / 6.0, h / 3.2
    for col in range(7):
        x = col * pw
        c.drawLine(x, 0, x, h * 0.76, sp("#0D131F", 3.0))
        c.drawLine(x + 1.5, 0, x + 1.5, h * 0.76, sp("#27354E", 1.2))
        for row in range(4):
            y = row * ph
            c.drawLine(0, y, w, y, sp("#0D131F", 2.5))
            # Corner rivets
            for dx, dy in [(-8, -8), (8, -8), (-8, 8), (8, 8)]:
                c.drawCircle(x + dx, y + dy, 2.0, fp("#0B0F17"))
                c.drawCircle(x + dx, y + dy, 1.2, fp("#3E506D"))

    # Floor plane + perspective lines
    floor_y = h * 0.74
    c.drawRect(skia.Rect.MakeXYWH(0, floor_y, w, h - floor_y), fp("#1C2638"))
    c.drawLine(0, floor_y, w, floor_y, sp(INK, 3.5))
    c.drawLine(0, floor_y + 2, w, floor_y + 2, sp("#3E5274", 1.5))
    for fx in [w * 0.12, w * 0.32, w * 0.55, w * 0.78, w * 0.94]:
        c.drawLine(fx, floor_y, fx + (fx - w * 0.5) * 0.7, h, sp("#121926", 2.0))

    # Massive circular blast door on left-center
    vx, vy = w * 0.34, floor_y - h * 0.28
    vr = min(w, h) * 0.30
    # Outer hazard ring (black & yellow teeth)
    hazard_outer = vr * 1.16
    c.drawCircle(vx, vy, hazard_outer, fp("#0E1420"))
    num_teeth = 28
    for i in range(num_teeth):
        a0 = i * (360.0 / num_teeth)
        col = "#EAB308" if i % 2 == 0 else "#181A20"
        tooth = skia.Path()
        tooth.arcTo(skia.Rect.MakeXYWH(vx - hazard_outer, vy - hazard_outer, hazard_outer * 2, hazard_outer * 2),
                    a0, 360.0 / num_teeth, True)
        tooth.arcTo(skia.Rect.MakeXYWH(vx - vr * 1.02, vy - vr * 1.02, vr * 2.04, vr * 2.04),
                    a0 + 360.0 / num_teeth, -(360.0 / num_teeth), False)
        tooth.close()
        c.drawPath(tooth, fp(col))
    c.drawCircle(vx, vy, hazard_outer, sp(INK, 3.0))
    c.drawCircle(vx, vy, vr * 1.02, sp(INK, 3.0))

    # Open doorway: dark corridor interior (never a flat white disc — a blown-out
    # portal upstages the hero and clips to pure white once bloom is applied)
    c.drawCircle(vx, vy, vr, fp("#2A3550"))
    c.drawCircle(vx, vy, vr, sp(INK, 4.0))
    # Corridor depth rings for perspective
    c.drawCircle(vx, vy, vr * 0.74, sp("#3E5274", 2.5))
    c.drawCircle(vx, vy, vr * 0.48, sp("#54688C", 2.0))
    # Warm light source deep at the end of the corridor
    c.drawCircle(vx, vy, vr * 0.24, fp("#FFD166"))
    c.drawCircle(vx, vy, vr * 0.13, fp("#FFF3B0"))

    # Heavy open circular door swung to the left
    door_cx = vx - vr * 0.72
    door_rect = skia.Rect.MakeXYWH(door_cx - vr * 0.88, vy - vr, vr * 1.0, vr * 2.0)
    c.drawOval(door_rect, fp("#243147"))
    c.drawOval(door_rect, sp(INK, 4.0))
    # Wheel spoke detail on door
    c.drawCircle(door_cx - vr * 0.38, vy, vr * 0.24, sp("#3E5274", 4.0))
    c.drawCircle(door_cx - vr * 0.38, vy, vr * 0.24, sp(INK, 2.0))
    c.drawCircle(door_cx - vr * 0.38, vy, vr * 0.08, fp("#0E1420"))

    # Wall inspection window on right
    win_r = skia.Rect.MakeXYWH(w * 0.74, h * 0.32, w * 0.18, h * 0.24)
    c.drawRoundRect(win_r, 12, 12, fp("#0B101A"))
    c.drawRoundRect(win_r, 12, 12, sp("#334460", 4.0))
    c.drawRoundRect(win_r, 12, 12, sp(INK, 2.0))
    c.drawRect(skia.Rect.MakeXYWH(win_r.left() + 8, win_r.top() + 8, win_r.width() - 16, win_r.height() - 16),
               fp("#38BDF8", 35))

    # Diagonal warm golden light beam pouring from vault doorway
    beam = skia.Path()
    beam.moveTo(vx - vr * 0.15, vy - vr * 0.2)
    beam.lineTo(vx + vr * 0.45, vy - vr * 0.4)
    beam.lineTo(w * 0.88, h)
    beam.lineTo(vx - vr * 0.4, h)
    beam.close()
    c.drawPath(beam, fp("#FFD166", 28))

    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.52, floor_y),
        "mentor_spot": (w * 0.72, floor_y),
        "lights": [
            ("cone", beam, "#FFD166", 0.55),
            ("pool", vx, vy, vr * 1.5, 0.90),
            ("oval", w * 0.54, floor_y, w * 0.35, h * 0.10, 0.65),
        ],
        "glows": [
            (win_r.centerX(), win_r.centerY(), 140, "#38BDF8", 45),
            (vx, vy, 180, "#FFD166", 85),
        ],
        "diegetic_hud": [
            {"type": "monitor", "rect": [w * 0.76, h * 0.22, 180, 52], "label": "CONTAINMENT", "val": "SECTOR 04", "color": "#38BDF8"},
        ],
    }


# ------------------------------------------------------------------ 2. Breached Arena
def set_breached_arena(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    # Dusty twilight sky visible outside breach (kept well below white so the
    # hero — not the hole — stays the highest-contrast element in frame)
    sky_grad = skia.GradientShader.MakeLinear(
        points=[(0, 0), (0, h)],
        colors=[hx("#3E3A5C"), hx("#B98F6E"), hx("#D9B693")],
    )
    skp = skia.Paint()
    skp.setShader(sky_grad)
    c.drawRect(skia.Rect.MakeWH(w, h), skp)

    # Distant exterior horizon & floating energy ring
    hy = h * 0.58
    c.drawRect(skia.Rect.MakeXYWH(0, hy, w, h - hy), fp("#C99F82"))
    # Floating golden energy ring over horizon
    ring = skia.Path()
    ring.addArc(skia.Rect.MakeXYWH(w * 0.18, h * 0.08, w * 0.64, h * 0.60), 195, 150)
    c.drawPath(ring, sp("#FFD166", 26, 80))
    c.drawPath(ring, sp("#FFF5DC", 8, 220))

    # Giant stone back wall with massive jagged breach
    wall = skia.Path()
    wall.moveTo(0, 0)
    wall.lineTo(w, 0)
    wall.lineTo(w, h * 0.76)
    wall.lineTo(0, h * 0.76)
    wall.close()

    # Cutout jagged hole
    hole = skia.Path()
    cx, cy = w * 0.52, h * 0.44
    rw, rh = w * 0.20, h * 0.32
    hole.moveTo(cx - rw * 0.85, cy + rh * 0.95)
    hole.lineTo(cx - rw * 0.95, cy + rh * 0.35)
    hole.lineTo(cx - rw * 0.75, cy - rh * 0.15)
    hole.lineTo(cx - rw * 0.88, cy - rh * 0.60)
    hole.lineTo(cx - rw * 0.35, cy - rh * 0.95)
    hole.lineTo(cx + rw * 0.15, cy - rh * 0.85)
    hole.lineTo(cx + rw * 0.65, cy - rh * 0.98)
    hole.lineTo(cx + rw * 0.92, cy - rh * 0.35)
    hole.lineTo(cx + rw * 0.70, cy + rh * 0.10)
    hole.lineTo(cx + rw * 0.88, cy + rh * 0.80)
    hole.lineTo(cx + rw * 0.20, cy + rh * 0.98)
    hole.close()

    wall_with_hole = skia.Op(wall, hole, skia.PathOp.kDifference_PathOp)
    c.drawPath(wall_with_hole, fp("#5B557C"))
    c.drawPath(wall_with_hole, sp(INK, 3.5))

    # Fractured stone blocks & cracks around hole perimeter
    rng = random.Random(42)
    for _ in range(8):
        k = rng.uniform(0.0, math.pi * 2)
        px = cx + math.cos(k) * rw * rng.uniform(0.9, 1.25)
        py = cy + math.sin(k) * rh * rng.uniform(0.9, 1.25)
        c.drawLine(px, py, px + rng.uniform(-40, 40), py + rng.uniform(-40, 40), sp(INK, 2.2))

    # Tiered bleachers on left
    for i in range(5):
        by = h * (0.24 + i * 0.09)
        c.drawLine(0, by, w * 0.32, by, sp("#453E63", 4.0))
        c.drawLine(0, by, w * 0.32, by, sp(INK, 1.8))
        # Stylized seated student silhouettes
        for sx in range(4):
            chx = w * (0.04 + sx * 0.07)
            c.drawRect(skia.Rect.MakeXYWH(chx, by - 24, 22, 24), fp("#7C8BA6", 180))
            c.drawCircle(chx + 11, by - 32, 7, fp("#9AA7BE", 180))

    # Diamond-lattice window on right casting hard beam
    win_x = w * 0.78
    c.drawRect(skia.Rect.MakeXYWH(win_x, h * 0.04, w * 0.18, h * 0.28), fp("#FCE8C8"))
    c.drawRect(skia.Rect.MakeXYWH(win_x, h * 0.04, w * 0.18, h * 0.28), sp(INK, 3.0))
    # Lattice
    for i in range(5):
        c.drawLine(win_x + i * 36, h * 0.04, win_x + i * 36 + 60, h * 0.32, sp("#6B5E4F", 1.5))
        c.drawLine(win_x + i * 36 + 60, h * 0.04, win_x + i * 36, h * 0.32, sp("#6B5E4F", 1.5))

    # Ground arena floor + rubble pile beneath breach
    floor_y = h * 0.76
    c.drawRect(skia.Rect.MakeXYWH(0, floor_y, w, h - floor_y), fp("#6E658E"))
    c.drawLine(0, floor_y, w, floor_y, sp(INK, 3.5))

    # Concrete & masonry rubble blocks scattered under breach
    for _ in range(18):
        bx = cx + rng.uniform(-rw * 0.9, rw * 0.9)
        by = floor_y - rng.uniform(0, 36)
        bw = rng.uniform(18, 52)
        bh = rng.uniform(14, 34)
        c.save()
        c.translate(bx, by)
        c.rotate(rng.uniform(-30, 30))
        c.drawRect(skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh), fp("#4A4363"))
        c.drawRect(skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh), sp(INK, 2.0))
        c.restore()

    return {
        "floor_y": floor_y,
        "hero_spot": (cx, floor_y),
        "mentor_spot": (w * 0.22, floor_y),
        "lights": [
            ("pool", cx, cy, rw * 2.2, 0.78),
            ("oval", cx, floor_y, w * 0.4, h * 0.12, 0.7),
        ],
        "glows": [
            (cx, cy, 200, "#FFD166", 42),
        ],
        "diegetic_hud": [
            {"type": "clock", "rect": [w * 0.06, h * 0.08, 160, 44], "label": "CHRONO", "val": "14:02:18", "color": "#FFD166"},
        ],
    }


# ------------------------------------------------------------------ 3. Red Alert Gantry
def set_red_alert_gantry(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    # Deep burgundy-crimson bulkhead
    c.drawRect(skia.Rect.MakeWH(w, h), fp("#1A0910"))

    # Industrial steel columns & gantry trusses
    for col_x in [w * 0.08, w * 0.92]:
        c.drawRect(skia.Rect.MakeXYWH(col_x - 28, 0, 56, h), fp("#2D101A"))
        c.drawRect(skia.Rect.MakeXYWH(col_x - 28, 0, 56, h), sp(INK, 3.0))
        # Cross bracing
        for step_y in range(0, int(h), 70):
            c.drawLine(col_x - 24, step_y, col_x + 24, step_y + 70, sp("#451624", 2.0))
            c.drawLine(col_x - 24, step_y + 70, col_x + 24, step_y, sp("#451624", 2.0))

    # Overhead digital gantry frame.
    # Skipped on closeups: the frame is baked into the background at y=0.14h,
    # which is exactly neck height for a full-height closeup actor, so the
    # camera push-in drops it straight across the face.
    gantry_w, gantry_h = w * 0.44, 76
    gx, gy = (w - gantry_w) / 2, h * 0.14
    if str((opt or {}).get("shot", "medium")) != "closeup":
        c.drawRect(skia.Rect.MakeXYWH(gx, gy, gantry_w, gantry_h), fp("#0B0407"))
        c.drawRect(skia.Rect.MakeXYWH(gx, gy, gantry_w, gantry_h), sp("#EF4444", 3.0))

    # Twin sweeping red alert warning light cones
    cone_l = skia.Path()
    cone_l.moveTo(w * 0.32, h * 0.30)
    cone_l.lineTo(w * 0.12, h * 0.78)
    cone_l.lineTo(w * 0.48, h * 0.78)
    cone_l.close()

    cone_r = skia.Path()
    cone_r.moveTo(w * 0.68, h * 0.30)
    cone_r.lineTo(w * 0.52, h * 0.78)
    cone_r.lineTo(w * 0.88, h * 0.78)
    cone_r.close()

    c.drawPath(cone_l, fp("#EF4444", 85))
    c.drawPath(cone_r, fp("#EF4444", 85))

    # Floor plane + reflective sheen
    floor_y = h * 0.78
    c.drawRect(skia.Rect.MakeXYWH(0, floor_y, w, h - floor_y), fp("#260E16"))
    c.drawLine(0, floor_y, w, floor_y, sp("#EF4444", 3.0))

    # Floor mist / steam puffs
    rng = random.Random(13)
    for _ in range(14):
        mx = rng.uniform(w * 0.15, w * 0.85)
        my = floor_y - rng.uniform(4, 28)
        c.drawCircle(mx, my, rng.uniform(16, 42), fp("#A5B4FC", 35))

    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.50, floor_y),
        "mentor_spot": (w * 0.78, floor_y),
        "lights": [
            ("cone", cone_l, "#EF4444", 0.85),
            ("cone", cone_r, "#EF4444", 0.85),
            ("pool", w * 0.50, floor_y, w * 0.30, 0.75),
        ],
        "glows": [
            (gx + gantry_w / 2, gy + gantry_h / 2, 160, "#EF4444", 120),
        ],
        "diegetic_hud": [
            {"type": "timer", "rect": [gx + 20, gy + 14, gantry_w - 40, gantry_h - 28], "label": "REGEN", "val": "1.0 s", "color": "#EF4444"},
        ],
    }


# ------------------------------------------------------------------ 4. Ruined City Rain
def set_ruined_city_rain(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    # Deep stormy indigo sky
    c.drawRect(skia.Rect.MakeWH(w, h), fp("#0A0F1F"))

    # Towering silhouette skyscrapers with scattered warm windows
    rng = random.Random(99)
    floor_y = h * 0.75
    bldg_x = 0
    while bldg_x < w:
        bw = rng.uniform(85, 175)
        bh = rng.uniform(h * 0.38, h * 0.68)
        top_y = floor_y - bh
        col = rng.choice(["#121A2F", "#18223C", "#0F1627"])
        c.drawRect(skia.Rect.MakeXYWH(bldg_x, top_y, bw, bh), fp(col))
        c.drawRect(skia.Rect.MakeXYWH(bldg_x, top_y, bw, bh), sp(INK, 2.5))
        # Lit windows
        cols_w = max(2, int(bw // 28))
        rows_w = max(3, int(bh // 34))
        for rw in range(rows_w):
            for cw in range(cols_w):
                if rng.random() < 0.22:
                    wx = bldg_x + 10 + cw * 24
                    wy = top_y + 14 + rw * 30
                    c.drawRect(skia.Rect.MakeXYWH(wx, wy, 13, 16), fp("#FDE047", 195))
        bldg_x += bw + rng.uniform(4, 16)

    # Broken ground slab & crater fissure
    c.drawRect(skia.Rect.MakeXYWH(0, floor_y, w, h - floor_y), fp("#151C2C"))
    c.drawLine(0, floor_y, w, floor_y, sp(INK, 3.5))

    # Shattered concrete slabs in foreground
    for _ in range(12):
        sx = rng.uniform(w * 0.1, w * 0.9)
        sw_ = rng.uniform(40, 110)
        sh_ = rng.uniform(18, 44)
        sy = floor_y - rng.uniform(0, 18)
        c.drawRect(skia.Rect.MakeXYWH(sx, sy, sw_, sh_), fp("#222D42"))
        c.drawRect(skia.Rect.MakeXYWH(sx, sy, sw_, sh_), sp(INK, 2.0))
        # Twisted rebar lines
        if rng.random() < 0.4:
            c.drawLine(sx + sw_, sy + sh_ / 2, sx + sw_ + 24, sy - 18, sp("#334155", 2.2))

    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.38, floor_y),
        "mentor_spot": (w * 0.68, floor_y),
        "lights": [
            ("oval", w * 0.50, floor_y, w * 0.45, h * 0.12, 0.70),
        ],
        "glows": [
            (w * 0.60, floor_y - 80, 180, "#F5A623", 55),
        ],
        "fx": ["rain"],
        "diegetic_hud": [],
    }


# ------------------------------------------------------------------ 5. Desert Megastructure
def set_desert_megastructure(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    # Twilight gradient (slate to dusty peach)
    sky_grad = skia.GradientShader.MakeLinear(
        points=[(0, 0), (0, h * 0.70)],
        colors=[hx("#3E425E"), hx("#8D7286"), hx("#F0CBB0")],
    )
    p = skia.Paint()
    p.setShader(sky_grad)
    c.drawRect(skia.Rect.MakeWH(w, h), p)

    # Colossal broken orbital ring arc on horizon
    ring = skia.Path()
    ring.addArc(skia.Rect.MakeXYWH(-w * 0.2, -h * 0.1, w * 1.4, h * 1.3), 200, 140)
    c.drawPath(ring, sp("#2D2B3D", 28))
    c.drawPath(ring, sp(INK, 3.5))

    # Distant megastructure towers on the horizon (breaks up the empty gradient)
    for tx, tw_, th_ in [(0.06, 0.05, 0.30), (0.13, 0.035, 0.20), (0.78, 0.06, 0.34),
                         (0.87, 0.04, 0.24), (0.44, 0.03, 0.16)]:
        x0 = w * tx
        top = h * (0.72 - th_)
        c.drawRect(skia.Rect.MakeXYWH(x0, top, w * tw_, h * 0.72 - top), fp("#3A3752"))
        c.drawRect(skia.Rect.MakeXYWH(x0, top, w * tw_, h * 0.72 - top), sp(INK, 2.5))
        # lit window strips
        for wy in range(int(top) + 14, int(h * 0.72) - 10, 26):
            c.drawRect(skia.Rect.MakeXYWH(x0 + 5, wy, w * tw_ - 10, 7), fp("#F0CBB0", 120))

    # Desert ground plane
    floor_y = h * 0.72
    c.drawRect(skia.Rect.MakeXYWH(0, floor_y, w, h - floor_y), fp("#B89072"))
    c.drawLine(0, floor_y, w, floor_y, sp(INK, 3.0))

    # Long dramatic diagonal cast shadows across the flat sand
    for i in range(4):
        c.drawLine(w * (0.15 + i * 0.22), floor_y, w * (0.02 + i * 0.22), h, sp("#8C6B52", 6.0, 160))

    # Stranded car on the sand — the prop the hero lifts in the closing beat.
    # Scale matters: at 4:1 width:height and ~1/5 the hero's height it reads as
    # a toy. Sized to ~2.4:1 and a believable fraction of a standing figure,
    # then lifted and tilted so the frame sells "he is holding it up".
    car_ground = h * 0.88
    car_cx, car_cy = w * 0.74, car_ground - h * 0.055
    car_w, car_h = w * 0.34, h * 0.26
    body_h = car_h * 0.56
    cabin_w = car_w * 0.50

    # Ground shadow stays flat on the sand, detached from the raised body.
    c.drawOval(skia.Rect.MakeXYWH(car_cx - car_w * 0.50, car_ground - 9,
                                  car_w * 1.0, 22), fp("#000000", 95))

    c.save()
    c.translate(car_cx, car_cy)
    c.rotate(-7.0)                       # nose-up tilt = mid-lift
    c.translate(-car_cx, -car_cy)

    body = skia.Rect.MakeXYWH(car_cx - car_w / 2, car_cy - body_h, car_w, body_h)
    # Cabin must bite into the roofline: an oval sized to just touch the body
    # only meets it at one point, leaving a visible floating gap.
    cabin_h = car_h * 0.50
    cabin = skia.Rect.MakeXYWH(car_cx - cabin_w / 2, car_cy - body_h - car_h * 0.36,
                              cabin_w, cabin_h)
    c.drawOval(cabin, fp("#2E3446"))
    c.drawOval(cabin, sp(INK, 4.0))
    c.drawRoundRect(body, 14, 14, fp("#8E3B3B"))
    c.drawRoundRect(body, 14, 14, sp(INK, 5.0))
    # windscreen inside the cabin — inset + rounded so the corners stay within
    # the oval cabin silhouette instead of poking through the roofline
    c.drawRoundRect(skia.Rect.MakeXYWH(car_cx - cabin_w * 0.27, car_cy - body_h - car_h * 0.24,
                                      cabin_w * 0.54, car_h * 0.24), 8, 8,
                    fp("#9FC4E8", 215))
    # headlight + door seam
    c.drawCircle(car_cx + car_w * 0.44, car_cy - body_h * 0.40, car_h * 0.09, fp("#FFE9A8"))
    c.drawLine(car_cx + car_w * 0.04, car_cy - body_h + 5,
               car_cx + car_w * 0.04, car_cy - 7, sp(INK, 3.0))
    for wx in (car_cx - car_w * 0.30, car_cx + car_w * 0.30):
        c.drawCircle(wx, car_cy - car_h * 0.04, car_h * 0.26, fp("#141821"))
        c.drawCircle(wx, car_cy - car_h * 0.04, car_h * 0.26, sp(INK, 4.0))
        c.drawCircle(wx, car_cy - car_h * 0.04, car_h * 0.11, fp("#8A94A6"))
    c.restore()

    # Scuffed sand kicked up where it was torn loose
    rng2 = random.Random(29)
    for _ in range(9):
        c.drawCircle(car_cx + rng2.uniform(-car_w * 0.5, car_w * 0.5),
                     car_ground + rng2.uniform(-6, 14),
                     rng2.uniform(7, 20), fp("#D8B79A", 60))

    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.45, floor_y),
        "mentor_spot": (w * 0.72, floor_y),
        "car_spot": (car_cx, car_cy),
        "lights": [
            ("pool", w * 0.45, floor_y, w * 0.40, 0.85),
        ],
        "glows": [],
        "diegetic_hud": [],
    }


# ------------------------------------------------------------------ 6. Oceanic Trench
def set_oceanic_trench(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    water_grad = skia.GradientShader.MakeLinear(
        points=[(0, 0), (0, h)],
        colors=[hx("#092238"), hx("#04101F"), hx("#02050B")],
    )
    p = skia.Paint()
    p.setShader(water_grad)
    c.drawRect(skia.Rect.MakeWH(w, h), p)

    # Basalt canyon walls on left & right
    left_wall = skia.Path()
    left_wall.moveTo(0, 0)
    left_wall.lineTo(w * 0.26, 0)
    left_wall.lineTo(w * 0.36, h * 0.52)
    left_wall.lineTo(w * 0.41, h)
    left_wall.lineTo(0, h)
    left_wall.close()

    right_wall = skia.Path()
    right_wall.moveTo(w, 0)
    right_wall.lineTo(w * 0.74, 0)
    right_wall.lineTo(w * 0.64, h * 0.52)
    right_wall.lineTo(w * 0.59, h)
    right_wall.lineTo(w, h)
    right_wall.close()

    c.drawPath(left_wall, fp("#060A12"))
    c.drawPath(right_wall, fp("#060A12"))
    c.drawPath(left_wall, sp(INK, 3.5))
    c.drawPath(right_wall, sp(INK, 3.5))

    floor_y = h * 0.86
    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.50, floor_y - 60),
        "mentor_spot": (w * 0.35, floor_y - 60),
        "lights": [
            ("pool", w * 0.50, h * 0.50, w * 0.28, 0.90),
        ],
        "glows": [
            (w * 0.50, h * 0.65, 160, "#38BDF8", 85),
        ],
        "fx": ["bubbles"],
        "diegetic_hud": [
            {"type": "depth", "rect": [w * 0.08, h * 0.35, 140, 44], "label": "DEPTH", "val": "10,984 m", "color": "#38BDF8"},
        ],
    }


# ------------------------------------------------------------------ 7. Orbital Limb
def set_orbital_limb(c: skia.Canvas, w: int, h: int, opt: dict) -> dict:
    c.drawRect(skia.Rect.MakeWH(w, h), fp("#05070D"))

    # Starfield
    rng = random.Random(77)
    for _ in range(85):
        c.drawCircle(rng.uniform(0, w), rng.uniform(0, h * 0.75), rng.uniform(0.8, 2.0), fp("#E2E8F0", rng.randint(60, 200)))

    # Earth curved limb at bottom
    er = max(w, h) * 0.96
    ecx, ecy = w * 0.50, h * 0.76 + er
    # Atmospheric glow rings
    c.drawCircle(ecx, ecy, er + 18, fp("#38BDF8", 40))
    c.drawCircle(ecx, ecy, er + 6, fp("#7DD3FC", 120))
    c.drawCircle(ecx, ecy, er, fp("#0B2A52"))
    c.drawCircle(ecx, ecy, er, sp("#38BDF8", 3.0))

    # Giant banded planet in upper right background
    px, py, pr = w * 0.76, h * 0.34, min(w, h) * 0.22
    c.save()
    p_clip = skia.Path()
    p_clip.addCircle(px, py, pr)
    c.clipPath(p_clip, doAntiAlias=True)
    c.drawCircle(px, py, pr, fp("#9A6B4C"))
    for by_f, bh_f, col in [(-0.55, 0.16, "#C99A73"), (-0.22, 0.18, "#E2C3A3"),
                            (0.06, 0.16, "#B47A53"), (0.36, 0.20, "#7C523A")]:
        c.drawRect(skia.Rect.MakeXYWH(px - pr, py + by_f * pr, pr * 2, bh_f * pr), fp(col))
    c.restore()
    c.drawCircle(px, py, pr, sp("#FDE68A", 2.5, 180))

    floor_y = h * 0.65
    return {
        "floor_y": floor_y,
        "hero_spot": (w * 0.35, floor_y),
        "mentor_spot": (w * 0.20, floor_y),
        "lights": [
            ("pool", w * 0.35, floor_y, w * 0.30, 0.85),
        ],
        "glows": [
            (px, py, pr * 1.2, "#FFD166", 60),
        ],
        "diegetic_hud": [],
    }


SETS: Dict[str, callable] = {
    "containment_vault": set_containment_vault,
    "breached_arena": set_breached_arena,
    "red_alert_gantry": set_red_alert_gantry,
    "ruined_city_rain": set_ruined_city_rain,
    "desert_megastructure": set_desert_megastructure,
    "oceanic_trench": set_oceanic_trench,
    "orbital_limb": set_orbital_limb,
    # Aliases matching old visual_kind names (backward compat with legacy episode.json)
    "lab_melt": set_containment_vault,
    "power_meter": set_containment_vault,
    "blast_wave": set_breached_arena,
    "trench_drop": set_oceanic_trench,
    "orbit_eject": set_orbital_limb,
    "planet_scale": set_orbital_limb,
    "solar_core": set_orbital_limb,
    "mountain_scale": set_desert_megastructure,
}


def draw_set(c: skia.Canvas, name: str, w: int, h: int, opt: dict = None) -> dict:
    fn = SETS.get(name, set_containment_vault)
    return fn(c, w, h, opt or {})
