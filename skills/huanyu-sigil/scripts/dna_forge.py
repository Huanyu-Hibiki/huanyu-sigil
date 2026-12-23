#!/usr/bin/env python3
from __future__ import annotations

"""Parametric DNA Logo Forge — generates clean, zero-text, evenodd SVG marks.

Outputs for each concept:
  <slug>-hero.svg            Full detail mark (>= 128px)
  <slug>-standard.svg        Balanced master mark (32-128px)
  <slug>-micro.svg           Optical simplified small-size cut (16-24px)
  <slug>-responsive-lod.svg  Single SVG with embedded @media LOD switching
  <slug>-living.svg          Restrained prefers-reduced-motion micro-state SVG
  <slug>-dna.json            Resolved brand-dna.json ready for Lab / Compiler
"""

import argparse
import copy
import html
import json
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompt_forge as pf  # noqa: E402
import sigil_core as sc  # noqa: E402

CANVAS = 256.0

ARCHETYPES = {
    "modern-seal": "现代微圆方印（朱文阳刻 / 白文阴刻 + 结构骨）",
    "slit-monogram": "粗体几何字母骨 + 精准斜角光缝切分",
    "folded-ribbon": "双平面几何折带（空间折叠隐喻）",
    "portal-frame": "不对称建筑框景 + 内部重音主柱",
    "interlock-link": "180° 旋转咬合双钩几何环",
    "keystone-stack": "错落建筑石块 + 顶部拱心石重音",
    "character-badge": "极简几何小角色（evenodd 真镂空眼眸）",
    "custom-svg": "自定义纯净 SVG 路径接入同一 LOD/DNA 管线",
}


# ---------------------------------------------------------------------------
# Path builders (exact geometry, zero fake white knockouts)
# ---------------------------------------------------------------------------

def _rrect_d(x: float, y: float, w: float, h: float, r: float, ccw: bool = False) -> str:
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    f = sc.fmt_num
    if r <= 0.1:
        if not ccw:
            return f"M{f(x)} {f(y)} H{f(x + w)} V{f(y + h)} H{f(x)} Z"
        return f"M{f(x)} {f(y)} V{f(y + h)} H{f(x + w)} V{f(y)} Z"
    if not ccw:
        return (
            f"M{f(x + r)} {f(y)} H{f(x + w - r)} "
            f"A{f(r)} {f(r)} 0 0 1 {f(x + w)} {f(y + r)} V{f(y + h - r)} "
            f"A{f(r)} {f(r)} 0 0 1 {f(x + w - r)} {f(y + h)} H{f(x + r)} "
            f"A{f(r)} {f(r)} 0 0 1 {f(x)} {f(y + h - r)} V{f(y + r)} "
            f"A{f(r)} {f(r)} 0 0 1 {f(x + r)} {f(y)} Z"
        )
    return (
        f"M{f(x + r)} {f(y)} A{f(r)} {f(r)} 0 0 0 {f(x)} {f(y + r)} V{f(y + h - r)} "
        f"A{f(r)} {f(r)} 0 0 0 {f(x + r)} {f(y + h)} H{f(x + w - r)} "
        f"A{f(r)} {f(r)} 0 0 0 {f(x + w)} {f(y + h - r)} V{f(y + r)} "
        f"A{f(r)} {f(r)} 0 0 0 {f(x + w - r)} {f(y)} Z"
    )


def _circle_d(cx: float, cy: float, r: float, ccw: bool = False) -> str:
    f = sc.fmt_num
    sw = 0 if ccw else 1
    return (
        f"M{f(cx - r)} {f(cy)} "
        f"A{f(r)} {f(r)} 0 1 {sw} {f(cx + r)} {f(cy)} "
        f"A{f(r)} {f(r)} 0 1 {sw} {f(cx - r)} {f(cy)} Z"
    )


def _poly_d(pts: List[Tuple[float, float]]) -> str:
    f = sc.fmt_num
    head = f"M{f(pts[0][0])} {f(pts[0][1])}"
    rest = " ".join(f"L{f(x)} {f(y)}" for x, y in pts[1:])
    return f"{head} {rest} Z"


def _snap_angle(deg: float, allowed: Tuple[int, ...] = (0, 15, 30, 45, 60, 75)) -> int:
    return min(allowed, key=lambda a: abs(a - abs(deg)))


def _lod_params(params: Dict[str, Any], lod: str) -> Dict[str, float]:
    base_corner = max(0.0, min(0.45, float(params.get("corner_ratio", 0.22))))
    base_stroke = max(0.055, min(0.18, float(params.get("stroke_ratio", 0.09))))
    base_gap = max(0.04, min(0.14, float(params.get("gap_ratio", 0.06))))
    offset_y = max(-0.08, min(0.08, float(params.get("optical_offset_y", -0.01))))
    if lod == "micro":
        return {
            "corner": min(0.42, base_corner * 1.05),
            "stroke": min(0.19, base_stroke * 1.2),
            "gap": min(0.15, base_gap * 1.25),
            "offset_y": offset_y * 0.5,
        }
    if lod == "hero":
        return {
            "corner": base_corner,
            "stroke": max(0.05, base_stroke * 0.96),
            "gap": max(0.038, base_gap * 0.96),
            "offset_y": offset_y,
        }
    return {"corner": base_corner, "stroke": base_stroke, "gap": base_gap, "offset_y": offset_y}


