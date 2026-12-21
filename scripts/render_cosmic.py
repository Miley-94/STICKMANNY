"""
render_cosmic.py — Production-grade multi-mode renderer for whatif-cosmic-escalation.

Capabilities:
  - Dual Mode support:
      "mode": "vector" -> Pure code Skia + Numpy (fastest, 100% local, zero API)
      "mode": "hybrid" -> Pre-generated cinematic image plates (with 2.5D parallax push-in,
                          composited vector actors, Skia energy glows, rain/steam/sparks FX)
  - Locked cast support (Kai, Dr. Mira Vex, Rexx) with poses, emotions, and lip-sync
  - Multi-layer illustrated sets with overscanned cached background, lighting multiply mask, and glow map
  - Diegetic telemetry HUD (clean default) or classic corner telemetry cards
  - High-performance CPU pipeline for modest dual-core laptops (i5-3437U):
      --res 720 (1280x720 @ 30 fps default)
      --res 1080 (1920x1080 @ 30 fps for approved masters)
      --stills (contact sheet + per-scene stills preview before full render)
      Per-segment caching with MD5 hash validation
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import skia

# Support both direct script execution and package imports
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from cast import (
    TIER_COLORS,
    draw_character,
    fp,
    hx,
    sp,
)
from sets_cosmic import draw_set

RES_MAP = {
    "720": (1280, 720),
    "1080": (1920, 1080),
    "vertical": (720, 1280),
    "vertical1080": (1080, 1920),
}

PADX = 180
PADY = 110

# Style-bible §5: each shot picks a size so the cut never feels static.
# "wide" zooms out slightly; every value stays inside the PADX/PADY overscan
# slack so the frame edge is never exposed.
SHOT_ZOOM = {
    "wide": 0.94,
    "medium": 1.0,
    "closeup": 1.35,
    "extreme_low": 1.08,
}

N32 = skia.kN32_ColorType
BGR = N32 == skia.kBGRA_8888_ColorType
PIX_FMT = "bgra" if BGR else "rgba"
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)


def np_surface(w: int, h: int) -> Tuple[np.ndarray, skia.Surface]:
    buf = np.zeros((h, w, 4), dtype=np.uint8)
    surf = skia.Surface(buf, colorType=N32, alphaType=skia.kPremul_AlphaType)
    return buf, surf


def np_image(buf: np.ndarray) -> skia.Image:
    return skia.Image.fromarray(np.ascontiguousarray(buf), colorType=N32, alphaType=skia.kPremul_AlphaType)


def add_into(dest: np.ndarray, glow: np.ndarray):
    """Additive screen blend in place (used once per shot to bake glow into the background)."""
    x = dest[..., :3].astype(np.uint16) + glow[..., :3].astype(np.uint16)
    np.minimum(x, 255, out=x)
    dest[..., :3] = x.astype(np.uint8)


def edge_extend(buf: np.ndarray, padx: int, pady: int):
    """Replicate the painted inner region outward into the overscan padding.

    The sets only paint the inner w x h window, so any camera move that peeks
    past it (wide framing at zoom < 1, impact shake, whip-pan slack) would
    otherwise expose a bare black border. One-time cost per shot.

    The source row/column is taken 8px INSIDE the window: the boundary pixel
    itself is antialiased against the unpainted exterior, so replicating it
    would stamp a dim seam around the frame.
    """
    h, w = buf.shape[:2]
    inset = 8
    if padx <= inset or pady <= inset:
        return
    ih0, ih1 = pady, h - pady          # inner window rows
    iw0, iw1 = padx, w - padx          # inner window cols
    buf[:ih0] = buf[ih0 + inset:ih0 + inset + 1]          # top edge -> up
    buf[ih1:] = buf[ih1 - inset - 1:ih1 - inset]          # bottom edge -> down
    buf[:, :iw0] = buf[:, iw0 + inset:iw0 + inset + 1]    # left edge -> out (fills corners too)
    buf[:, iw1:] = buf[:, iw1 - inset - 1:iw1 - inset]


def hblur(buf: np.ndarray, sigma: float):
    """Fast box-blur horizontal streak for whip-pan transitions."""
    k = max(1, int(round(sigma)))
    x = buf[..., :3].astype(np.float32)
    w = buf.shape[1]
    pad = np.concatenate([np.repeat(x[:, :1], k + 1, axis=1), x, np.repeat(x[:, -1:], k, axis=1)], axis=1)
    cs = np.cumsum(pad, axis=1)
    out = (cs[:, 2 * k + 1 :] - cs[:, : -2 * k - 1]) / (2 * k + 1)
    buf[..., :3] = np.clip(out[:, :w], 0, 255).astype(np.uint8)


def _box3(q: np.ndarray, r: int = 1) -> np.ndarray:
    """Edge-padded separable-ish box blur on a small (quarter-res) float image."""
    p = np.pad(q, ((r, r), (r, r), (0, 0)), mode="edge")
    out = np.zeros_like(q)
    n = 0
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out += p[r + dy: r + dy + q.shape[0], r + dx: r + dx + q.shape[1]]
            n += 1
    return out / n


def quarter_bloom_delta(buf: np.ndarray, amount: float) -> Optional[np.ndarray]:
    """Style-bible §8: highlight bloom at 1/4 resolution, returns a float32 delta (0..1+).

    Subsamples (rather than block-averages) the source, thresholds highlights so
    only genuinely bright sources (doorways, glows, LEDs, explosions) bleed, then
    upsamples. Returns None when there is nothing bright enough to bloom, so the
    caller can skip the full-frame add entirely.
    """
    if amount <= 0:
        return None
    h, w = buf.shape[:2]
    if h % 4 or w % 4:
        return None
    q = buf[::4, ::4, :3].astype(np.float32)
    q = _box3(q)
    q = _box3(q)
    np.subtract(q, 104.0, out=q)
    np.clip(q, 0.0, None, out=q)
    if not q.any():
        return None
    q *= (amount / 151.0)
    return np.repeat(np.repeat(q, 4, axis=0), 4, axis=1)


def impact_flash(buf: np.ndarray, strength: float, color: str = "#FFFFFF"):
    """Style-bible §5: brief additive flash on breach/blast/punch beats (first ~0.12s)."""
    if strength <= 0:
        return
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.uint16)
    delta = (c.astype(np.uint16) * np.uint16(min(255, int(255 * strength))) // np.uint16(255))
    acc = buf[..., :3].astype(np.uint16) + delta
    np.minimum(acc, 255, out=acc)
    buf[..., :3] = acc.astype(np.uint8)


_VIG_CACHE: Dict[Tuple[int, int, float], np.ndarray] = {}


def _get_vignette(h: int, w: int, vig: float) -> np.ndarray:
    """Pre-computed per-pixel vignette factor (x256). Built once per resolution."""
    key = (h, w, round(vig, 3))
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.hypot(xx - w / 2, yy - h / 2) / (w * 0.74)
        v_map = (1.0 - vig * np.clip((r - 0.42) / 0.58, 0.0, 1.0)) * 256.0
        _VIG_CACHE[key] = np.clip(v_map, 0, 256).astype(np.uint16)[..., None]
    return _VIG_CACHE[key]


_GRADE_SCRATCH: Dict[Tuple[int, int], np.ndarray] = {}


def _scratch(h: int, w: int) -> np.ndarray:
    key = (h, w)
    if key not in _GRADE_SCRATCH:
        _GRADE_SCRATCH[key] = np.empty((h, w, 3), dtype=np.float32)
    return _GRADE_SCRATCH[key]


def build_grade_map(mask: Optional[np.ndarray], h: int, w: int, vig: float,
                    contrast: float = 0.98) -> np.ndarray:
    """Pre-multiply shadow mask x vignette x contrast into ONE float32 map, once per shot.

    Collapses the per-frame pipeline to a single multiply + clip + cast (3 passes
    over the frame) instead of 8 separate uint16 passes — the dominant CPU cost
    on a dual-core laptop. Float32 also avoids the intermediate overflow that a
    combined integer map would hit (255 x 256 x 256 > 65535).
    """
    if mask is not None:
        m = mask[..., :3].astype(np.float32)
    else:
        m = np.full((h, w, 3), 255.0, dtype=np.float32)
    v16 = _get_vignette(h, w, vig) if vig > 0 else np.full((h, w, 1), 256, dtype=np.uint16)
    m *= v16
    m /= 255.0 * 256.0 * 255.0   # mask(0..255) x vignette(0..256) x source(0..255) -> 0..1
    m *= contrast
    return m


def finish_frame(buf: np.ndarray, grade_map: Optional[np.ndarray] = None,
                 bloom: Optional[np.ndarray] = None, lift: float = 0.015):
    """Fused shadow-mask + vignette + contrast grade + optional bloom in ONE pass.

    Writes into a module-level float32 scratch so no full-frame temporaries are
    allocated per frame. This is the dominant per-frame CPU cost, so keeping it
    to multiply -> clip -> cast matters a lot on a dual-core laptop.
    """
    rgb = buf[..., :3]
    s = _scratch(buf.shape[0], buf.shape[1])
    if grade_map is None:
        s[...] = rgb
        s /= 255.0
    else:
        np.multiply(rgb, grade_map, out=s)     # uint8 -> float32 cast + scale in one op
    if bloom is not None:
        s += bloom
    if lift:
        s += lift
    np.clip(s, 0.0, 1.0, out=s)
    s *= 255.0
    s += 0.5
    rgb[...] = s.astype(np.uint8)


class ShotSegment:
    """Pre-bakes static layers and manages per-frame rendering."""

    def __init__(self, scene: dict, ep_dir: Path, w: int, h: int, fps: int):
        self.scene = scene
        self.ep_dir = ep_dir
        self.w = w
        self.h = h
        self.fps = fps
        self.dur = float(scene.get("duration", 3.0))
        self.n_frames = max(1, int(round(self.dur * fps)))
        self.pw = w + 2 * PADX
        self.ph = h + 2 * PADY
        self.mode = scene.get("mode", "vector")
        self.bg_img: Optional[skia.Image] = None
        self.mask_img: Optional[skia.Image] = None
        self.glow_img: Optional[skia.Image] = None
        self.set_info: dict = {}
        self.plate_bg_img: Optional[skia.Image] = None
        self.plate_fg_img: Optional[skia.Image] = None
        # Pre-sliced numpy lighting layers (visible-frame coords), composited per frame.
        self.mask_np: Optional[np.ndarray] = None
        self.glow_np: Optional[np.ndarray] = None
        # Pre-multiplied mask x vignette map (built once in prepare()).
        self.grade_map: Optional[np.ndarray] = None
        # Skia snapshots share the source pixel memory (copy-on-write), so every numpy
        # buffer that a snapshot was made from MUST outlive the snapshot or Skia raises
        # a native access violation (0xC0000005). Keep them anchored to this segment.
        self._bufs: List[np.ndarray] = []

    def prepare(self):
        bg_buf: Optional[np.ndarray] = None

        # 1. Hybrid Mode: Load pre-generated image plate
        if self.mode == "hybrid":
            plate_rel = self.scene.get("plate", "")
            if plate_rel:
                plate_path = (self.ep_dir / plate_rel).resolve()
                if plate_path.exists():
                    data = skia.Data.MakeFromFileName(str(plate_path))
                    if data:
                        raw_img = skia.Image.MakeFromEncoded(data)
                        if raw_img:
                            # Scale plate to overscanned buffer
                            pbuf, psurf = np_surface(self.pw, self.ph)
                            self._bufs.append(pbuf)
                            c = psurf.getCanvas()
                            c.drawImageRect(raw_img, skia.Rect.MakeWH(self.pw, self.ph), LINEAR)
                            bg_buf = pbuf

            # Optional parallax background / foreground plates
            for key, attr in [("plate_bg", "plate_bg_img"), ("plate_fg", "plate_fg_img")]:
                rel = self.scene.get(key, "")
                if rel:
                    p = (self.ep_dir / rel).resolve()
                    if p.exists():
                        d = skia.Data.MakeFromFileName(str(p))
                        if d:
                            img = skia.Image.MakeFromEncoded(d)
                            if img:
                                qbuf, qs = np_surface(self.pw, self.ph)
                                self._bufs.append(qbuf)
                                qs.getCanvas().drawImageRect(img, skia.Rect.MakeWH(self.pw, self.ph), LINEAR)
                                setattr(self, attr, qs.makeImageSnapshot())

        # 2. Vector Mode (or hybrid fallback if plate image missing)
        if bg_buf is None:
            set_name = self.scene.get("set", self.scene.get("visual_kind", "containment_vault"))
            sbuf, surf = np_surface(self.pw, self.ph)
            self._bufs.append(sbuf)
            c = surf.getCanvas()
            c.save()
            c.translate(PADX, PADY)
            self.set_info = draw_set(c, set_name, self.w, self.h, self.scene)
            c.restore()
            # Replicate the set edges into the overscan padding so no camera
            # move (wide framing, shake, whip slack) can expose a black border.
            edge_extend(sbuf, PADX, PADY)
            bg_buf = sbuf

        # 2b. Bake the STATIC additive glow map straight into the background buffer.
        #     Doing this per-frame with a kPlus Skia paint costs ~158ms/frame; as a
        #     one-time numpy add it is effectively free and the glow is identical.
        glows = self.set_info.get("glows", [])
        if glows:
            gbuf, gsurf = np_surface(self.pw, self.ph)
            self._bufs.append(gbuf)
            gc = gsurf.getCanvas()
            gc.clear(hx("#000000"))
            gc.save()
            gc.translate(PADX, PADY)
            for gx, gy, gr, gcol, ga in glows:
                grad = skia.GradientShader.MakeRadial(
                    center=(gx, gy), radius=gr,
                    colors=[hx(gcol, int(255 * ga)), hx(gcol, int(255 * ga * 0.4)), hx(gcol, 0)],
                    positions=[0.0, 0.5, 1.0],
                )
                gp_ = skia.Paint(AntiAlias=True)
                gp_.setShader(grad)
                gc.drawCircle(gx, gy, gr, gp_)
            gc.restore()
            add_into(bg_buf, gbuf)

        # Finalize background snapshot (bg_buf is already pinned in self._bufs)
        final_surf = skia.Surface(bg_buf, colorType=N32, alphaType=skia.kPremul_AlphaType)
        self.bg_img = final_surf.makeImageSnapshot()

        # Build static lighting mask (multiplicative).
        # Mask semantics: multiply dest RGB by mask RGB/255.
        #   white (255)  -> untouched / fully lit
        #   shadow tint  -> darkened / unlit
        # So: start from a cool shadow tint, then paint each light source BRIGHTER.
        lights = self.set_info.get("lights", [])
        if lights:
            mbuf, msurf = np_surface(self.pw, self.ph)
            self._bufs.append(mbuf)
            mc = msurf.getCanvas()
            mc.clear(hx("#7E88A3"))  # cool ambient shadow base (kept light enough to stay readable)
            mc.save()
            mc.translate(PADX, PADY)
            for L in lights:
                kind = L[0]
                if kind == "pool":
                    _, lx, ly, lr, la = L
                    a = max(0.0, min(1.0, float(la)))
                    rad = skia.GradientShader.MakeRadial(
                        center=(lx, ly), radius=lr,
                        colors=[hx("#FFFFFF", int(255 * a)),
                                hx("#FFFFFF", int(255 * a * 0.72)),
                                hx("#FFFFFF", 0)],
                        positions=[0.0, 0.55, 1.0],
                    )
                    p_rad = skia.Paint(AntiAlias=True)
                    p_rad.setShader(rad)
                    mc.drawCircle(lx, ly, lr, p_rad)
                elif kind == "cone":
                    _, cpath, ccol, ca = L
                    mc.drawPath(cpath, fp(ccol or "#FFFFFF", int(255 * max(0.0, min(1.0, float(ca))))))
                elif kind == "oval":
                    _, ox, oy, orx, ory, oa = L
                    a = max(0.0, min(1.0, float(oa)))
                    grad = skia.GradientShader.MakeRadial(
                        center=(0.0, 0.0), radius=max(orx, ory),
                        colors=[hx("#FFFFFF", int(255 * a)), hx("#FFFFFF", 0)],
                        positions=[0.0, 1.0],
                    )
                    mc.save()
                    mc.translate(ox, oy)
                    mc.scale(orx / max(orx, ory), ory / max(orx, ory))
                    po = skia.Paint(AntiAlias=True)
                    po.setShader(grad)
                    mc.drawCircle(0.0, 0.0, max(orx, ory), po)
                    mc.restore()
            mc.restore()
            self.mask_img = msurf.makeImageSnapshot()
            # Pre-slice to visible (un-overscanned) coords once; used per-frame in numpy.
            self.mask_np = np.array(self.mask_img, copy=True)[PADY:PADY + self.h, PADX:PADX + self.w]

        # Pre-multiply shadow mask x vignette x contrast into a single map (one-time cost).
        self.grade_map = build_grade_map(
            self.mask_np, self.h, self.w,
            vig=float(self.scene.get("vignette", 0.55)),
            contrast=float(self.scene.get("contrast", 0.98)),
        )

    def draw_diegetic_hud(self, c: skia.Canvas, t: float):
        """Clean in-world displays, gantry clocks, and wall monitors."""
        hud_style = self.scene.get("hud_style", "diegetic")
        u = self.w / 1280.0
        accent = self.scene.get("accent", "#38BDF8")

        # 1. In-world monitors and timers from set info.
        #    Suppressed on closeups: these are background elements drawn in screen
        #    space, so on a face closeup they land on top of the actor.
        tf_mono = skia.Typeface.MakeFromName("Consolas", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault()
        shot_now = str(self.scene.get("shot", "medium"))
        if shot_now != "closeup":
            for d in self.set_info.get("diegetic_hud", []):
                rx, ry, rw, rh = [v * u for v in d["rect"]]
                card = skia.Rect.MakeXYWH(rx, ry, rw, rh)
                c.drawRoundRect(card, 6 * u, 6 * u, fp("#0B1220", 225))
                c.drawRoundRect(card, 6 * u, 6 * u, sp(d.get("color", accent), 1.8 * u))
                c.drawString(d.get("label", ""), rx + 10 * u, ry + 18 * u, skia.Font(tf_mono, 11 * u), fp("#94A3B8"))
                c.drawString(d.get("val", ""), rx + 10 * u, ry + 40 * u, skia.Font(tf_mono, 20 * u), fp(d.get("color", accent)))

        # Letterbox bars reserve this much at top/bottom — all overlay chrome must
        # clear them or the bars cover the timestamp chip and progress meter.
        lb = self.h * 0.09 if self.scene.get("letterbox", False) else 0.0
        top = 32 * u + lb
        bot = lb

        # 2. Milestone timestamp chip.
        #    Legacy episodes always carried metric telemetry, so their presence opts in
        #    to the full telemetry overlay (new episodes omit these -> stays clean).
        legacy = "metric_value" in self.scene or "metric_label" in self.scene
        show_telemetry = hud_style == "telemetry" or legacy

        ts = self.scene.get("timestamp", "").strip()
        if ts and (self.scene.get("show_timestamp", False) or show_telemetry):
            f_ts = skia.Font(tf_mono, 15 * u)
            tw = f_ts.measureText(ts)
            badge = skia.Rect.MakeXYWH(32 * u, top, tw + 28 * u, 34 * u)
            c.drawRoundRect(badge, 8 * u, 8 * u, fp("#0B1220", 210))
            c.drawRoundRect(badge, 8 * u, 8 * u, sp(accent, 1.8 * u, 220))
            c.drawCircle(32 * u + 14 * u, top + 17 * u, 3.5 * u, fp(accent))
            c.drawString(ts, 32 * u + 24 * u, top + 22 * u, f_ts, fp("#F8FAFC"))

        # 3. Top-right metric card (label + oversized value + comparison) — telemetry only.
        mv = str(self.scene.get("metric_value", "")).strip()
        if show_telemetry and mv:
            ml = str(self.scene.get("metric_label", "")).strip()
            cmp_ = str(self.scene.get("comparison", "")).strip()
            f_lab = skia.Font(tf_mono, 10.5 * u)
            f_val = skia.Font(tf_mono, 26 * u)
            f_cmp = skia.Font(tf_mono, 10 * u)
            vw = max(f_val.measureText(mv), f_lab.measureText(ml), f_cmp.measureText(cmp_))
            card_w = vw + 30 * u
            card_h = (74 if cmp_ else 58) * u
            cx0 = self.w - 32 * u - card_w
            card = skia.Rect.MakeXYWH(cx0, top, card_w, card_h)
            c.drawRoundRect(card, 8 * u, 8 * u, fp("#0E1626", 215))
            c.drawRoundRect(card, 8 * u, 8 * u, sp(accent, 1.8 * u, 230))
            if ml:
                c.drawString(ml, cx0 + 15 * u, top + 18 * u, f_lab, fp("#94A3B8"))
            c.drawString(mv, cx0 + 15 * u, top + (48 if ml else 42) * u, f_val, fp("#F8FAFC"))
            if cmp_:
                c.drawString(cmp_, cx0 + 15 * u, top + 66 * u, f_cmp, fp(accent))

        # 4. Upper-center headline (max ~4-5 words) — snaps in on the cut.
        headline = str(self.scene.get("headline", "")).strip()
        if show_telemetry and headline:
            tf_bold = skia.Typeface.MakeFromName("Segoe UI", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault()
            f_hl = skia.Font(tf_bold, 25 * u)
            hw = f_hl.measureText(headline)
            c.drawString(headline, (self.w - hw) / 2, top + 20 * u, f_hl, fp("#F8FAFC"))

        # 5. Bottom-center subtitle pill (OFF by default in clean cinematic mode)
        cap = self.scene.get("caption", "").strip()
        if cap and (self.scene.get("show_captions", False) or show_telemetry):
            tf_sans = skia.Typeface.MakeFromName("Segoe UI", skia.FontStyle.Normal()) or skia.Typeface.MakeDefault()
            f_cap = skia.Font(tf_sans, 20 * u)
            cw = f_cap.measureText(cap)
            cx = (self.w - cw) / 2
            pill = skia.Rect.MakeXYWH(cx - 18 * u, self.h - 64 * u - bot, cw + 36 * u, 36 * u)
            c.drawRoundRect(pill, 8 * u, 8 * u, fp("#05080F", 205))
            c.drawString(cap, cx, self.h - 40 * u - bot, f_cap, fp("#F8FAFC"))

        # 6. Very bottom: continuous scale-progress meter (0.0 -> 1.0 toward "1% SUN").
        sp_val = self.scene.get("scale_progress")
        if show_telemetry and sp_val is not None:
            p = max(0.0, min(1.0, float(sp_val)))
            bx, by = 32 * u, self.h - 20 * u - bot
            bw, bh = self.w - 64 * u, 7 * u
            c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 3.5 * u, 3.5 * u, fp("#0E1626", 235))
            if p > 0.004:
                c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw * p, bh), 3.5 * u, 3.5 * u, fp(accent, 245))
            c.drawCircle(bx + bw * p, by + bh / 2, 5.5 * u, fp("#F8FAFC"))
            f_pc = skia.Font(tf_mono, 11 * u)
            pct = f"{p * 100:.0f}%"
            c.drawString(pct, bx + bw - f_pc.measureText(pct), by - 8 * u, f_pc, fp("#94A3B8"))

        # 7. Optional cinematic letterbox bars for peak dramatic reactions
        if self.scene.get("letterbox", False):
            lh = self.h * 0.09
            c.drawRect(skia.Rect.MakeXYWH(0, 0, self.w, lh), fp("#000000"))
            c.drawRect(skia.Rect.MakeXYWH(0, self.h - lh, self.w, lh), fp("#000000"))

    def render_frame(self, fi: int, dest_buf: np.ndarray, whip_in: bool = False, whip_out: bool = False):
        t = fi / self.fps
        prog = t / max(self.dur, 0.01)
        bloom_amount = float(self.scene.get("bloom", 0.35))

        # --- Shot framing (style-bible §5: alternate shot sizes, never a dead frame) ---
        shot = str(self.scene.get("shot", "medium"))
        base_zoom = SHOT_ZOOM.get(shot, 1.0)
        zoom = base_zoom * (1.0 + 0.05 * math.sin(prog * math.pi * 0.5))

        # Focal point the camera pushes toward (defaults to frame centre).
        fx, fy = self.w / 2.0, self.h / 2.0
        cast0 = self.scene.get("actors") or []
        if shot == "closeup" and cast0:
            a0 = cast0[0]
            fx = float(a0.get("x", fx))
            # Aim at the head CENTRE (not the crown) so the face lands in the
            # upper third instead of being cropped off the top edge.
            hc = float(a0.get("y", self.h * 0.74)) - float(a0.get("h", self.h * 0.42)) * 0.93
            fy = (self.h * 0.36 - zoom * hc) / (1.0 - zoom) if abs(1.0 - zoom) > 1e-6 else hc
        elif shot == "extreme_low":
            fy = self.h * 0.60          # camera sits low, hero drops to the lower third
        elif shot == "wide":
            fy = self.h * 0.52

        # Clamp the focal point so the zoomed view stays inside the edge-extended
        # overscan. Without this a strong push-in can reach past the padding and
        # expose bare background at the frame border.
        def _clamp_focal(v: float, span: float, pad: float, z: float) -> float:
            if abs(1.0 - z) < 1e-6:
                return v
            k = 1.0 - 1.0 / z                    # world_top = v * k
            lo = -pad
            hi = span + pad - span / z
            if hi < lo:
                lo = hi = -pad if k > 0 else span + pad - span / z
            wt = v * k
            return max(lo, min(hi, wt)) / k

        fy = _clamp_focal(fy, self.h, PADY, zoom)
        fx = _clamp_focal(fx, self.w, PADX, zoom)

        # Impact shake (decaying high-frequency)
        shake_amp = float(self.scene.get("shake", 0.0)) * 14.0 * math.exp(-t * 6.5)
        shx = math.sin(t * 71.0) * shake_amp
        shy = math.cos(t * 53.0) * shake_amp

        # Whip pan: horizontal streak on LOCATION JUMPS ONLY (style-bible §5).
        # Coefficients are tuned to the PADX/PADY overscan slack (~156px after the
        # safety margin) so the pan never exposes bare black edges; the clamp below
        # is a belt-and-braces guard for shake/zoom combinations.
        wx = 0.0
        sig = 0.0
        if whip_out and (self.n_frames - fi) <= 5:
            d = 6 - (self.n_frames - fi)
            wx = -(d ** 2) * 7.0
            sig = d * 14.0
        if whip_in and fi < 4:
            d = 4 - fi
            wx = (d ** 2) * 9.0
            sig = d * 16.0
        if wx != 0.0:
            margin = 24.0
            max_pos = zoom * (fx + PADX) - fx - shx - margin
            max_neg = fx + shx + zoom * (self.w + PADX - fx) - self.w - margin
            wx = max(-max_neg, min(max_pos, wx))

        surf = skia.Surface(dest_buf, colorType=N32, alphaType=skia.kPremul_AlphaType)
        c = surf.getCanvas()
        c.clear(hx("#000000"))

        # Transform world (camera push-in around the focal point + shake/whip offset)
        c.save()
        c.translate(fx + shx + wx, fy + shy)
        c.scale(zoom, zoom)
        c.translate(-fx, -fy)

        # 1. Parallax background plate (if provided)
        if self.plate_bg_img:
            c.drawImage(self.plate_bg_img, -PADX + (1.0 - zoom) * 20, -PADY, LINEAR)

        # 2. Main background (vector set or image plate, with glow already baked in)
        if self.bg_img:
            c.drawImage(self.bg_img, -PADX, -PADY, LINEAR)

        # 3. Dynamic Vector Cast Actors
        tier_col = self.scene.get("accent", TIER_COLORS.get(self.scene.get("tier", "cyan"), "#38BDF8"))
        actors = self.scene.get("actors", [])
        # Auto-spawn Kai if none provided and shot is in vector mode
        if not actors and self.mode == "vector":
            actors = [
                {
                    "id": "kai",
                    "x": self.set_info.get("hero_spot", (self.w * 0.50, self.h * 0.74))[0],
                    "y": self.set_info.get("hero_spot", (self.w * 0.50, self.h * 0.74))[1],
                    "h": self.h * 0.42,
                    "pose": self.scene.get("pose", "idle"),
                    "emotion": self.scene.get("emotion", "stoic"),
                    "face": self.scene.get("face", 0.15),
                }
            ]

        for a in actors:
            cid = a.get("id", "kai")
            ax = float(a.get("x", self.w * 0.5))
            ay = float(a.get("y", self.h * 0.74))
            ah = float(a.get("h", self.h * 0.42))
            draw_character(
                c,
                char_id=cid,
                x=ax,
                feet_y=ay,
                height_px=ah,
                t=t,
                pose=a.get("pose", self.scene.get("pose", "idle")),
                prev_pose=a.get("prev_pose"),
                pose_blend=float(a.get("pose_blend", 1.0)),
                emotion=a.get("emotion", self.scene.get("emotion", "stoic")),
                mouth_override=a.get("mouth"),
                face=float(a.get("face", 0.0)),
                light_dir=float(a.get("light_dir", -1.0)),
                rim_color=tier_col,
                tier_color=tier_col,
                visor=bool(a.get("visor", False)),
                walking=bool(a.get("walking", False)),
                walk_phase=t * 11.0 if a.get("walking") else 0.0,
            )

        # 4. Parallax foreground plate (if provided)
        if self.plate_fg_img:
            c.drawImage(self.plate_fg_img, -PADX - (zoom - 1.0) * 30, -PADY, LINEAR)

        # 5. Environmental FX (rain streaks / steam)
        fx_list = self.scene.get("fx", self.set_info.get("fx", []))
        if "rain" in fx_list:
            rng = random.Random(int(fi))
            rp = sp("#94A3B8", 1.4, 110)
            for _ in range(70):
                rx = rng.uniform(0, self.w + 140)
                ry = rng.uniform(-60, self.h)
                c.drawLine(rx, ry, rx - 18, ry + 38, rp)

        c.restore()

        # 6. Highlight bloom (style-bible §8) sampled from the raw frame, then one
        #    fused pass: shadow mask x vignette grade + contrast/lift.
        bloom_delta = quarter_bloom_delta(dest_buf, bloom_amount)
        finish_frame(dest_buf, grade_map=self.grade_map, bloom=bloom_delta,
                     lift=float(self.scene.get("lift", 0.015)))

        # 7. Impact flash (style-bible §5): brief additive hit on breach/blast/punch beats.
        strength = float(self.scene.get("flash", 0.55 if float(self.scene.get("shake", 0.0)) >= 0.6 else 0.0))
        if strength > 0 and t <= 0.12:
            impact_flash(dest_buf, strength * (1.0 - t / 0.12),
                         self.scene.get("flash_color", "#FFF3B0"))

        # 8. HUD last so telemetry stays crisp and emissive (never shadowed/graded).
        self.draw_diegetic_hud(c, t)

        # 9. Whip-pan motion blur (location jumps only).
        if sig > 0:
            hblur(dest_buf, sig)
        dest_buf[..., 3] = 255


def seg_hash(scene: dict, w: int, h: int, fps: int) -> str:
    s = json.dumps([scene, w, h, fps], sort_keys=True, default=str)
    return hashlib.md5(s.encode("utf-8")).hexdigest()[:12]


def render_episode(ep_path: Path, out_dir: Path, res_key: str = "720", stills_only: bool = False):
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    scenes = episode["scenes"]
    w, h = RES_MAP.get(res_key, RES_MAP["720"])
    fps = int(episode.get("fps", 30))

    out_dir.mkdir(parents=True, exist_ok=True)
    segs_dir = out_dir / f"segs{res_key}"
    segs_dir.mkdir(parents=True, exist_ok=True)

    # 1. Stills / Contact Sheet Check
    if stills_only:
        stills_dir = out_dir / "stills"
        stills_dir.mkdir(parents=True, exist_ok=True)
        thumbs = []
        buf, _surf = np_surface(w, h)
        for idx, sc in enumerate(scenes):
            shot = ShotSegment(sc, ep_path.parent, w, h, fps)
            shot.prepare()
            # Sample mid-frame
            mid_f = shot.n_frames // 2
            shot.render_frame(mid_f, buf)
            # NOTE: the original `surf` caches its own snapshot state and goes stale once
            # render_frame() draws through a second Surface over the same buffer.
            # Always snapshot directly from the numpy buffer instead.
            snap = np_image(buf)
            thumbs.append(np.array(snap, copy=True))
            sp_path = stills_dir / f"{idx + 1:02d}_{sc.get('id', 'scene')}.jpg"
            sp_path.write_bytes(bytes(snap.encodeToData(skia.kJPEG, 92)))

        # Contact Sheet
        cols = min(3, max(1, len(thumbs)))
        tw, th = 426, int(426 * h / w)
        rows = math.ceil(len(thumbs) / cols)
        sheet_surf = skia.Surface(cols * tw, rows * (th + 28))
        sc_canvas = sheet_surf.getCanvas()
        sc_canvas.clear(hx("#0B0F19"))
        tf = skia.Typeface.MakeFromName("Consolas", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault()
        for i, arr in enumerate(thumbs):
            r, c_idx = divmod(i, cols)
            img = skia.Image.fromarray(arr, colorType=N32, alphaType=skia.kPremul_AlphaType)
            x = c_idx * tw + 2
            y = r * (th + 28) + 2
            sc_canvas.drawImageRect(img, skia.Rect.MakeXYWH(x, y, tw - 4, th - 4), LINEAR)
            sc_canvas.drawString(f"#{i + 1} {scenes[i].get('id', '')} ({scenes[i].get('duration', 3.0)}s)",
                                 x + 6, y + th + 18, skia.Font(tf, 14), fp("#E2E8F0"))

        sheet_path = out_dir / "sheet.jpg"
        sheet_snap = sheet_surf.makeImageSnapshot()
        sheet_path.write_bytes(bytes(sheet_snap.encodeToData(skia.kJPEG, 90)))
        print(f"WROTE stills -> {stills_dir} ({len(thumbs)} frames)")
        print(f"WROTE sheet  -> {sheet_path}")
        return

    # 2. Render Cached MP4 Segments
    t0 = time.time()
    seg_files = []
    buf, surf = np_surface(w, h)

    for idx, sc in enumerate(scenes):
        seg_out = segs_dir / f"{idx:04d}.mp4"
        stamp_out = segs_dir / f"{idx:04d}.ok"
        shash = seg_hash(sc, w, h, fps)

        if seg_out.exists() and stamp_out.exists() and stamp_out.read_text().strip() == shash:
            print(f"[{idx + 1}/{len(scenes)}] {sc.get('id', 'scene')} (CACHED)")
            seg_files.append(seg_out)
            continue

        shot = ShotSegment(sc, ep_path.parent, w, h, fps)
        shot.prepare()
        tmp_mp4 = segs_dir / f"{idx:04d}_tmp.mp4"

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", PIX_FMT,
            "-s", f"{w}x{h}", "-r", str(fps),
            "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "veryfast", "-crf", "19",
            str(tmp_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        whip_in = idx > 0 and sc.get("whip_in", False)
        whip_out = idx < len(scenes) - 1 and sc.get("whip_out", False)

        for fi in range(shot.n_frames):
            shot.render_frame(fi, buf, whip_in=(whip_in and fi < 4), whip_out=(whip_out and (shot.n_frames - fi) <= 5))
            proc.stdin.write(buf.data)

        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed on segment {idx}")

        tmp_mp4.replace(seg_out)
        stamp_out.write_text(shash)
        seg_files.append(seg_out)
        print(f"[{idx + 1}/{len(scenes)}] {sc.get('id', 'scene')} ({shot.n_frames} frames -> {seg_out.name})")

    # 3. Fast Concat to final video_silent.mp4
    list_txt = out_dir / "concat_list.txt"
    with open(list_txt, "w", encoding="utf-8") as f:
        for sf in seg_files:
            rel = sf.resolve().as_posix()
            f.write(f"file '{rel}'\n")

    video_silent = out_dir / "video_silent.mp4"
    concat_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(list_txt),
        "-c", "copy",
        str(video_silent),
    ]
    subprocess.run(concat_cmd, check=True)
    list_txt.unlink(missing_ok=True)

    print(f"DONE video -> {video_silent} (elapsed {time.time() - t0:.1f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", help="Path to episode.json")
    ap.add_argument("--out", default="work", help="Output directory")
    ap.add_argument("--res", default="720", choices=list(RES_MAP.keys()))
    ap.add_argument("--stills", action="store_true", help="Only render contact sheet + stills")
    args = ap.parse_args()

    render_episode(Path(args.episode), Path(args.out), res_key=args.res, stills_only=args.stills)


if __name__ == "__main__":
    main()
