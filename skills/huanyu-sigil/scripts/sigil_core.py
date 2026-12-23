from __future__ import annotations

"""Shared, zero-dependency core for huanyu-sigil (Python 3.9+ stdlib only).

Provides:
- UTF-8 console setup
- Color parsing, luminance, WCAG contrast, mixing
- SVG parsing, path/primitive geometry sampling (anchors, bbox, angles, colors)
- brand-dna.json schema defaults, validation, and IP->Product lineage merge
- Multi-backend PNG rendering (cairosvg/rsvg-convert/inkscape/resvg/Chrome/qlmanage)
- Pure-stdlib PNG->ICO packing
"""

import base64
import colorsys
import copy
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Sequence, Tuple

sys.dont_write_bytecode = True


def _use_utf8_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


_use_utf8_console()

NAMED_COLORS: Dict[str, str] = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000",
    "blue": "#0000ff", "yellow": "#ffff00", "orange": "#ffa500", "purple": "#800080",
    "gray": "#808080", "grey": "#808080", "silver": "#c0c0c0", "navy": "#000080",
    "teal": "#008080", "maroon": "#800000", "lime": "#00ff00", "aqua": "#00ffff",
    "cyan": "#00ffff", "fuchsia": "#ff00ff", "magenta": "#ff00ff", "olive": "#808000",
    "pink": "#ffc0cb", "brown": "#a52a2a", "gold": "#ffd700", "indigo": "#4b0082",
    "violet": "#ee82ee",
}
HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB_RE = re.compile(r"rgba?\(\s*([\d.]+%?)\s*,\s*([\d.]+%?)\s*,\s*([\d.]+%?)")
SHAPE_TAGS = ("path", "circle", "ellipse", "rect", "polygon", "polyline", "line")
TOKEN_RE = re.compile(r"[MmZzLlHhVvCcSsQqTtAa]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "microsoft-edge", "brave-browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


# ---------------------------------------------------------------------------
# Strings & slugs
# ---------------------------------------------------------------------------

def safe_slug(value: str, fallback: str = "sigil") -> str:
    norm = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
    return slug or fallback


def fmt_num(value: float, digits: int = 2) -> str:
    rounded = round(float(value), digits)
    if abs(rounded) < 1e-9:
        rounded = 0.0
    text = f"{rounded:.{digits}f}".rstrip("0").rstrip(".")
    return text if text and text != "-0" else "0"


# ---------------------------------------------------------------------------
# Colors & WCAG
# ---------------------------------------------------------------------------

def normalize_color(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    v = value.strip().lower()
    if v in ("none", "transparent", "currentcolor", "inherit") or v.startswith("url("):
        return None
    if v.startswith("#"):
        m = HEX_RE.fullmatch(v)
        if m:
            h = m.group(1)
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            return "#" + h
        return None
    if v in NAMED_COLORS:
        return NAMED_COLORS[v]
    m = RGB_RE.match(v)
    if m:
        vals = [
            round(float(comp[:-1]) * 2.55) if comp.endswith("%") else round(float(comp))
            for comp in m.groups()
        ]
        return "#%02x%02x%02x" % tuple(max(0, min(255, c)) for c in vals)
    return None


def hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    norm = normalize_color(hx) or "#000000"
    return (int(norm[1:3], 16), int(norm[3:5], 16), int(norm[5:7], 16))


def rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#%02x%02x%02x" % (
        max(0, min(255, round(r))),
        max(0, min(255, round(g))),
        max(0, min(255, round(b))),
    )


def mix_hex(a: str, b: str, t: float) -> str:
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    t = max(0.0, min(1.0, float(t)))
    return rgb_to_hex(ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


def lightness(hx: str) -> float:
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    return colorsys.rgb_to_hls(r, g, b)[1]


def relative_luminance(hx: str) -> float:
    def chan(c: int) -> float:
        x = c / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hx)
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(a: str, b: str) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def best_text_on(bg: str) -> str:
    return "#ffffff" if contrast_ratio("#ffffff", bg) >= contrast_ratio("#141619", bg) else "#141619"


# ---------------------------------------------------------------------------
# SVG parsing & geometry
# ---------------------------------------------------------------------------

def local_tag(tag: Any) -> str:
    return tag.split("}")[-1] if isinstance(tag, str) else ""


def load_svg(path: str) -> Tuple[str, ET.Element]:
    with open(path, encoding="utf-8", errors="ignore") as fh:
        raw = fh.read()
    root = ET.fromstring(raw)
    return raw, root


def view_box(root: ET.Element) -> Optional[Tuple[float, float, float, float]]:
    vb = root.get("viewBox")
    if vb:
        parts = [p for p in re.split(r"[ ,]+", vb.strip()) if p]
        if len(parts) == 4:
            try:
                vals = [float(p) for p in parts]
                return (vals[0], vals[1], vals[2], vals[3])
            except ValueError:
                return None
    w, h = root.get("width"), root.get("height")
    if w and h:
        wm = re.match(r"([\d.]+)", w.strip())
        hm = re.match(r"([\d.]+)", h.strip())
        if wm and hm:
            return (0.0, 0.0, float(wm.group(1)), float(hm.group(1)))
    return None


def aspect_class(aspect: Optional[float]) -> str:
    if aspect is None:
        return "unknown"
    if aspect < 0.8:
        return "tall"
    if aspect <= 1.25:
        return "square"
    if aspect <= 2.2:
        return "wide"
    if aspect <= 4.5:
        return "horizontal"
    return "extra-wide"


def svg_data_uri(path: str) -> str:
    with open(path, "rb") as fh:
        data = fh.read()
    text = data.decode("utf-8", errors="ignore")
    m = re.search(r"<svg\b[^>]*>", text)
    if m:
        tag = m.group(0)
        has_w = re.search(r'\swidth\s*=\s*"', tag)
        has_h = re.search(r'\sheight\s*=\s*"', tag)
        vb = re.search(r'viewBox\s*=\s*"([^"]+)"', tag)
        if vb and not (has_w and has_h):
            parts = [p for p in re.split(r"[ ,]+", vb.group(1).strip()) if p]
            if len(parts) == 4:
                new_tag = re.sub(r'\s(width|height)\s*=\s*"[^"]*"', "", tag)
                new_tag = new_tag[:-1].rstrip("/") + f' width="{parts[2]}" height="{parts[3]}">'
                data = text.replace(tag, new_tag, 1).encode("utf-8")
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode("ascii")


def style_props(el: ET.Element) -> Dict[str, str]:
    props: Dict[str, str] = {}
    st = el.get("style")
    if st:
        for part in st.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                props[k.strip().lower()] = v.strip()
    return props


def _build_parents(root: ET.Element) -> Dict[ET.Element, ET.Element]:
    return {child: parent for parent in root.iter() for child in parent}


def _in_defs_helper(el: ET.Element, parents: Dict[ET.Element, ET.Element]) -> bool:
    p = parents.get(el)
    while p is not None:
        if local_tag(p.tag) in ("clipPath", "mask", "pattern", "symbol", "marker", "defs"):
            return True
        p = parents.get(p)
    return False


def element_counts(root: ET.Element) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for el in root.iter():
        t = local_tag(el.tag)
        counts[t] = counts.get(t, 0) + 1
    return counts


def _effective_attr(el: ET.Element, name: str, parents: Dict[ET.Element, ET.Element]) -> Optional[str]:
    cur: Optional[ET.Element] = el
    while cur is not None:
        props = style_props(cur)
        if name in props:
            return props[name]
        val = cur.get(name)
        if val is not None:
            return val
        cur = parents.get(cur)
    return None


def collect_colors(root: ET.Element) -> List[str]:
    parents = _build_parents(root)
    colors: List[str] = []
    seen = set()
    for el in root.iter():
        tag = local_tag(el.tag)
        if tag in ("clipPath", "mask", "title", "desc", "metadata", "style"):
            continue
        props = style_props(el)
        if tag == "stop":
            val = props.get("stop-color", el.get("stop-color"))
            norm = normalize_color(val)
            if norm and norm not in seen:
                seen.add(norm)
                colors.append(norm)
            continue
        if tag not in SHAPE_TAGS:
            continue
        if _in_defs_helper(el, parents):
            continue
        fill = _effective_attr(el, "fill", parents)
        stroke = _effective_attr(el, "stroke", parents)
        if fill is None and stroke is None:
            fill = "#000000"
        for raw_val in (fill, stroke):
            norm = normalize_color(raw_val)
            if norm and norm not in seen:
                seen.add(norm)
                colors.append(norm)
    return colors


# 2D affine matrix: (a, b, c, d, e, f)
Matrix = Tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _mul(m1: Matrix, m2: Matrix) -> Matrix:
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    )


