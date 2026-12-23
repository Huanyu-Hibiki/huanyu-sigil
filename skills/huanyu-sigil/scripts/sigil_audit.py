#!/usr/bin/env python3
from __future__ import annotations

"""Deterministic SVG geometry, WCAG contrast & Anti-AI-Slop auditor."""

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigil_core as sc  # noqa: E402

CLEAN_ANGLES = [0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180]


def audit(
    path: str,
    bg: str = "#FFFFFF",
    dark_bg: str = "#111317",
    allow_lockup_text: bool = False,
) -> Dict[str, Any]:
    findings: List[Dict[str, str]] = []

    def add(level: str, code: str, message: str) -> None:
        findings.append({"level": level, "code": code, "message": message})

    raw, root = sc.load_svg(path)
    counts = sc.element_counts(root)
    vb = sc.view_box(root)
    info: Dict[str, Any] = {"file": os.path.basename(path), "path": path, "bytes": os.path.getsize(path)}

    # --- structure ---
    if not root.get("viewBox"):
        add("WARN", "no-viewbox", 'Missing viewBox: add viewBox="0 0 W H" for predictable scaling.')
    if vb:
        info["viewBox"] = list(vb)
        w, h = vb[2], vb[3]
        info["aspect"] = round(w / h, 3) if h else None
        info["aspect_class"] = sc.aspect_class(info["aspect"])
        if any(abs(v - round(v)) > 1e-6 for v in vb):
            add("INFO", "fractional-viewbox", "viewBox uses fractional values; prefer integer canvas.")
    if (counts.get("text", 0) or counts.get("tspan", 0)) and not allow_lockup_text:
        add("FAIL", "live-text", "Contains <text>: master logo symbols must use pure vector paths (no font dependency).")
    if counts.get("image", 0):
        add("FAIL", "raster-image", "Contains <image> (embedded raster). Master logos must be pure vector.")
    if counts.get("foreignObject", 0):
        add("FAIL", "foreign-object", "Contains <foreignObject> (embedded HTML). Not portable.")
    if counts.get("filter", 0):
        add("WARN", "filter", "Uses SVG <filter> (blur/glow/shadow). Fails in print and weakens form; remove it.")
    if not counts.get("title", 0):
        add("INFO", "no-title", "Missing <title>: add one for accessibility.")
    if re.search(r"\d+\.\d{4,}", raw):
        add("INFO", "precision", "Found 4+ decimal coordinates; round to <= 2 decimals.")
    if counts.get("style", 0):
        add("INFO", "style-block", "Contains <style> block (expected for responsive-lod / living variants).")

    # --- colour & WCAG contrast ---
    colors = sc.collect_colors(root)
    info["colors"] = colors
    grads = counts.get("linearGradient", 0) + counts.get("radialGradient", 0)
    info["gradients"] = grads
    if len(colors) > 3:
        add("WARN", "many-colors", f"{len(colors)} distinct colours (>3 weakens recall and single-colour viability).")
    elif not colors:
        add("WARN", "no-paint", "No visible fill/stroke paint detected.")
    if grads:
        add("WARN", "gradient", f"{grads} gradient(s) detected; keep a flat-colour master.")

    bgc = sc.normalize_color(bg)
    dark_bgc = sc.normalize_color(dark_bg)
    if bgc and colors:
        low_light = [f"{c} ({sc.contrast_ratio(c, bgc):.1f}:1)" for c in colors if sc.contrast_ratio(c, bgc) < 3.0]
        if low_light:
            add("WARN", "low-contrast", f"Low contrast on {bgc}: {', '.join(low_light)} (target >= 3.0:1).")
    if dark_bgc and colors:
        low_dark = [f"{c} ({sc.contrast_ratio(c, dark_bgc):.1f}:1)" for c in colors if sc.contrast_ratio(c, dark_bgc) < 3.0]
        if low_dark:
            add("INFO", "dark-contrast-note", f"Needs dark-mode inversion/lift on {dark_bgc}: {', '.join(low_dark)}.")

    # --- anti-AI-slop checks ---
    geo = sc.document_geometry(root)
    info["anchors"] = geo["anchors"]
    size = max(vb[2], vb[3]) if vb else 256.0

    small_primitives = 0
    for tag in ("circle", "rect", "ellipse"):
        for el in root.iter():
            if sc.local_tag(el.tag) != tag:
                continue
            if tag == "circle":
                r = float(el.get("r", 0) or 0)
                if 0 < r * 2 < size * 0.14:
                    small_primitives += 1
            elif tag == "rect":
                rw = float(el.get("width", 0) or 0)
                rh = float(el.get("height", 0) or 0)
                if 0 < max(rw, rh) < size * 0.14:
                    small_primitives += 1
            elif tag == "ellipse":
                rx = float(el.get("rx", 0) or 0)
                ry = float(el.get("ry", 0) or 0)
                if 0 < max(rx, ry) * 2 < size * 0.14:
                    small_primitives += 1
    if small_primitives >= 10:
        add("WARN", "slop-dot-swarm", f"{small_primitives} small primitives detected (typical AI dot-matrix/particle slop).")

    low_opac = re.findall(r'(?:fill-|stroke-)?opacity\s*[:=]\s*["\']?\s*(0?\.[0-4]\d*|0)\b', raw)
    if len(low_opac) >= 3:
        add("WARN", "slop-opacity-mud", f"{len(low_opac)} low-opacity (<0.5) layers detected; collapses in single-colour/16px.")

    hairlines = [sw for sw in geo["stroke_widths"] if 0 < sw < size * 0.03]
    if hairlines:
        add("WARN", "slop-hairline", f"Thin stroke(s) < 3% of canvas ({min(hairlines):.2f}px on {size:.0f}): vanishes at 16px.")

    if geo["stroke_widths"]:
        add("INFO", "strokes", f"{len(geo['stroke_widths'])} stroked shape(s); consider expanding outlines for print/cutters.")

    # fake white knockouts
    boxes = geo["painted_boxes"]
    canvas_area = (vb[2] * vb[3]) if vb else None
    knock = 0
    for i, (_, bb_w, fill_w) in enumerate(boxes):
        if not fill_w or fill_w == "url" or sc.lightness(fill_w) <= 0.97:
            continue
        for _, bb_c, fill_c in boxes[:i]:
            if fill_c and (fill_c == "url" or sc.lightness(fill_c) <= 0.97):
                inside = (
                    bb_w[0] >= bb_c[0] - 0.5 and bb_w[1] >= bb_c[1] - 0.5
                    and bb_w[2] <= bb_c[2] + 0.5 and bb_w[3] <= bb_c[3] + 0.5
                )
                if inside:
                    area_c = (bb_c[2] - bb_c[0]) * (bb_c[3] - bb_c[1])
                    if not (canvas_area and area_c >= 0.8 * canvas_area):
                        knock += 1
                    break
    if knock:
        add("WARN", "white-knockout", f"{knock} white shape(s) painted atop darker shapes; use fill-rule='evenodd' real holes.")

    # --- geometry health ---
    if info.get("aspect_class") == "square" and geo["anchors"] > 180:
        add("WARN", "slop-complex", f"{geo['anchors']} anchor points on a square symbol (>180). Simplify for 16px recall.")

    near = []
    for ang, length, a, _ in geo["lines"]:
        if length < size * 0.04:
            continue
        closest = min(CLEAN_ANGLES, key=lambda c: abs(c - ang))
        dev = abs(closest - ang)
        if 0.3 < dev <= 3.0:
            near.append(f"{ang:.1f}°→{closest % 180}° @({a[0]:.0f},{a[1]:.0f})")
    if near:
        sample = "; ".join(near[:5])
        add("WARN", "near-miss-angle", f"{len(near)} edge(s) 0.3–3° off clean 15° multiples: {sample}.")

    if vb:
        ref = vb[3] / 32.0 if info.get("aspect_class") in ("wide", "horizontal", "extra-wide") else size / 48.0
        tiny = [bb for bb in geo["subpath_boxes"] if max(bb[2] - bb[0], bb[3] - bb[1]) < ref and (bb[2] - bb[0]) * (bb[3] - bb[1]) > 0]
        if tiny:
            add("WARN", "tiny-detail", f"{len(tiny)} sub-shape(s) smaller than {ref:.1f}px (<1/48 canvas); vanishes at small sizes.")

        bb = geo["bbox"]
        if bb:
            x0, y0, w, h = vb
            left, top = bb[0] - x0, bb[1] - y0
            right, bottom = x0 + w - bb[2], y0 + h - bb[3]
            info["margins"] = {"left": round(left, 1), "right": round(right, 1), "top": round(top, 1), "bottom": round(bottom, 1)}
            tol = max(w, h) * 0.01
            if min(left, right, top, bottom) < -tol:
                add("WARN", "overflow", "Artwork extends outside viewBox and will clip.")
            if abs(left - right) > max(w, h) * 0.04:
                add("INFO", "off-centre-x", f"Horizontal margins differ (L={left:.1f}, R={right:.1f}).")
            if abs(top - bottom) > max(w, h) * 0.04:
                add("INFO", "off-centre-y", f"Vertical margins differ (T={top:.1f}, B={bottom:.1f}).")
            fill_ratio = ((bb[2] - bb[0]) * (bb[3] - bb[1])) / (w * h) if w and h else 0.0
            info["bbox_fill_ratio"] = round(fill_ratio, 3)
            if info.get("aspect_class") == "square" and fill_ratio < 0.32:
                add("INFO", "small-in-canvas", f"Mark occupies only {fill_ratio * 100:.0f}% of canvas.")

    score = 100
    for f in findings:
        score -= {"FAIL": 25, "WARN": 8, "INFO": 1}[f["level"]]
    info["score"] = max(0, score)
    info["findings"] = findings
    return info