# ---------------------------------------------------------------------------
# Archetype SVG fragment builders (return list of inner elements)
# ---------------------------------------------------------------------------

def _seal_motif_paths(motif: str, ix: float, iy: float, iw: float, ih: float, t: float, g: float) -> Tuple[str, str]:
    """Return (primary_subpaths, accent_subpaths) inside inner seal chamber."""
    cx = ix + iw / 2.0
    cy = iy + ih / 2.0
    f = sc.fmt_num
    t = max(14.0, min(t, iw * 0.34))
    g = max(10.0, min(g, iw * 0.24))
    if motif == "grid-cut":
        cw = (iw - g) / 2.0
        ch = (ih - g) / 2.0
        p = " ".join([
            _rrect_d(ix, iy, cw, ch, 4),
            _rrect_d(ix + cw + g, iy, cw, ch, 4),
            _rrect_d(ix, iy + ch + g, cw, ch, 4),
        ])
        a = _rrect_d(ix + cw + g, iy + ch + g, cw, ch, min(cw, ch) * 0.45)
        return p, a
    if motif == "monogram-h":
        bar_y = cy - t * 0.44
        p = " ".join([
            _rrect_d(ix, iy, t, ih, 3),
            _rrect_d(ix + iw - t, iy, t, ih, 3),
        ])
        a = _rrect_d(ix + t - 0.5, bar_y, iw - 2 * t + 1.0, t * 0.88, 2)
        return p, a
    if motif == "twin-pillars":
        pw = (iw - g) / 2.0
        p = _rrect_d(ix, iy, pw, ih, 4)
        a = _rrect_d(ix + pw + g, iy + ih * 0.26, pw, ih * 0.74, 4)
        return p, a
    if motif == "cross-slit":
        top_h = ih * 0.34
        p = " ".join([
            _rrect_d(ix, iy, iw, top_h, 4),
            _rrect_d(ix, iy + top_h + g, t * 1.15, ih - top_h - g, 4),
            _rrect_d(ix + iw - t * 1.15, iy + top_h + g, t * 1.15, ih - top_h - g, 4),
        ])
        mid_w = max(12.0, iw - 2 * t * 1.15 - 2 * g * 0.7)
        a = _rrect_d(cx - mid_w / 2.0, iy + top_h + g + (ih - top_h - g - mid_w) / 2.0, mid_w, mid_w, mid_w / 2.0)
        return p, a
    # Default: arch-gate (architectural portal / 宇・门 resonance)
    arch_r = iw / 2.0
    stem_y = iy + arch_r
    inner_r = max(10.0, arch_r - t)
    gate_d = (
        f"M{f(ix)} {f(iy + ih)} V{f(stem_y)} "
        f"A{f(arch_r)} {f(arch_r)} 0 0 1 {f(ix + iw)} {f(stem_y)} "
        f"V{f(iy + ih)} H{f(ix + iw - t)} V{f(stem_y)} "
        f"A{f(inner_r)} {f(inner_r)} 0 0 0 {f(ix + t)} {f(stem_y)} "
        f"V{f(iy + ih)} Z"
    )
    dot_r = max(7.0, min(inner_r * 0.52, t * 0.72))
    accent_d = _circle_d(cx, iy + ih - dot_r - 2.0, dot_r)
    return gate_d, accent_d