def _apply(m: Matrix, x: float, y: float) -> Tuple[float, float]:
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def parse_transform(spec: Optional[str]) -> Matrix:
    if not spec:
        return IDENTITY
    mat = IDENTITY
    for name, args_str in re.findall(r"([a-zA-Z]+)\s*\(([^)]*)\)", spec):
        nums = [float(v) for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", args_str)]
        fn = name.lower()
        if fn == "translate" and nums:
            mat = _mul(mat, (1.0, 0.0, 0.0, 1.0, nums[0], nums[1] if len(nums) > 1 else 0.0))
        elif fn == "scale" and nums:
            sx = nums[0]
            sy = nums[1] if len(nums) > 1 else sx
            mat = _mul(mat, (sx, 0.0, 0.0, sy, 0.0, 0.0))
        elif fn == "rotate" and nums:
            rad = math.radians(nums[0])
            co, si = math.cos(rad), math.sin(rad)
            rot = (co, si, -si, co, 0.0, 0.0)
            if len(nums) >= 3:
                cx, cy = nums[1], nums[2]
                mat = _mul(mat, _mul((1.0, 0.0, 0.0, 1.0, cx, cy), _mul(rot, (1.0, 0.0, 0.0, 1.0, -cx, -cy))))
            else:
                mat = _mul(mat, rot)
        elif fn == "matrix" and len(nums) == 6:
            mat = _mul(mat, (nums[0], nums[1], nums[2], nums[3], nums[4], nums[5]))
    return mat


def _sample_cubic(
    p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], p3: Tuple[float, float], steps: int = 8
) -> List[Tuple[float, float]]:
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def _sample_quad(
    p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], steps: int = 6
) -> List[Tuple[float, float]]:
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0]
        y = mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts


def _sample_arc(
    p0: Tuple[float, float], rx: float, ry: float, phi_deg: float, large: int, sweep: int, p1: Tuple[float, float], steps: int = 12
) -> List[Tuple[float, float]]:
    x1, y1 = p0
    x2, y2 = p1
    if rx == 0 or ry == 0 or (abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9):
        return [p1]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg % 360.0)
    co, si = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p = co * dx + si * dy
    y1p = -si * dx + co * dy
    lam = (x1p**2) / (rx**2) + (y1p**2) / (ry**2)
    if lam > 1.0:
        s = math.sqrt(lam)
        rx *= s
        ry *= s
    num = max(0.0, rx**2 * ry**2 - rx**2 * y1p**2 - ry**2 * x1p**2)
    den = rx**2 * y1p**2 + ry**2 * x1p**2
    coef = math.sqrt(num / den) if den > 1e-12 else 0.0
    if large == sweep:
        coef = -coef
    cxp = coef * (rx * y1p / ry)
    cyp = coef * (-ry * x1p / rx)
    cx = co * cxp - si * cyp + (x1 + x2) / 2.0
    cy = si * cxp + co * cyp + (y1 + y2) / 2.0

    def angle(u: Tuple[float, float], v: Tuple[float, float]) -> float:
        dot = u[0] * v[0] + u[1] * v[1]
        det = u[0] * v[1] - u[1] * v[0]
        return math.atan2(det, dot)

    ux, uy = (x1p - cxp) / rx, (y1p - cyp) / ry
    vx, vy = (-x1p - cxp) / rx, (-y1p - cyp) / ry
    theta1 = angle((1.0, 0.0), (ux, uy))
    dtheta = angle((ux, uy), (vx, vy))
    if not sweep and dtheta > 0:
        dtheta -= 2.0 * math.pi
    elif sweep and dtheta < 0:
        dtheta += 2.0 * math.pi

    pts = []
    for i in range(1, steps + 1):
        t = theta1 + dtheta * (i / steps)
        px = rx * math.cos(t)
        py = ry * math.sin(t)
        pts.append((co * px - si * py + cx, si * px + co * py + cy))
    return pts