def print_report(info: Dict[str, Any]) -> None:
    print(f"\n=== {info['file']} ({info['bytes']} bytes) · score {info['score']}/100 ===")
    if info.get("viewBox"):
        vb = info["viewBox"]
        print(f"viewBox {vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g} · aspect {info.get('aspect')} ({info.get('aspect_class')}) · anchors {info.get('anchors')}")
    print(f"colours ({len(info.get('colors', []))}): {' '.join(info.get('colors', [])) or 'none'}")
    if info.get("margins"):
        m = info["margins"]
        print(f"margins L{m['left']} R{m['right']} T{m['top']} B{m['bottom']} · fill {info.get('bbox_fill_ratio')}")
    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    if not info["findings"]:
        print("✔ clean — zero findings")
    for f in sorted(info["findings"], key=lambda x: order[x["level"]]):
        icon = {"FAIL": "✖", "WARN": "▲", "INFO": "·"}[f["level"]]
        print(f"{icon} {f['level']:4s} [{f['code']}] {f['message']}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit SVG logos for geometry, WCAG contrast & AI-slop patterns")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--bg", default="#FFFFFF", help="Light background hex for WCAG check")
    ap.add_argument("--dark-bg", default="#111317", help="Dark background hex for contrast note")
    ap.add_argument("--allow-lockup-text", action="store_true", help="Allow <text> in draft lockups")
    ap.add_argument("--json", action="store_true", help="Output JSON report")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any FAIL finding exists")
    args = ap.parse_args()

    results = []
    rc = 0
    for p in args.files:
        try:
            r = audit(p, bg=args.bg, dark_bg=args.dark_bg, allow_lockup_text=args.allow_lockup_text)
            results.append(r)
            if args.strict and any(f["level"] == "FAIL" for f in r["findings"]):
                rc = 2
        except Exception as exc:
            results.append({"file": os.path.basename(p), "path": p, "error": str(exc), "score": 0, "findings": [{"level": "FAIL", "code": "parse-error", "message": str(exc)}]})
            rc = 1

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            if "error" in r:
                print(f"\n=== {r['file']}\n✖ parse-error: {r['error']}")
            else:
                print_report(r)
    return rc


if __name__ == "__main__":
    sys.exit(main())