def _build_modern_seal(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    style = str(params.get("seal_style", "yang")).lower()
    motif = str(params.get("motif", "arch-gate")).lower()
    ink = palette["ink"]
    accent = palette["accent"]

    size = 196.0
    x0 = (CANVAS - size) / 2.0
    y0 = (CANVAS - size) / 2.0
    frame_t = round(size * max(0.085, lp["stroke"] * 1.15), 2)
    outer_r = round(size * lp["corner"], 2)
    inner_r = max(4.0, round(outer_r - frame_t * 0.68, 2))
    pad = round(frame_t + (16.0 if lod == "micro" else 18.0), 2)
    ix = x0 + pad
    iy = y0 + pad
    iw = size - 2 * pad
    ih = size - 2 * pad

    primary_d, accent_d = _seal_motif_paths(motif, ix, iy, iw, ih, frame_t * 0.92, size * lp["gap"])

    if style == "yin":
        # Solid seal block with real evenodd negative-space motif cutout
        outer = _rrect_d(x0, y0, size, size, outer_r, ccw=False)
        elems = [f'<path class="sigil-primary" fill="{accent}" fill-rule="evenodd" d="{outer} {primary_d} {accent_d}"/>']
        if lod == "hero":
            # Crisp subtle architectural registration notch outside bottom-right
            elems.append(f'<path class="sigil-accent" fill="{ink}" d="{_rrect_d(x0 + size - 30, y0 + size - 8, 30, 8, 4)}"/>')
        return elems

    # yang (朱文阳刻): crisp hollow accent frame + ink inner structure
    outer = _rrect_d(x0, y0, size, size, outer_r, ccw=False)
    inner = _rrect_d(x0 + frame_t, y0 + frame_t, size - 2 * frame_t, size - 2 * frame_t, inner_r, ccw=True)
    elems = [f'<path class="sigil-accent" fill="{accent}" fill-rule="evenodd" d="{outer} {inner}"/>']
    if lod == "micro":
        # Merge into bolder single ink form inside frame for 16px crispness
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{primary_d} {accent_d}"/>')
    else:
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{primary_d}"/>')
        elems.append(f'<path class="sigil-detail" fill="{accent}" d="{accent_d}"/>')
        if lod == "hero":
            # Quiet seal corner pin
            elems.append(f'<path class="sigil-detail" fill="{ink}" d="{_circle_d(x0 + size - 22, y0 + 22, 6)}"/>')
    return elems


def _build_slit_monogram(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    glyph = str(params.get("glyph", "H")).upper()
    ink = palette["ink"]
    accent = palette["accent"]
    w = max(24.0, min(46.0, round(CANVAS * lp["stroke"] * 1.45, 2)))
    g = max(14.0, min(30.0, round(CANVAS * lp["gap"] * 1.15, 2)))
    r = max(2.0, round(w * lp["corner"] * 0.6, 2))
    x0, y0, x1, y1 = 44.0, 36.0, 212.0, 220.0
    bw, bh = x1 - x0, y1 - y0
    cx, cy = 128.0, 128.0

    elems: List[str] = []
    if glyph == "H":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, w, bh, r)} {_rrect_d(x1 - w, y0, w, bh, r)}"/>')
        bar_w = bw - 2 * w - 2 * g * 0.35
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(cx - bar_w / 2.0, cy - w * 0.45, bar_w, w * 0.9, r)}"/>')
    elif glyph == "O":
        outer = _rrect_d(38, 38, 180, 180, 90)
        inner = _rrect_d(38 + w, 38 + w, 180 - 2 * w, 180 - 2 * w, max(12, 90 - w), ccw=True)
        elems.append(f'<path class="sigil-primary" fill="{ink}" fill-rule="evenodd" d="{outer} {inner}"/>')
        if lod != "micro":
            elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_circle_d(128, 128, max(14, (180 - 2 * w) * 0.24))}"/>')
    elif glyph == "T":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, bw, w, r)}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(cx - w / 2.0, y0 + w + g * 0.7, w, bh - w - g * 0.7, r)}"/>')
    elif glyph == "L":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, w, bh, r)}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(x0 + w + g * 0.7, y1 - w, bw - w - g * 0.7, w, r)}"/>')
    elif glyph == "C":
        outer_r, inner_r = 90.0, 90.0 - w
        d = (
            f"M{sc.fmt_num(128 + outer_r * 0.707)} {sc.fmt_num(128 - outer_r * 0.707)} "
            f"A{sc.fmt_num(outer_r)} {sc.fmt_num(outer_r)} 0 1 0 {sc.fmt_num(128 + outer_r * 0.707)} {sc.fmt_num(128 + outer_r * 0.707)} "
            f"L{sc.fmt_num(128 + inner_r * 0.707)} {sc.fmt_num(128 + inner_r * 0.707)} "
            f"A{sc.fmt_num(inner_r)} {sc.fmt_num(inner_r)} 0 1 1 {sc.fmt_num(128 + inner_r * 0.707)} {sc.fmt_num(128 - inner_r * 0.707)} Z"
        )
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{d}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_circle_d(182, 128, max(15, w * 0.52))}"/>')
    elif glyph == "N":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, w, bh, r)} {_rrect_d(x1 - w, y0, w, bh, r)}"/>')
        diag = _poly_d([(x0 + w * 0.85, y0), (x0 + w * 1.85, y0), (x1 - w * 0.85, y1), (x1 - w * 1.85, y1)])
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{diag}"/>')
    elif glyph == "M":
        mw = min(w * 0.9, 34.0)
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0 - 4, y0, mw, bh, r)} {_rrect_d(x1 - mw + 4, y0, mw, bh, r)}"/>')
        v = _poly_d([(x0 + mw + 4, y0), (cx, y0 + 82), (x1 - mw - 4, y0), (x1 - mw - 4, y0 + 44), (cx, y0 + 126), (x0 + mw + 4, y0 + 44)])
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{v}"/>')
    elif glyph == "A":
        peak_d = _poly_d([(106, y0), (150, y0), (x1 + 6, y1), (x1 - w + 4, y1), (128, y0 + 68), (x0 + w - 4, y1), (x0 - 6, y1)])
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{peak_d}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(96, 152, 64, w * 0.82, r)}"/>')
    elif glyph == "K":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, w, bh, r)}"/>')
        arm1 = _poly_d([(x0 + w + g * 0.6, cy - 8), (x1 - 36, y0), (x1 + 6, y0), (x0 + w + g * 0.6 + 44, cy - 8)])
        arm2 = _poly_d([(x0 + w + g * 0.6, cy + 8), (x0 + w + g * 0.6 + 44, cy + 8), (x1 + 6, y1), (x1 - 36, y1)])
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{arm1}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{arm2}"/>')
    elif glyph == "S":
        h_seg = (bh - 2 * g) / 3.0
        sh = max(24.0, min(w * 0.95, h_seg))
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, bw, sh, r)} {_rrect_d(x0, y1 - sh, bw, sh, r)}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(x0 + 18, cy - sh / 2.0, bw - 36, sh, r)}"/>')
    elif glyph == "E":
        sh = max(26.0, min(w * 0.95, 38.0))
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, bw, sh, r)} {_rrect_d(x0, y1 - sh, bw, sh, r)}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(x0, cy - sh / 2.0, bw * 0.72, sh, r)}"/>')
    elif glyph == "Z":
        sh = max(26.0, min(w * 0.92, 36.0))
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, bw, sh, r)} {_rrect_d(x0, y1 - sh, bw, sh, r)}"/>')
        diag = _poly_d([(x1 - 44, y0 + sh + 8), (x1, y0 + sh + 8), (x0 + 44, y1 - sh - 8), (x0, y1 - sh - 8)])
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{diag}"/>')
    elif glyph == "P":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(x0, y0, w, bh, r)}"/>')
        bowl_outer = _rrect_d(x0 + w + g * 0.55, y0, bw - w - g * 0.55, 114, 57)
        bowl_inner = _rrect_d(x0 + w + g * 0.55 + w * 0.72, y0 + w * 0.72, bw - w - g * 0.55 - w * 1.44, 114 - w * 1.44, max(8, 57 - w * 0.72), ccw=True)
        elems.append(f'<path class="sigil-accent" fill="{accent}" fill-rule="evenodd" d="{bowl_outer} {bowl_inner}"/>')
    elif glyph == "V":
        left = _poly_d([(x0, y0), (x0 + w + 4, y0), (128, y1 - 36), (128, y1), (x0, y0 + 24)])
        right = _poly_d([(x1 - w - 4, y0), (x1, y0), (x1, y0 + 24), (128, y1), (128, y1 - 36)])
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{left}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{right}"/>')
    elif glyph == "X":
        a = _poly_d([(x0, y0), (x0 + 42, y0), (x1, y1), (x1 - 42, y1)])
        b = _poly_d([(x1 - 42, y0), (x1, y0), (x0 + 42, y1), (x0, y1)])
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{a}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{b}"/>')
    else:
        # frame fallback: geometric square frame split by diagonal slit
        outer = _rrect_d(38, 38, 180, 180, 32)
        inner = _rrect_d(38 + w, 38 + w, 180 - 2 * w, 180 - 2 * w, max(8, 32 - w * 0.6), ccw=True)
        elems.append(f'<path class="sigil-primary" fill="{ink}" fill-rule="evenodd" d="{outer} {inner}"/>')
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(128 - w * 0.45, 92, w * 0.9, 72, r)}"/>')

    if lod == "hero" and glyph not in ("O", "frame"):
        elems.append(f'<path class="sigil-detail" fill="{ink}" d="{_circle_d(x1 - 8, y0 + 8, 5)}"/>')
    return elems