def parse_path_d(d: str) -> Tuple[List[List[Tuple[float, float]]], List[Tuple[Tuple[float, float], Tuple[float, float]]], int]:
    """Return (subpath_points, straight_segments, anchor_count)."""
    tokens = TOKEN_RE.findall(d or "")
    subpaths: List[List[Tuple[float, float]]] = []
    lines: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    anchors = 0
    cur_pts: List[Tuple[float, float]] = []
    i = 0
    cmd = ""
    cx = cy = sx = sy = 0.0
    last_ctrl: Optional[Tuple[float, float]] = None
    last_cmd = ""

    def has_num() -> bool:
        return i < len(tokens) and tokens[i][0] not in "MmZzLlHhVvCcSsQqTtAa"

    def num() -> float:
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        if tokens[i][0] in "MmZzLlHhVvCcSsQqTtAa":
            cmd = tokens[i]
            i += 1
        elif not cmd:
            break
        if cmd in ("M", "m"):
            first = True
            while has_num():
                x, y = num(), num()
                if cmd == "m":
                    x, y = cx + x, cy + y
                if first:
                    if cur_pts:
                        subpaths.append(cur_pts)
                    cur_pts = [(x, y)]
                    sx, sy = x, y
                    first = False
                else:
                    lines.append(((cx, cy), (x, y)))
                    cur_pts.append((x, y))
                cx, cy = x, y
                anchors += 1
                last_ctrl = None
                last_cmd = cmd
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("L", "l"):
            while has_num():
                x, y = num(), num()
                if cmd == "l":
                    x, y = cx + x, cy + y
                lines.append(((cx, cy), (x, y)))
                cur_pts.append((x, y))
                cx, cy = x, y
                anchors += 1
                last_ctrl = None
                last_cmd = cmd
        elif cmd in ("H", "h"):
            while has_num():
                x = num()
                if cmd == "h":
                    x += cx
                lines.append(((cx, cy), (x, cy)))
                cur_pts.append((x, cy))
                cx = x
                anchors += 1
                last_ctrl = None
                last_cmd = cmd
        elif cmd in ("V", "v"):
            while has_num():
                y = num()
                if cmd == "v":
                    y += cy
                lines.append(((cx, cy), (cx, y)))
                cur_pts.append((cx, y))
                cy = y
                anchors += 1
                last_ctrl = None
                last_cmd = cmd
        elif cmd in ("C", "c"):
            while has_num():
                x1, y1, x2, y2, x, y = num(), num(), num(), num(), num(), num()
                if cmd == "c":
                    x1, y1 = cx + x1, cy + y1
                    x2, y2 = cx + x2, cy + y2
                    x, y = cx + x, cy + y
                cur_pts.extend(_sample_cubic((cx, cy), (x1, y1), (x2, y2), (x, y)))
                last_ctrl = (x2, y2)
                cx, cy = x, y
                anchors += 1
                last_cmd = cmd
        elif cmd in ("S", "s"):
            while has_num():
                x2, y2, x, y = num(), num(), num(), num()
                if cmd == "s":
                    x2, y2 = cx + x2, cy + y2
                    x, y = cx + x, cy + y
                if last_cmd in ("C", "c", "S", "s") and last_ctrl:
                    x1, y1 = 2 * cx - last_ctrl[0], 2 * cy - last_ctrl[1]
                else:
                    x1, y1 = cx, cy
                cur_pts.extend(_sample_cubic((cx, cy), (x1, y1), (x2, y2), (x, y)))
                last_ctrl = (x2, y2)
                cx, cy = x, y
                anchors += 1
                last_cmd = cmd
        elif cmd in ("Q", "q"):
            while has_num():
                x1, y1, x, y = num(), num(), num(), num()
                if cmd == "q":
                    x1, y1 = cx + x1, cy + y1
                    x, y = cx + x, cy + y
                cur_pts.extend(_sample_quad((cx, cy), (x1, y1), (x, y)))
                last_ctrl = (x1, y1)
                cx, cy = x, y
                anchors += 1
                last_cmd = cmd
        elif cmd in ("T", "t"):
            while has_num():
                x, y = num(), num()
                if cmd == "t":
                    x, y = cx + x, cy + y
                if last_cmd in ("Q", "q", "T", "t") and last_ctrl:
                    x1, y1 = 2 * cx - last_ctrl[0], 2 * cy - last_ctrl[1]
                else:
                    x1, y1 = cx, cy
                cur_pts.extend(_sample_quad((cx, cy), (x1, y1), (x, y)))
                last_ctrl = (x1, y1)
                cx, cy = x, y
                anchors += 1
                last_cmd = cmd
        elif cmd in ("A", "a"):
            while has_num():
                rx, ry, phi, large, sweep, x, y = num(), num(), num(), int(round(num())), int(round(num())), num(), num()
                if cmd == "a":
                    x, y = cx + x, cy + y
                cur_pts.extend(_sample_arc((cx, cy), rx, ry, phi, large, sweep, (x, y)))
                cx, cy = x, y
                anchors += 1
                last_ctrl = None
                last_cmd = cmd
        elif cmd in ("Z", "z"):
            if abs(cx - sx) > 1e-6 or abs(cy - sy) > 1e-6:
                lines.append(((cx, cy), (sx, sy)))
            if cur_pts:
                subpaths.append(cur_pts)
                cur_pts = []
            cx, cy = sx, sy
            last_ctrl = None
            last_cmd = cmd
            cmd = ""
        else:
            break
    if cur_pts:
        subpaths.append(cur_pts)
    return subpaths, lines, anchors


def _bbox_of(pts: Sequence[Tuple[float, float]]) -> Optional[Tuple[float, float, float, float]]:
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _element_geometry(el: ET.Element, mat: Matrix) -> Tuple[List[Tuple[float, float, float, float]], List[Tuple[float, float, Tuple[float, float], Tuple[float, float]]], int]:
    tag = local_tag(el.tag)
    sub_boxes: List[Tuple[float, float, float, float]] = []
    segs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    anchors = 0
    if tag == "path":
        subpaths, raw_lines, anchors = parse_path_d(el.get("d", ""))
        for sp in subpaths:
            tpts = [_apply(mat, x, y) for x, y in sp]
            bb = _bbox_of(tpts)
            if bb:
                sub_boxes.append(bb)
        for a, b in raw_lines:
            segs.append((_apply(mat, *a), _apply(mat, *b)))
    elif tag == "rect":
        x = float(el.get("x", 0) or 0)
        y = float(el.get("y", 0) or 0)
        w = float(el.get("width", 0) or 0)
        h = float(el.get("height", 0) or 0)
        if w > 0 and h > 0:
            corners = [_apply(mat, x, y), _apply(mat, x + w, y), _apply(mat, x + w, y + h), _apply(mat, x, y + h)]
            bb = _bbox_of(corners)
            if bb:
                sub_boxes.append(bb)
            for k in range(4):
                segs.append((corners[k], corners[(k + 1) % 4]))
            anchors = 4
    elif tag in ("circle", "ellipse"):
        cx = float(el.get("cx", 0) or 0)
        cy = float(el.get("cy", 0) or 0)
        if tag == "circle":
            rx = ry = float(el.get("r", 0) or 0)
        else:
            rx = float(el.get("rx", 0) or 0)
            ry = float(el.get("ry", 0) or 0)
        if rx > 0 and ry > 0:
            pts = [_apply(mat, cx + rx * math.cos(k * math.pi / 4), cy + ry * math.sin(k * math.pi / 4)) for k in range(8)]
            bb = _bbox_of(pts)
            if bb:
                sub_boxes.append(bb)
            anchors = 4
    elif tag in ("polygon", "polyline"):
        nums = [float(v) for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", el.get("points", ""))]
        pts = [_apply(mat, nums[k], nums[k + 1]) for k in range(0, len(nums) - 1, 2)]
        bb = _bbox_of(pts)
        if bb:
            sub_boxes.append(bb)
        for k in range(len(pts) - 1):
            segs.append((pts[k], pts[k + 1]))
        if tag == "polygon" and len(pts) > 2:
            segs.append((pts[-1], pts[0]))
        anchors = len(pts)
    elif tag == "line":
        p1 = _apply(mat, float(el.get("x1", 0) or 0), float(el.get("y1", 0) or 0))
        p2 = _apply(mat, float(el.get("x2", 0) or 0), float(el.get("y2", 0) or 0))
        bb = _bbox_of([p1, p2])
        if bb:
            sub_boxes.append(bb)
        segs.append((p1, p2))
        anchors = 2

    lines_out: List[Tuple[float, float, Tuple[float, float], Tuple[float, float]]] = []
    for a, b in segs:
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length > 1e-6:
            ang = math.degrees(math.atan2(dy, dx)) % 180.0
            lines_out.append((ang, length, a, b))
    return sub_boxes, lines_out, anchors


def document_geometry(root: ET.Element) -> Dict[str, Any]:
    subpath_boxes: List[Tuple[float, float, float, float]] = []
    lines: List[Tuple[float, float, Tuple[float, float], Tuple[float, float]]] = []
    painted_boxes: List[Tuple[ET.Element, Tuple[float, float, float, float], Optional[str]]] = []
    stroke_widths: List[float] = []
    anchors = 0
    parents = _build_parents(root)

    def walk(el: ET.Element, mat: Matrix) -> None:
        nonlocal anchors
        tag = local_tag(el.tag)
        if tag in ("clipPath", "mask", "pattern", "symbol", "marker", "defs", "title", "desc", "metadata", "style"):
            return
        cur_mat = _mul(mat, parse_transform(el.get("transform")))
        if tag in SHAPE_TAGS:
            sboxes, slines, sanchors = _element_geometry(el, cur_mat)
            subpath_boxes.extend(sboxes)
            lines.extend(slines)
            anchors += sanchors
            if sboxes:
                minx = min(b[0] for b in sboxes)
                miny = min(b[1] for b in sboxes)
                maxx = max(b[2] for b in sboxes)
                maxy = max(b[3] for b in sboxes)
                fill_raw = _effective_attr(el, "fill", parents)
                if fill_raw is None:
                    fill_norm: Optional[str] = "#000000"
                elif fill_raw.strip().lower().startswith("url("):
                    fill_norm = "url"
                else:
                    fill_norm = normalize_color(fill_raw)
                painted_boxes.append((el, (minx, miny, maxx, maxy), fill_norm))
            stroke_raw = _effective_attr(el, "stroke", parents)
            if stroke_raw and stroke_raw.strip().lower() not in ("none", "transparent"):
                sw_raw = _effective_attr(el, "stroke-width", parents) or "1"
                sw_m = re.match(r"([\d.]+)", sw_raw.strip())
                if sw_m:
                    stroke_widths.append(float(sw_m.group(1)))
        for child in el:
            walk(child, cur_mat)

    walk(root, IDENTITY)
    bbox = None
    if subpath_boxes:
        bbox = (
            min(b[0] for b in subpath_boxes),
            min(b[1] for b in subpath_boxes),
            max(b[2] for b in subpath_boxes),
            max(b[3] for b in subpath_boxes),
        )
    return {
        "bbox": bbox,
        "subpath_boxes": subpath_boxes,
        "lines": lines,
        "anchors": anchors,
        "painted_boxes": painted_boxes,
        "stroke_widths": stroke_widths,
    }


# ---------------------------------------------------------------------------
# Brand DNA schema & lineage merge
# ---------------------------------------------------------------------------

def default_dna() -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "slug": "sigil",
        "name": "Sigil",
        "name_en": "SIGIL",
        "handle": "sigil",
        "tagline": "Clear identity, compiled everywhere",
        "entity_type": "personal-ip",
        "inheritance": "origin",
        "endorsed_by": None,
        "archetype": "modern-seal",
        "params": {
            "corner_ratio": 0.22,
            "stroke_ratio": 0.09,
            "gap_ratio": 0.06,
            "optical_offset_y": -0.01,
            "seal_style": "yang",
            "motif": "arch-gate",
            "glyph": "H",
            "cut_angle_deg": 30,
            "fold_angle": 30,
            "inner_offset": 0.06,
            "opening_ratio": 0.36,
            "slab_count": 3,
            "step_offset": 0.08,
            "ear_style": "cat",
            "expression": "calm",
            "eye_scale": 1.0,
        },
        "palette": {
            "ink": "#141619",
            "accent": "#C84B31",
            "accent_dark": "#E26A50",
            "paper": "#F7F6F2",
            "dark_surface": "#111317",
        },
        "typography": {
            "cjk_font": "Noto Serif SC, Source Han Serif SC, Songti SC, serif",
            "latin_font": "Inter, system-ui, -apple-system, sans-serif",
            "mono_font": "JetBrains Mono, ui-monospace, Menlo, monospace",
        },
        "motion": "stamp-settle",
        "container_style": "squircle",
        "cliche_blacklist": ["四角星", "神经网络点阵", "大脑", "齿轮", "对话框"],
    }