def _build_folded_ribbon(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    angle = _snap_angle(float(params.get("fold_angle", 30)), (15, 30, 45))
    ink = palette["ink"]
    accent = palette["accent"]

    # Every diagonal edge uses exact tan(angle) or tan(45°) = 1 for zero near-miss angles.
    slope = math.tan(math.radians(angle))
    half_span = 80.0
    gap = max(12.0, min(22.0, round(CANVAS * lp["gap"] * 0.85, 2)))
    band = max(40.0, min(62.0, round(CANVAS * lp["stroke"] * 2.1, 2)))
    mid_x = 128.0
    lx0 = mid_x - gap * 0.5 - half_span
    lx1 = mid_x - gap * 0.5
    rx0 = mid_x + gap * 0.5
    rx1 = mid_x + gap * 0.5 + half_span
    y_hinge_top = 86.0
    y_drop = half_span * slope

    # Left rising plane (exact +angle top & bottom edges, vertical sides)
    p1 = [
        (lx0, y_hinge_top + y_drop),
        (lx1, y_hinge_top),
        (lx1, y_hinge_top + band),
        (lx0, y_hinge_top + y_drop + band),
    ]
    # Right descending plane (exact -angle top & bottom edges, vertical sides)
    p2 = [
        (rx0, y_hinge_top),
        (rx1, y_hinge_top + y_drop),
        (rx1, y_hinge_top + y_drop + band),
        (rx0, y_hinge_top + band),
    ]
    # Bottom architectural anchor bar with crisp exact 60°/120° mitered right end
    bar_h = max(24.0, round(band * 0.58, 2))
    bar_y = round(y_hinge_top + y_drop + band + gap * 0.75, 2)
    bar_y = min(bar_y, 224.0 - bar_h)
    miter = round(bar_h / math.tan(math.radians(60)), 2)
    p3 = [
        (lx0, bar_y),
        (rx1 - miter, bar_y),
        (rx1, bar_y + bar_h),
        (lx0, bar_y + bar_h),
    ]
    elems = [
        f'<path class="sigil-primary" fill="{ink}" d="{_poly_d(p1)}"/>',
        f'<path class="sigil-accent" fill="{accent}" d="{_poly_d(p2)}"/>',
    ]
    if lod != "micro":
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_poly_d(p3)}"/>')
    if lod == "hero":
        elems.append(f'<path class="sigil-detail" fill="{accent}" d="{_circle_d(mid_x, y_hinge_top - 16, 7)}"/>')
    return elems


def _build_portal_frame(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    inner_offset = max(-0.12, min(0.12, float(params.get("inner_offset", 0.06))))
    opening_ratio = max(0.24, min(0.56, float(params.get("opening_ratio", 0.36))))
    ink = palette["ink"]
    accent = palette["accent"]

    size = 192.0
    x0 = (CANVAS - size) / 2.0
    y0 = (CANVAS - size) / 2.0
    t = max(24.0, min(42.0, round(size * lp["stroke"] * 1.65, 2)))
    r = round(size * lp["corner"], 2)
    ir = max(4.0, round(r - t * 0.6, 2))

    # Open architectural frame (C-portal opening on bottom-right edge)
    open_h = round(size * opening_ratio, 2)
    door_y = y0 + size - open_h - t * 0.35
    outer_d = _rrect_d(x0, y0, size, size, r, ccw=False)
    inner_d = _rrect_d(x0 + t, y0 + t, size - 2 * t, size - 2 * t, ir, ccw=True)
    # Build true U/open-right portal silhouette without white overlay
    f = sc.fmt_num
    right_top_end = max(y0 + r + 8.0, door_y)
    portal_d = (
        f"M{f(x0 + r)} {f(y0)} H{f(x0 + size - r)} "
        f"A{f(r)} {f(r)} 0 0 1 {f(x0 + size)} {f(y0 + r)} "
        f"V{f(right_top_end)} H{f(x0 + size - t)} V{f(y0 + t + ir)} "
        f"A{f(ir)} {f(ir)} 0 0 0 {f(x0 + size - t - ir)} {f(y0 + t)} "
        f"H{f(x0 + t + ir)} A{f(ir)} {f(ir)} 0 0 0 {f(x0 + t)} {f(y0 + t + ir)} "
        f"V{f(y0 + size - t - ir)} A{f(ir)} {f(ir)} 0 0 0 {f(x0 + t + ir)} {f(y0 + size - t)} "
        f"H{f(x0 + size - r)} V{f(y0 + size)} H{f(x0 + r)} "
        f"A{f(r)} {f(r)} 0 0 1 {f(x0)} {f(y0 + size - r)} V{f(y0 + r)} "
        f"A{f(r)} {f(r)} 0 0 1 {f(x0 + r)} {f(y0)} Z"
    )
    if lod == "micro":
        # Clean symmetric-ish bold notch frame for crisp 16px
        _ = outer_d, inner_d
    pillar_w = max(24.0, round(t * 1.05, 2))
    pillar_h = round((size - 2 * t) * 0.66, 2)
    px = round(128.0 + inner_offset * size - pillar_w / 2.0, 2)
    px = max(x0 + t + 14.0, min(x0 + size - t - pillar_w - 6.0, px))
    py = round(128.0 - pillar_h / 2.0 + 4.0, 2)

    elems = [
        f'<path class="sigil-primary" fill="{ink}" d="{portal_d}"/>',
        f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(px, py, pillar_w, pillar_h, min(12.0, pillar_w * lp["corner"] * 1.4))}"/>',
    ]
    if lod == "hero":
        # Quiet pulse dot marking the open light entrance
        elems.append(f'<path class="sigil-detail" fill="{accent}" d="{_circle_d(x0 + size - t / 2.0, y0 + size - t * 0.5, 8)}"/>')
    return elems