def load_dna(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return validate_dna(data)


def validate_dna(data: Dict[str, Any]) -> Dict[str, Any]:
    merged = default_dna()
    for k, v in data.items():
        if k in ("params", "palette", "typography") and isinstance(v, dict):
            merged[k].update(v)
        else:
            merged[k] = v
    raw_slug = safe_slug(str(merged.get("slug") or ""), "")
    if not raw_slug:
        seed = merged.get("handle") or merged.get("name_en") or merged.get("name") or "sigil"
        raw_slug = safe_slug(str(seed), "sigil")
    merged["slug"] = raw_slug
    for ck in ("ink", "accent", "accent_dark", "paper", "dark_surface"):
        norm = normalize_color(str(merged["palette"].get(ck, "")))
        if norm:
            merged["palette"][ck] = norm.upper()
    return merged


def merge_lineage(child_spec: Dict[str, Any], parent_dna: Optional[Dict[str, Any]], mode: Optional[str] = None) -> Dict[str, Any]:
    child = validate_dna(copy.deepcopy(child_spec))
    eff_mode = (mode or child_spec.get("inheritance") or ("endorsed" if parent_dna else "origin")).lower()
    if eff_mode not in ("origin", "family", "endorsed", "standalone"):
        raise ValueError(f"Unsupported inheritance mode: {eff_mode}")
    child["inheritance"] = eff_mode
    if not parent_dna or eff_mode in ("origin", "standalone"):
        if eff_mode == "standalone":
            child["endorsed_by"] = None
        return child

    parent = validate_dna(parent_dna)
    if eff_mode == "family":
        child["palette"] = copy.deepcopy(parent["palette"])
        child["typography"] = copy.deepcopy(parent["typography"])
        child["container_style"] = parent["container_style"]
        child["motion"] = parent["motion"]
        child["params"]["corner_ratio"] = parent["params"]["corner_ratio"]
        child["endorsed_by"] = parent.get("handle") or parent.get("slug") or parent.get("name")
    elif eff_mode == "endorsed":
        child["palette"]["ink"] = parent["palette"]["ink"]
        child["palette"]["paper"] = parent["palette"]["paper"]
        child["palette"]["dark_surface"] = parent["palette"]["dark_surface"]
        child["container_style"] = parent["container_style"]
        child["params"]["corner_ratio"] = parent["params"]["corner_ratio"]
        child["endorsed_by"] = parent.get("handle") or parent.get("slug") or parent.get("name")
    return child


# ---------------------------------------------------------------------------
# Multi-backend rendering & pure-stdlib ICO writer
# ---------------------------------------------------------------------------

def find_chrome() -> Optional[str]:
    for cand in CHROME_CANDIDATES:
        if os.path.isabs(cand) and os.path.exists(cand):
            return cand
        if not os.path.isabs(cand):
            found = shutil.which(cand)
            if found:
                return found
    return None


def available_backends() -> List[str]:
    out: List[str] = []
    try:
        import cairosvg  # type: ignore  # noqa: F401
        out.append("cairosvg")
    except Exception:
        pass
    for bin_name in ("rsvg-convert", "inkscape", "resvg"):
        if shutil.which(bin_name):
            out.append(bin_name)
    if find_chrome():
        out.append("chrome")
    if shutil.which("qlmanage"):
        out.append("qlmanage")
    return out


def _wrap_svg_for_render(svg_path: str, width: int, height: int, bg: Optional[str] = None, padding: float = 0.0) -> str:
    with open(svg_path, encoding="utf-8", errors="ignore") as fh:
        raw = fh.read()
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw)
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.I)
    m = re.search(r"<svg\b[^>]*>", raw)
    if not m:
        raise ValueError(f"Not an SVG: {svg_path}")
    tag = m.group(0)
    if not re.search(r'\bviewBox\s*=', tag):
        wm = re.search(r'\swidth\s*=\s*"([\d.]+)', tag)
        hm = re.search(r'\sheight\s*=\s*"([\d.]+)', tag)
        if wm and hm:
            tag2 = tag[:-1].rstrip("/") + f' viewBox="0 0 {wm.group(1)} {hm.group(1)}">'
            raw = raw.replace(tag, tag2, 1)
            tag = tag2
    pw, ph = width * padding, height * padding
    new_tag = re.sub(r'\s(width|height|x|y|preserveAspectRatio)\s*=\s*"[^"]*"', "", tag)
    new_tag = (
        new_tag[:-1].rstrip("/")
        + f' x="{pw:g}" y="{ph:g}" width="{width - 2 * pw:g}" height="{height - 2 * ph:g}" preserveAspectRatio="xMidYMid meet">'
    )
    raw = raw.replace(tag, new_tag, 1)
    bg_rect = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f"{bg_rect}{raw}</svg>"
    )