def _build_interlock_link(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    ink = palette["ink"]
    accent = palette["accent"]
    w = max(24.0, min(40.0, round(CANVAS * lp["stroke"] * 1.45, 2)))
    gap = max(12.0, min(24.0, round(CANVAS * lp["gap"] * 0.85, 2)))
    r = round(38.0 * (0.65 + lp["corner"]), 2)
    r = max(12.0, min(50.0, r))

    def hook_d(cx: float, cy: float, flip: bool) -> str:
        # Clean U-hook rotated 0° (top-left) or 180° (bottom-right)
        hw, hh = 74.0, 62.0
        x0, y0 = cx - hw, cy - hh
        if not flip:
            ox, oy = x0, y0
            return (
                f"M{sc.fmt_num(ox + r)} {sc.fmt_num(oy)} H{sc.fmt_num(ox + hw * 2 - r)} "
                f"A{sc.fmt_num(r)} {sc.fmt_num(r)} 0 0 1 {sc.fmt_num(ox + hw * 2)} {sc.fmt_num(oy + r)} "
                f"V{sc.fmt_num(oy + hh + 12)} H{sc.fmt_num(ox + hw * 2 - w)} V{sc.fmt_num(oy + r)} "
                f"A{sc.fmt_num(max(6, r - w))} {sc.fmt_num(max(6, r - w))} 0 0 0 {sc.fmt_num(ox + hw * 2 - w - max(6, r - w))} {sc.fmt_num(oy + w)} "
                f"H{sc.fmt_num(ox + w)} V{sc.fmt_num(oy + hh * 1.35)} H{sc.fmt_num(ox)} V{sc.fmt_num(oy + r)} "
                f"A{sc.fmt_num(r)} {sc.fmt_num(r)} 0 0 1 {sc.fmt_num(ox + r)} {sc.fmt_num(oy)} Z"
            )
        ox, oy = cx - hw, cy - hh
        ir = max(6.0, r - w)
        return (
            f"M{sc.fmt_num(ox)} {sc.fmt_num(oy + hh * 0.65)} H{sc.fmt_num(ox + w)} "
            f"V{sc.fmt_num(oy + hh * 2 - r)} "
            f"A{sc.fmt_num(ir)} {sc.fmt_num(ir)} 0 0 0 {sc.fmt_num(ox + w + ir)} {sc.fmt_num(oy + hh * 2 - w)} "
            f"H{sc.fmt_num(ox + hw * 2 - w)} V{sc.fmt_num(oy + hh - 12)} H{sc.fmt_num(ox + hw * 2)} "
            f"V{sc.fmt_num(oy + hh * 2 - r)} "
            f"A{sc.fmt_num(r)} {sc.fmt_num(r)} 0 0 1 {sc.fmt_num(ox + hw * 2 - r)} {sc.fmt_num(oy + hh * 2)} "
            f"H{sc.fmt_num(ox + r)} "
            f"A{sc.fmt_num(r)} {sc.fmt_num(r)} 0 0 1 {sc.fmt_num(ox)} {sc.fmt_num(oy + hh * 2 - r)} Z"
        )

    shift = gap * 0.55 + 14.0
    elems = [
        f'<path class="sigil-primary" fill="{ink}" d="{hook_d(128 - shift * 0.6, 128 - shift, False)}"/>',
        f'<path class="sigil-accent" fill="{accent}" d="{hook_d(128 + shift * 0.6, 128 + shift, True)}"/>',
    ]
    if lod == "hero":
        elems.append(f'<path class="sigil-detail" fill="{ink}" d="{_circle_d(128, 128, max(7, gap * 0.42))}"/>')
    return elems


def _build_keystone_stack(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    slab_count = 2 if lod == "micro" else (2 if int(params.get("slab_count", 3)) <= 2 else 3)
    step = max(0.0, min(0.14, float(params.get("step_offset", 0.08)))) * 180.0
    ink = palette["ink"]
    accent = palette["accent"]

    gap = max(14.0, min(26.0, round(CANVAS * lp["gap"] * 1.15, 2)))
    total_h = 164.0
    slab_h = round((total_h - gap * (slab_count - 1)) / slab_count, 2)
    r = max(6.0, min(slab_h * 0.48, round(slab_h * lp["corner"] * 1.5, 2)))
    y_start = round((CANVAS - total_h) / 2.0, 2)

    elems: List[str] = []
    if slab_count == 2:
        w1, w2 = 176.0, 122.0
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_rrect_d(40 + step, y_start, w2, slab_h, r)}"/>')
        elems.append(f'<path class="sigil-primary" fill="{ink}" d="{_rrect_d(40, y_start + slab_h + gap, w1, slab_h, r)}"/>')
    else:
        widths = [112.0, 152.0, 176.0]
        offsets = [step * 1.4, step * 0.5, 0.0]
        for idx in range(3):
            y = y_start + idx * (slab_h + gap)
            x = 40.0 + offsets[idx]
            cls = "sigil-accent" if idx == 0 else "sigil-primary"
            fill = accent if idx == 0 else ink
            elems.append(f'<path class="{cls}" fill="{fill}" d="{_rrect_d(x, y, widths[idx], slab_h, r)}"/>')
        if lod == "hero":
            elems.append(f'<path class="sigil-detail" fill="{accent}" d="{_circle_d(40 + offsets[0] + widths[0] + 24, y_start + slab_h / 2.0, 10)}"/>')
    return elems


def _build_character_badge(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    lp = _lod_params(params, lod)
    ear_style = str(params.get("ear_style", "cat")).lower()
    expression = str(params.get("expression", "calm")).lower()
    eye_scale = max(0.75, min(1.3, float(params.get("eye_scale", 1.0))))
    ink = palette["ink"]
    accent = palette["accent"]

    hr = max(36.0, min(72.0, round(130.0 * (0.28 + lp["corner"]), 2)))
    head = _rrect_d(44, 72, 168, 134, hr, ccw=False)
    ears: List[str] = []
    if ear_style == "round":
        ears.append(_circle_d(72, 74, 30))
        ears.append(_circle_d(184, 74, 30))
    elif ear_style == "crest":
        ears.append(_poly_d([(102, 76), (128, 30), (154, 76)]))
    else:
        # cat ears — crisp exact 45° / 135° inner diagonals
        ears.append(_poly_d([(56, 104), (66, 36), (110, 80)]))
        ears.append(_poly_d([(200, 104), (190, 36), (146, 80)]))

    er = round((14.0 if lod == "micro" else 12.5) * eye_scale, 2)
    holes: List[str] = [_circle_d(96, 134, er, ccw=True)]
    if expression == "wink" and lod != "micro":
        holes.append(_rrect_d(144, 129, er * 2.1, 10.0, 5.0, ccw=True))
    elif expression == "curious":
        holes.append(_circle_d(160, 128, er * 1.18, ccw=True))
    else:
        holes.append(_circle_d(160, 134, er, ccw=True))

    if lod != "micro":
        # Minimal calm smile notch (evenodd cutout)
        holes.append(_rrect_d(114, 166, 28, 9, 4.5, ccw=True))

    elems = [
        f'<path class="sigil-primary" fill="{ink}" d="{" ".join(ears)}"/>',
        f'<path class="sigil-primary" fill="{ink}" fill-rule="evenodd" d="{head} {" ".join(holes)}"/>',
    ]
    if lod != "micro":
        elems.append(f'<path class="sigil-accent" fill="{accent}" d="{_circle_d(128, 52 if ear_style != "crest" else 30, 11)}"/>')
    return elems


def _build_custom_svg(params: Dict[str, Any], palette: Dict[str, str], lod: str) -> List[str]:
    svg_path = params.get("custom_svg_path", "")
    if not svg_path or not os.path.exists(svg_path):
        return _build_portal_frame(params, palette, lod)
    raw, _ = sc.load_svg(svg_path)
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", raw, re.S)
    body = m.group(1) if m else raw
    body = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
    body = body.replace("currentColor", palette["ink"])
    return [body.strip()]


BUILDERS = {
    "modern-seal": _build_modern_seal,
    "slit-monogram": _build_slit_monogram,
    "folded-ribbon": _build_folded_ribbon,
    "portal-frame": _build_portal_frame,
    "interlock-link": _build_interlock_link,
    "keystone-stack": _build_keystone_stack,
    "character-badge": _build_character_badge,
    "custom-svg": _build_custom_svg,
}


# ---------------------------------------------------------------------------
# SVG assembly (standard / micro / hero / responsive-lod / living)
# ---------------------------------------------------------------------------

def _motion_css(motion: str) -> str:
    if motion == "stamp-settle":
        return (
            "@media (prefers-reduced-motion: no-preference) {"
            ".sigil-root { transform-origin: 128px 128px; animation: sigilStamp 0.65s cubic-bezier(0.22, 1, 0.36, 1) both; }"
            "@keyframes sigilStamp { 0% { opacity: 0.72; transform: scale(0.92) translateY(-4px); } 100% { opacity: 1; transform: scale(1) translateY(0); } }"
            "}"
        )
    if motion == "slit-breathe":
        return (
            "@media (prefers-reduced-motion: no-preference) {"
            ".sigil-accent, .sigil-detail { transform-origin: 128px 128px; animation: sigilBreathe 4.2s ease-in-out infinite; }"
            "@keyframes sigilBreathe { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }"
            "}"
        )
    if motion == "fold-unfold":
        return (
            "@media (prefers-reduced-motion: no-preference) {"
            ".sigil-accent { transform-origin: 128px 128px; animation: sigilFold 0.8s cubic-bezier(0.2, 0.9, 0.3, 1) both; }"
            "@keyframes sigilFold { 0% { opacity: 0.6; transform: translate(-6px, 4px); } 100% { opacity: 1; transform: translate(0, 0); } }"
            "}"
        )
    return ""


def render_svg_mark(dna: Dict[str, Any], lod: str = "standard", living: bool = False) -> str:
    archetype = str(dna.get("archetype", "modern-seal")).lower()
    builder = BUILDERS.get(archetype, _build_modern_seal)
    params = dna.get("params", {})
    palette = dna.get("palette", sc.default_dna()["palette"])
    title = f"{dna.get('name', 'Sigil')} logo"
    offset_y = round(CANVAS * _lod_params(params, lod)["offset_y"], 2)
    elems = builder(params, palette, lod)
    inner = "\n  ".join(elems)
    wrap_open = f'<g class="sigil-root" transform="translate(0 {sc.fmt_num(offset_y)})">' if abs(offset_y) >= 0.2 else '<g class="sigil-root">'
    style_block = ""
    if living:
        css = _motion_css(str(dna.get("motion", "stamp-settle")))
        if css:
            style_block = f"\n  <style>{css}</style>"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
        f'role="img" aria-labelledby="sigil-title">\n'
        f'  <title id="sigil-title">{html.escape(title)}</title>{style_block}\n'
        f'  {wrap_open}\n  {inner}\n  </g>\n'
        f'</svg>\n'
    )


def render_responsive_lod_svg(dna: Dict[str, Any]) -> str:
    archetype = str(dna.get("archetype", "modern-seal")).lower()
    builder = BUILDERS.get(archetype, _build_modern_seal)
    params = dna.get("params", {})
    palette = dna.get("palette", sc.default_dna()["palette"])
    title = f"{dna.get('name', 'Sigil')} responsive logo"
    offset_y = round(CANVAS * _lod_params(params, "standard")["offset_y"], 2)
    tr = f' transform="translate(0 {sc.fmt_num(offset_y)})"' if abs(offset_y) >= 0.2 else ""
    micro = "\n    ".join(builder(params, palette, "micro"))
    standard = "\n    ".join(builder(params, palette, "standard"))
    hero = "\n    ".join(builder(params, palette, "hero"))
    css = (
        ".lod-micro,.lod-hero{display:none}"
        ".lod-standard{display:inline}"
        "@media (max-width:32px){.lod-standard,.lod-hero{display:none}.lod-micro{display:inline}}"
        "@media (min-width:160px){.lod-standard,.lod-micro{display:none}.lod-hero{display:inline}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
        f'role="img" aria-labelledby="sigil-title">\n'
        f'  <title id="sigil-title">{html.escape(title)}</title>\n'
        f'  <style>{css}</style>\n'
        f'  <g class="lod-micro"{tr}>\n    {micro}\n  </g>\n'
        f'  <g class="lod-standard"{tr}>\n    {standard}\n  </g>\n'
        f'  <g class="lod-hero"{tr}>\n    {hero}\n  </g>\n'
        f'</svg>\n'
    )


def forge_all(spec: Dict[str, Any], out_dir: str, parent_dna: Optional[Dict[str, Any]] = None, inheritance: Optional[str] = None) -> Dict[str, str]:
    dna = sc.merge_lineage(spec, parent_dna, mode=inheritance)
    slug = dna["slug"]
    os.makedirs(out_dir, exist_ok=True)
    paths = {
        "hero": os.path.join(out_dir, f"{slug}-hero.svg"),
        "standard": os.path.join(out_dir, f"{slug}-standard.svg"),
        "micro": os.path.join(out_dir, f"{slug}-micro.svg"),
        "responsive_lod": os.path.join(out_dir, f"{slug}-responsive-lod.svg"),
        "living": os.path.join(out_dir, f"{slug}-living.svg"),
        "dna": os.path.join(out_dir, f"{slug}-dna.json"),
        "logo_design_md": os.path.join(out_dir, f"{slug}-LOGO-DESIGN.md"),
    }
    with open(paths["hero"], "w", encoding="utf-8") as fh:
        fh.write(render_svg_mark(dna, lod="hero", living=False))
    with open(paths["standard"], "w", encoding="utf-8") as fh:
        fh.write(render_svg_mark(dna, lod="standard", living=False))
    with open(paths["micro"], "w", encoding="utf-8") as fh:
        fh.write(render_svg_mark(dna, lod="micro", living=False))
    with open(paths["responsive_lod"], "w", encoding="utf-8") as fh:
        fh.write(render_responsive_lod_svg(dna))
    with open(paths["living"], "w", encoding="utf-8") as fh:
        fh.write(render_svg_mark(dna, lod="standard", living=True))
    with open(paths["dna"], "w", encoding="utf-8") as fh:
        json.dump(dna, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(paths["logo_design_md"], "w", encoding="utf-8") as fh:
        fh.write(pf.render_logo_design_md(dna))
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description="Parametric DNA logo forge (zero dependencies)")
    ap.add_argument("--spec", help="Path to concept/brand spec JSON")
    ap.add_argument("--parent-dna", help="Optional parent personal IP brand-dna.json")
    ap.add_argument("--inheritance", choices=["origin", "family", "endorsed", "standalone"], help="Override inheritance mode")
    ap.add_argument("--out-dir", default="out", help="Output directory")
    ap.add_argument("--list-archetypes", action="store_true", help="List available archetypes")
    args = ap.parse_args()

    if args.list_archetypes:
        for k, desc in ARCHETYPES.items():
            print(f"{k:18s} {desc}")
        return 0
    if not args.spec:
        ap.error("--spec is required unless --list-archetypes is passed")

    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    parent = sc.load_dna(args.parent_dna) if args.parent_dna else None
    paths = forge_all(copy.deepcopy(spec), args.out_dir, parent_dna=parent, inheritance=args.inheritance)
    for k, p in paths.items():
        print(f"wrote {k:15s} -> {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