def _render_chrome(svg_file: str, png_path: str, w: int, h: int) -> None:
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("No Chromium browser")
    with open(svg_file, "rb") as fh:
        data = base64.b64encode(fh.read()).decode("ascii")
    page = (
        f"<!doctype html><html><head><style>html,body{{margin:0;padding:0;background:transparent;"
        f"width:{w}px;height:{h}px;overflow:hidden}}img{{display:block;width:{w}px;height:{h}px}}</style></head>"
        f"<body><img src='data:image/svg+xml;base64,{data}'></body></html>"
    )
    tmp = tempfile.mkdtemp()
    try:
        html_file = os.path.join(tmp, "r.html")
        shot = os.path.join(tmp, "shot.png")
        with open(html_file, "w", encoding="utf-8") as fh:
            fh.write(page)
        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", "--use-mock-keychain", "--password-store=basic",
            "--disable-extensions", "--default-background-color=00000000",
            f"--window-size={w},{h}", f"--screenshot={shot}",
            f"--user-data-dir={os.path.join(tmp, 'p')}", "file://" + html_file,
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 40
        last = -1
        while time.time() < deadline:
            if os.path.exists(shot):
                sz = os.path.getsize(shot)
                if sz > 0 and sz == last:
                    break
                last = sz
            if proc.poll() is not None and os.path.exists(shot):
                break
            time.sleep(0.25)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        if not os.path.exists(shot):
            raise RuntimeError("Chrome screenshot produced no PNG")
        shutil.copyfile(shot, png_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _render_qlmanage(svg_path: str, png_path: str, width: int, height: int, bg: Optional[str] = None, padding: float = 0.0) -> None:
    """Render via macOS Quick Look at >= 512px (avoids qlmanage's small-size offset bug), then resize/crop with sips."""
    render_sq = max(512, width, height)
    tmp = tempfile.mkdtemp()
    try:
        sq_svg = os.path.join(tmp, "ql.svg")
        with open(sq_svg, "w", encoding="utf-8") as fh:
            fh.write(_wrap_svg_for_render(svg_path, render_sq, render_sq, bg=bg, padding=padding))
        subprocess.run(
            ["qlmanage", "-t", "-s", str(render_sq), "-o", tmp, sq_svg],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        expected = os.path.join(tmp, "ql.svg.png")
        if not os.path.exists(expected):
            candidates = [f for f in os.listdir(tmp) if f.endswith(".png")]
            if not candidates:
                raise RuntimeError("qlmanage produced no PNG")
            expected = os.path.join(tmp, candidates[0])
        if width == height:
            if render_sq != width and shutil.which("sips"):
                subprocess.run(
                    ["sips", "-z", str(height), str(width), expected, "--out", png_path],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            else:
                shutil.copyfile(expected, png_path)
        elif shutil.which("sips"):
            # Crop centered non-square region matching target aspect ratio, then resize exactly
            if width > height:
                crop_w = render_sq
                crop_h = max(1, round(render_sq * (height / width)))
            else:
                crop_h = render_sq
                crop_w = max(1, round(render_sq * (width / height)))
            cropped = os.path.join(tmp, "cropped.png")
            subprocess.run(
                ["sips", "-c", str(crop_h), str(crop_w), expected, "--out", cropped],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                ["sips", "-z", str(height), str(width), cropped, "--out", png_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        else:
            shutil.copyfile(expected, png_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def render_svg_to_png(
    svg_path: str,
    png_path: str,
    width: int,
    height: Optional[int] = None,
    bg: Optional[str] = None,
    padding: float = 0.0,
) -> Optional[str]:
    h = height if height is not None else width
    backends = available_backends()
    if not backends:
        return None
    os.makedirs(os.path.dirname(os.path.abspath(png_path)), exist_ok=True)
    tmp = tempfile.mkdtemp()
    try:
        wrapped = os.path.join(tmp, "wrapped.svg")
        with open(wrapped, "w", encoding="utf-8") as fh:
            fh.write(_wrap_svg_for_render(svg_path, width, h, bg=bg, padding=padding))
        for b in backends:
            try:
                if b == "cairosvg":
                    import cairosvg  # type: ignore
                    cairosvg.svg2png(url=wrapped, write_to=png_path, output_width=width, output_height=h)
                elif b == "rsvg-convert":
                    subprocess.run(["rsvg-convert", "-w", str(width), "-h", str(h), "-o", png_path, wrapped], check=True)
                elif b == "inkscape":
                    subprocess.run(
                        ["inkscape", wrapped, "--export-type=png", f"--export-filename={png_path}", "-w", str(width), "-h", str(h)],
                        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    )
                elif b == "resvg":
                    subprocess.run(["resvg", "-w", str(width), "-h", str(h), wrapped, png_path], check=True)
                elif b == "chrome":
                    _render_chrome(wrapped, png_path, width, h)
                elif b == "qlmanage":
                    _render_qlmanage(svg_path, png_path, width, h, bg=bg, padding=padding)
                if os.path.exists(png_path) and os.path.getsize(png_path) > 0:
                    return b
            except Exception:
                continue
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_ico(png_entries: Sequence[Tuple[int, bytes]], ico_path: str) -> None:
    """Pack PNG frames [(size, png_bytes), ...] into a standard multi-size .ico file."""
    count = len(png_entries)
    if count == 0:
        raise ValueError("No PNG entries provided for ICO")
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + 16 * count
    directory = bytearray()
    payload = bytearray()
    for size, data in png_entries:
        bsize = 0 if size >= 256 else int(size)
        directory.extend(struct.pack("<BBBBHHII", bsize, bsize, 0, 0, 1, 32, len(data), offset))
        payload.extend(data)
        offset += len(data)
    os.makedirs(os.path.dirname(os.path.abspath(ico_path)), exist_ok=True)
    with open(ico_path, "wb") as fh:
        fh.write(header)
        fh.write(directory)
        fh.write(payload)
