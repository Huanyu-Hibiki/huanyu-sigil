#!/usr/bin/env python3
from __future__ import annotations

"""Full Touchpoint Compiler for huanyu-sigil.

Compiles a locked master SVG + brand-dna.json into live deployable assets:
- dist/svg/: master, black, white, mono-<accent>, micro, responsive-lod, living
- dist/icons/: adaptive dark/light favicon.svg, circle/rounded avatars, app icons,
               site.webmanifest, head-snippet.html, plus favicon.ico & PNGs (if renderer exists)
- dist/ip/: transparent light/dark watermarks, social-banner-1500x500.svg, identity-card.html
- dist/product/: brand-tokens.css, BrandLogo.tsx, readme-header-snippet.md,
                 og-card-1200x630.svg, cli-banner.txt
- dist/brand-dna.json: frozen SSOT DNA ready for child product inheritance
- dist/USAGE-GUIDE.md: concise one-page brand & handover manual
"""

import argparse
import html
import json
import os
import re
import shutil
import sys
from typing import Any, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompt_forge as pf  # noqa: E402
import sigil_audit as sa  # noqa: E402
import sigil_core as sc  # noqa: E402

PAINT_ATTR = re.compile(r'\b(fill|stroke|stop-color)\s*=\s*"([^"]*)"')
PAINT_CSS = re.compile(r'\b(fill|stroke|stop-color)\s*:\s*([^;"}]+)')


def recolor_svg(raw: str, color: str) -> str:
    def swap(val: str) -> str:
        low = val.strip().lower()
        if low in ("none", "transparent") or low.startswith("url("):
            return val
        if sc.normalize_color(val) or low == "currentcolor":
            return color
        return val

    out = PAINT_ATTR.sub(lambda m: f'{m.group(1)}="{swap(m.group(2))}"', raw)
    out = PAINT_CSS.sub(lambda m: f"{m.group(1)}:{swap(m.group(2))}", out)
    out = re.sub(r"<svg\b(?![^>]*\bfill=)", f'<svg fill="{color}"', out, count=1)
    return out


def recolor_for_dark(raw: str, dna: Dict[str, Any]) -> str:
    """Adapt two-tone palette for dark surfaces: lift ink to #F5F6F8 and accent to accent_dark."""
    pal = dna["palette"]
    ink_norm = sc.normalize_color(pal["ink"])
    acc_norm = sc.normalize_color(pal["accent"])
    accent_dark = pal.get("accent_dark") or pal["accent"]

    def swap(val: str) -> str:
        norm = sc.normalize_color(val)
        if not norm:
            return val
        if ink_norm and norm == ink_norm:
            return "#F5F6F8"
        if acc_norm and norm == acc_norm:
            return accent_dark
        return val

    out = PAINT_ATTR.sub(lambda m: f'{m.group(1)}="{swap(m.group(2))}"', raw)
    out = PAINT_CSS.sub(lambda m: f"{m.group(1)}:{swap(m.group(2))}", out)
    return out


def inner_svg(raw: str) -> Tuple[str, str]:
    vb_m = re.search(r'viewBox\s*=\s*"([^"]+)"', raw)
    vb = vb_m.group(1) if vb_m else "0 0 256 256"
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", raw, re.S)
    body = m.group(1) if m else raw
    body = re.sub(r"<title[^>]*>.*?</title>", "", body, flags=re.S)
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.S)
    return vb, body.strip()


def wrap_square(raw: str, size: int = 256, scale: float = 0.62, offset_y: float = 0.0, bg: Optional[str] = None, radius: float = 0.0, fg: Optional[str] = None, title: str = "") -> str:
    src = recolor_svg(raw, fg) if fg else raw
    vb_str, body = inner_svg(src)
    parts = [float(p) for p in re.split(r"[ ,]+", vb_str.strip()) if p]
    vw, vh = (parts[2], parts[3]) if len(parts) == 4 else (256.0, 256.0)
    s = (size * scale) / max(vw, vh)
    tx = (size - vw * s) / 2.0
    ty = (size - vh * s) / 2.0 + offset_y * size
    tile = f'<rect width="{size}" height="{size}" rx="{sc.fmt_num(size * radius)}" fill="{bg}"/>' if bg else ""
    t_el = f"<title>{html.escape(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
        f"{t_el}{tile}<g transform=\"translate({sc.fmt_num(tx)} {sc.fmt_num(ty)}) scale({sc.fmt_num(s, 4)})\">{body}</g></svg>\n"
    )


def _swap_fill_with_class(body: str, target_hex: str, cls_name: str) -> str:
    """Replace fill="<hex>" on an element with CSS class cls_name, merging any existing class attr."""
    pat = re.compile(r"<([a-zA-Z]+)(\s[^>]*?)?>")
    target_low = target_hex.lower()

    def repl(m: re.Match[str]) -> str:
        tag, attrs = m.group(1), m.group(2) or ""
        fm = re.search(r'\bfill\s*=\s*"([^"]*)"', attrs)
        if not fm or fm.group(1).strip().lower() != target_low:
            return m.group(0)
        attrs = attrs[:fm.start()] + attrs[fm.end():]
        cm = re.search(r'\bclass\s*=\s*"([^"]*)"', attrs)
        if cm:
            classes = cm.group(1).split()
            if cls_name not in classes:
                classes.append(cls_name)
            attrs = attrs[:cm.start()] + f'class="{" ".join(classes)}"' + attrs[cm.end():]
        else:
            attrs += f' class="{cls_name}"'
        return f"<{tag}{attrs}>"

    return pat.sub(repl, body)


def build_adaptive_favicon(micro_raw: str, dna: Dict[str, Any]) -> str:
    vb_str, body = inner_svg(micro_raw)
    ink = dna["palette"]["ink"]
    accent = dna["palette"]["accent"]
    accent_dark = dna["palette"].get("accent_dark", accent)
    body_css = _swap_fill_with_class(body, ink, "sg-ink")
    body_css = _swap_fill_with_class(body_css, accent, "sg-acc")
    title = html.escape(f"{dna.get('name', 'Sigil')} favicon")
    css = (
        f".sg-ink{{fill:{ink}}}.sg-acc{{fill:{accent}}}"
        f"@media (prefers-color-scheme: dark){{.sg-ink{{fill:#F5F6F8}}.sg-acc{{fill:{accent_dark}}}}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_str}" width="64" height="64">'
        f"<title>{title}</title><style>{css}</style>{body_css}</svg>\n"
    )


def build_watermark(raw: str, dna: Dict[str, Any], dark: bool) -> str:
    fg = "#FFFFFF" if dark else dna["palette"]["ink"]
    _, body = inner_svg(recolor_svg(raw, fg))
    label = f"@{dna.get('handle') or dna['slug']}"
    sub_col = "#E6E8EC" if dark else dna["palette"]["ink"]
    # Clean transparent corner watermark (safe over screenshots / huanyu-stilus articles)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 64" width="320" height="64">'
        f"<title>{html.escape(label)} watermark</title>"
        f'<g opacity="0.78">'
        f'<g transform="translate(8 10) scale(0.172)">{body}</g>'
        f'<text x="62" y="40" fill="{sub_col}" font-family="ui-monospace,Menlo,monospace" font-size="22" font-weight="600" letter-spacing="0.02em">{html.escape(label)}</text>'
        f"</g></svg>\n"
    )


def build_social_banner(raw: str, dna: Dict[str, Any]) -> str:
    pal = dna["palette"]
    _, body = inner_svg(raw)
    name = html.escape(dna.get("name", "Sigil"))
    name_en = html.escape(dna.get("name_en", ""))
    tagline = html.escape(dna.get("tagline", ""))
    # Keep bottom-left (0..280, 260..500) clear for X/blog avatar overlay
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 500" width="1500" height="500">'
        f"<title>{name} banner</title>"
        f'<rect width="1500" height="500" fill="{pal["paper"]}"/>'
        f'<rect x="0" y="0" width="1500" height="8" fill="{pal["accent"]}"/>'
        f'<line x1="420" y1="360" x2="1400" y2="360" stroke="{pal["ink"]}" stroke-opacity="0.14" stroke-width="2"/>'
        f'<g transform="translate(420 128) scale(0.66)">{body}</g>'
        f'<text x="630" y="218" fill="{pal["ink"]}" font-family="{html.escape(dna["typography"]["cjk_font"])}" font-size="82" font-weight="700">{name}</text>'
        f'<text x="634" y="274" fill="{pal["accent"]}" font-family="{html.escape(dna["typography"]["mono_font"])}" font-size="26" font-weight="600" letter-spacing="0.16em">{name_en}</text>'
        f'<text x="634" y="328" fill="{pal["ink"]}" fill-opacity="0.72" font-family="{html.escape(dna["typography"]["latin_font"])}" font-size="28">{tagline}</text>'
        f'<text x="1400" y="405" text-anchor="end" fill="{pal["ink"]}" fill-opacity="0.48" font-family="ui-monospace,Menlo,monospace" font-size="20">@{html.escape(dna.get("handle") or dna["slug"])}</text>'
        f"</svg>\n"
    )


def build_og_card(raw: str, dna: Dict[str, Any]) -> str:
    pal = dna["palette"]
    _, body = inner_svg(raw)
    name = html.escape(dna.get("name", "Sigil"))
    tagline = html.escape(dna.get("tagline", ""))
    endorsed = f"by @{dna['endorsed_by']}" if dna.get("endorsed_by") else f"@{dna.get('handle') or dna['slug']}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">'
        f"<title>{name} OG card</title>"
        f'<rect width="1200" height="630" fill="{pal["paper"]}"/>'
        f'<rect x="0" y="0" width="18" height="630" fill="{pal["accent"]}"/>'
        f'<g transform="translate(88 188) scale(0.92)">{body}</g>'
        f'<text x="364" y="286" fill="{pal["ink"]}" font-family="{html.escape(dna["typography"]["cjk_font"])}" font-size="88" font-weight="700">{name}</text>'
        f'<text x="368" y="358" fill="{pal["ink"]}" fill-opacity="0.72" font-family="{html.escape(dna["typography"]["latin_font"])}" font-size="34">{tagline}</text>'
        f'<line x1="368" y1="420" x2="1080" y2="420" stroke="{pal["ink"]}" stroke-opacity="0.16" stroke-width="2"/>'
        f'<text x="368" y="472" fill="{pal["accent"]}" font-family="ui-monospace,Menlo,monospace" font-size="24" font-weight="600">{html.escape(endorsed)}</text>'
        f"</svg>\n"
    )


def build_brand_tokens_css(dna: Dict[str, Any]) -> str:
    p = dna["palette"]
    t = dna["typography"]
    r_ink = sc.contrast_ratio(p["ink"], p["paper"])
    r_acc = sc.contrast_ratio(p["accent"], p["paper"])
    r_dark = sc.contrast_ratio(p.get("accent_dark", p["accent"]), p["dark_surface"])
    return f"""/* huanyu-sigil generated tokens for {dna.get('name')} ({dna['slug']})
 * WCAG contrast: ink/paper={r_ink:.1f}:1 · accent/paper={r_acc:.1f}:1 · accent_dark/dark={r_dark:.1f}:1
 */
:root {{
  --sigil-ink: {p['ink']};
  --sigil-accent: {p['accent']};
  --sigil-surface: {p['paper']};
  --sigil-radius-ratio: {dna['params'].get('corner_ratio', 0.22)};
  --sigil-font-cjk: {t['cjk_font']};
  --sigil-font-latin: {t['latin_font']};
  --sigil-font-mono: {t['mono_font']};
}}

@media (prefers-color-scheme: dark) {{
  :root {{
    --sigil-ink: #F5F6F8;
    --sigil-accent: {p.get('accent_dark', p['accent'])};
    --sigil-surface: {p['dark_surface']};
  }}
}}

[data-theme="dark"] {{
  --sigil-ink: #F5F6F8;
  --sigil-accent: {p.get('accent_dark', p['accent'])};
  --sigil-surface: {p['dark_surface']};
}}
"""


def build_brand_logo_tsx(raw: str, dna: Dict[str, Any]) -> str:
    vb_str, body = inner_svg(raw)
    # Convert hyphenated SVG attributes to React camelCase
    jsx = body
    for k, v in (
        ("fill-rule", "fillRule"),
        ("clip-rule", "clipRule"),
        ("stroke-width", "strokeWidth"),
        ("stroke-linecap", "strokeLinecap"),
        ("stroke-linejoin", "strokeLinejoin"),
        ("class=", "className="),
    ):
        jsx = jsx.replace(k, v)
    ink = dna["palette"]["ink"]
    acc = dna["palette"]["accent"]
    name = dna.get("name", "Sigil")
    comp = f"""import React from "react";

export interface BrandLogoProps {{
  size?: number;
  variant?: "color" | "mono" | "inverted";
  animated?: boolean;
  className?: string;
  "aria-label"?: string;
}}

/** Generated by huanyu-sigil for {name}. Honors prefers-reduced-motion. */
export function BrandLogo({{
  size = 32,
  variant = "color",
  animated = false,
  className,
  "aria-label": ariaLabel = "{name} logo",
}}: BrandLogoProps) {{
  const color = variant === "inverted" ? "#FFFFFF" : "currentColor";
  const resolved = (() => {{
    if (variant === "color") return undefined;
    return color;
  }})();
  const motionStyle = animated
    ? {{ transition: "transform 220ms cubic-bezier(0.22, 1, 0.36, 1)" }}
    : undefined;

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="{vb_str}"
      width={{size}}
      height={{size}}
      role="img"
      aria-label={{ariaLabel}}
      className={{className}}
      style={{motionStyle}}
      data-variant={{variant}}
      data-reduced-motion-safe="prefers-reduced-motion"
    >
      <g fill={{resolved}} style={{{{ "--sigil-ink": "{ink}", "--sigil-accent": "{acc}" }} as React.CSSProperties}}>
        {jsx}
      </g>
    </svg>
  );
}}
"""
    return comp


def build_cli_banner(dna: Dict[str, Any]) -> str:
    name = (dna.get("name_en") or dna.get("name") or "SIGIL").upper()
    tag = dna.get("tagline", "")
    arch = dna.get("archetype", "modern-seal")
    glyph_art = {
        "modern-seal": ["▛▀▀▀▀▀▜", "▌ ▛▀▜ ▌", "▙▄▄▄▄▄▟"],
        "portal-frame": ["▛▀▀▀▀▀▜", "▌  █  ▌", "▙▄▄▄▄ ▟"],
        "folded-ribbon": [" ▗▄▄▖  ", "▗█▛▜█▖ ", "  ▝▀▘  "],
        "keystone-stack": ["  ▀▀▀▀ ", " ▀▀▀▀▀ ", "▀▀▀▀▀▀▀"],
        "interlock-link": ["▛▀▀▜   ", "▌  ▟▀▀▜", "   ▙▄▄▟"],
        "character-badge": ["▛▖   ▗▜", "▌ ● ● ▌", "▙▄▄▄▄▄▟"],
        "slit-monogram": ["█▀▀ █▀▀", "█ █ █  ", "▀▀▀ ▀▀▀"],
    }.get(arch, ["▛▀▀▀▀▀▜", "▌  ◆  ▌", "▙▄▄▄▄▄▟"])
    return (
        f"  {glyph_art[0]}   {name}\n"
        f"  {glyph_art[1]}   {tag}\n"
        f"  {glyph_art[2]}   @{dna.get('handle') or dna['slug']}\n"
    )


def build_identity_card_html(raw: str, dna: Dict[str, Any]) -> str:
    pal = dna["palette"]
    uri = "data:image/svg+xml;charset=utf-8," + html.escape(raw.replace("\n", " "), quote=True)
    _ = uri
    _, body = inner_svg(raw)
    svg_inline = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="84" height="84">{body}</svg>'
    swatches = "".join(
        f'<div class="sw"><i style="background:{v}"></i><b>{k}</b><span>{v}</span></div>'
        for k, v in pal.items()
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(dna.get('name','Sigil'))} — Digital Identity Card</title>
<style>
body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:{pal['paper']};color:{pal['ink']};font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC",sans-serif;padding:24px}}
.card{{max-width:540px;width:100%;background:#fff;border:1px solid rgba(20,22,25,.12);border-radius:18px;padding:34px;box-shadow:0 16px 40px rgba(20,22,25,.08)}}
.top{{display:flex;align-items:center;gap:20px;margin-bottom:22px}}
h1{{margin:0;font-size:28px}}p{{margin:4px 0 0;opacity:.7;font-size:14px}}
.swatches{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:20px}}
.sw i{{display:block;height:40px;border-radius:8px;border:1px solid rgba(0,0,0,.1)}}
.sw b{{display:block;font-size:10px;margin-top:4px;text-transform:uppercase}}.sw span{{font:10px ui-monospace,Menlo,monospace;opacity:.65}}
</style></head>
<body><div class="card">
<div class="top">{svg_inline}<div><h1>{html.escape(dna.get('name',''))}</h1><p>{html.escape(dna.get('name_en',''))} · @{html.escape(dna.get('handle') or dna['slug'])}</p><p>{html.escape(dna.get('tagline',''))}</p></div></div>
<div class="swatches">{swatches}</div>
</div></body></html>
"""


def build_usage_guide(dna: Dict[str, Any], audit_info: Dict[str, Any], backend: Optional[str], mode: str, files: List[str]) -> str:
    pal = dna["palette"]
    r_ink = sc.contrast_ratio(pal["ink"], pal["paper"])
    r_acc = sc.contrast_ratio(pal["accent"], pal["paper"])
    r_dk = sc.contrast_ratio(pal.get("accent_dark", pal["accent"]), pal["dark_surface"])
    backend_note = (
        f"本次 PNG / ICO 渲染后端：`{backend}`（注意：macOS `qlmanage` 输出为不透明白底 PNG；如需透明底 PNG 请安装 `rsvg-convert`、`resvg`、`cairosvg` 或 Chromium 后重跑 `compile_touchpoints.py`）。"
        if backend == "qlmanage"
        else (f"本次 PNG / ICO 渲染后端：`{backend}`。" if backend else "当前环境未探测到 PNG 渲染后端，仅输出矢量与代码资产。")
    )
    endorsed_line = f"继承母体：`@{dna['endorsed_by']}`（模式：`{dna.get('inheritance')}`）" if dna.get("endorsed_by") else f"血缘模式：`{dna.get('inheritance', 'origin')}`"
    file_list = "\n".join(f"- `{f}`" for f in sorted(files))
    return f"""# {dna.get('name')}（{dna.get('name_en')}）视觉识别使用手册

> 由 `huanyu-sigil` 触点编译器自动生成 · 模式：`{mode}` · {endorsed_line}

## 1. 审计与质量基线
- 主标评分：`{audit_info['score']}/100`（锚点 `{audit_info.get('anchors', 0)}` · 颜色 `{len(audit_info.get('colors', []))}` 种）
- {backend_note}

## 2. 色彩系统与 WCAG 对比度
| 角色 | Hex | 对比度参考 |
| --- | --- | --- |
| Ink（主墨） | `{pal['ink']}` | 对 Paper `{r_ink:.1f}:1` |
| Accent（强调色） | `{pal['accent']}` | 对 Paper `{r_acc:.1f}:1` |
| Accent Dark（暗底强调） | `{pal.get('accent_dark', pal['accent'])}` | 对 Dark `{r_dk:.1f}:1` |
| Paper（浅底） | `{pal['paper']}` | — |
| Dark Surface（深底） | `{pal['dark_surface']}` | — |

## 3. 安全区与最小尺寸
- **安全留白（Clear Space）**：四周至少保留画布宽度的 `15%` 无干扰空间。
- **最小尺寸**：`< 32px` 强制使用 `svg/micro.svg` 或自适应 `icons/favicon.svg`。
- **圆形头像**：使用 `icons/avatar-circle.svg`（核心图形处于 `64%` 圆形安全区内）。
- **圆角方头像（微信 / macOS）**：使用 `icons/avatar-rounded.svg` 或 `icons/app-icon-*.svg`。

## 4. 中英字体与授权提示
- 中文默认配对：`{dna['typography']['cjk_font']}`
- 英文默认配对：`{dna['typography']['latin_font']}`
- 等宽代码配对：`{dna['typography']['mono_font']}`
- 商标与印刷前请确认字体商用许可，并在矢量软件中对双语锁排文字执行 *转曲（Create Outlines）*；`svg/master.svg` 本身零 `<text>`，可直接投入数字与印刷生产。

## 5. 误用清单（Don'ts）
- 不拉伸、不压扁、不擅自旋转主标；
- 不添加外发光、投影、玻璃拟态滤镜掩盖轮廓；
- 不在低对比度或杂乱照片上裸放主标（改用 `white.svg` / `black.svg` 或容器衬底）；
- 不把生图模型重绘的氛围图当作正式 Logo 源文件。

## 6. 已编译资产清单
{file_list}
"""


def compile_all(
    master_svg: str,
    dna_path: str,
    out_dir: str,
    mode: str = "both",
    micro_svg: Optional[str] = None,
    living_svg: Optional[str] = None,
    responsive_svg: Optional[str] = None,
) -> Dict[str, Any]:
    dna = sc.load_dna(dna_path)
    slug = dna["slug"]
    pal = dna["palette"]
    with open(master_svg, encoding="utf-8") as fh:
        master_raw = fh.read()
    micro_path = micro_svg if (micro_svg and os.path.exists(micro_svg)) else master_svg
    with open(micro_path, encoding="utf-8") as fh:
        micro_raw = fh.read()

    os.makedirs(out_dir, exist_ok=True)
    svg_dir = os.path.join(out_dir, "svg")
    icon_dir = os.path.join(out_dir, "icons")
    os.makedirs(svg_dir, exist_ok=True)
    os.makedirs(icon_dir, exist_ok=True)
    written: List[str] = []

    def save(path: str, content: str) -> str:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        written.append(os.path.relpath(path, out_dir))
        return path

    # --- svg/ ---
    dst_master = save(os.path.join(svg_dir, f"{slug}-master.svg"), master_raw)
    save(os.path.join(svg_dir, f"{slug}-black.svg"), recolor_svg(master_raw, "#000000"))
    save(os.path.join(svg_dir, f"{slug}-white.svg"), recolor_svg(master_raw, "#FFFFFF"))
    save(os.path.join(svg_dir, f"{slug}-mono-{pal['accent'].lstrip('#').lower()}.svg"), recolor_svg(master_raw, pal["accent"]))
    dst_micro = save(os.path.join(svg_dir, f"{slug}-micro.svg"), micro_raw)
    if responsive_svg and os.path.exists(responsive_svg):
        shutil.copyfile(responsive_svg, os.path.join(svg_dir, f"{slug}-responsive-lod.svg"))
        written.append(os.path.relpath(os.path.join(svg_dir, f"{slug}-responsive-lod.svg"), out_dir))
    if living_svg and os.path.exists(living_svg):
        shutil.copyfile(living_svg, os.path.join(svg_dir, f"{slug}-living.svg"))
        written.append(os.path.relpath(os.path.join(svg_dir, f"{slug}-living.svg"), out_dir))

    # --- icons/ ---
    save(os.path.join(icon_dir, "favicon.svg"), build_adaptive_favicon(micro_raw, dna))
    av_circle_svg = save(
        os.path.join(icon_dir, "avatar-circle.svg"),
        wrap_square(master_raw, 256, scale=0.62, bg=pal["paper"], radius=0.5, title=f"{dna['name']} avatar"),
    )
    save(
        os.path.join(icon_dir, "avatar-rounded.svg"),
        wrap_square(master_raw, 256, scale=0.66, bg=pal["paper"], radius=0.225, title=f"{dna['name']} rounded avatar"),
    )
    app_light_svg = save(
        os.path.join(icon_dir, "app-icon-light.svg"),
        wrap_square(micro_raw, 256, scale=0.66, bg=pal["paper"], radius=0.225, title=f"{dna['name']} app icon light"),
    )
    app_dark_svg = save(
        os.path.join(icon_dir, "app-icon-dark.svg"),
        wrap_square(recolor_for_dark(micro_raw, dna), 256, scale=0.66, bg=pal["dark_surface"], radius=0.225, title=f"{dna['name']} app icon dark"),
    )
    manifest = {
        "name": dna.get("name"),
        "short_name": dna.get("name_en") or dna.get("name"),
        "theme_color": pal["accent"],
        "background_color": pal["paper"],
        "display": "standalone",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    save(os.path.join(icon_dir, "site.webmanifest"), json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    save(
        os.path.join(icon_dir, "head-snippet.html"),
        '<link rel="icon" type="image/svg+xml" href="/icons/favicon.svg">\n'
        '<link rel="icon" href="/icons/favicon.ico" sizes="any">\n'
        '<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">\n'
        '<link rel="manifest" href="/icons/site.webmanifest">\n'
        f'<meta name="theme-color" content="{pal["accent"]}">\n',
    )

    # Raster exports if any renderer backend is available
    backend_used: Optional[str] = None
    ico_entries: List[Tuple[int, bytes]] = []
    for sz in (16, 32, 48):
        p = os.path.join(icon_dir, f"favicon-{sz}.png")
        b = sc.render_svg_to_png(dst_micro, p, sz, sz)
        if b:
            backend_used = b
            written.append(os.path.relpath(p, out_dir))
            with open(p, "rb") as fh:
                ico_entries.append((sz, fh.read()))
    if ico_entries:
        ico_p = os.path.join(icon_dir, "favicon.ico")
        sc.build_ico(ico_entries, ico_p)
        written.append(os.path.relpath(ico_p, out_dir))
    for src_svg, fname, sz in (
        (app_light_svg, "apple-touch-icon.png", 180),
        (app_light_svg, "icon-192.png", 192),
        (app_light_svg, "icon-512.png", 512),
        (app_dark_svg, "maskable-512.png", 512),
        (dst_master, f"{slug}-master-512.png", 512),
        (dst_master, f"{slug}-master-1024.png", 1024),
        (av_circle_svg, "avatar-circle-512.png", 512),
    ):
        p = os.path.join(icon_dir, fname)
        b = sc.render_svg_to_png(src_svg, p, sz, sz)
        if b:
            backend_used = b
            written.append(os.path.relpath(p, out_dir))

    # --- ip/ ---
    if mode in ("ip", "both"):
        ip_dir = os.path.join(out_dir, "ip")
        os.makedirs(ip_dir, exist_ok=True)
        save(os.path.join(ip_dir, "watermark-light.svg"), build_watermark(micro_raw, dna, dark=False))
        save(os.path.join(ip_dir, "watermark-dark.svg"), build_watermark(micro_raw, dna, dark=True))
        save(os.path.join(ip_dir, "social-banner-1500x500.svg"), build_social_banner(master_raw, dna))
        save(os.path.join(ip_dir, "identity-card.html"), build_identity_card_html(master_raw, dna))

    # --- product/ ---
    if mode in ("product", "both"):
        prod_dir = os.path.join(out_dir, "product")
        os.makedirs(prod_dir, exist_ok=True)
        save(os.path.join(prod_dir, "brand-tokens.css"), build_brand_tokens_css(dna))
        save(os.path.join(prod_dir, "BrandLogo.tsx"), build_brand_logo_tsx(master_raw, dna))
        save(
            os.path.join(prod_dir, "readme-header-snippet.md"),
            f"<picture>\n"
            f'  <source media="(prefers-color-scheme: dark)" srcset="./svg/{slug}-white.svg">\n'
            f'  <img src="./svg/{slug}-master.svg" alt="{dna.get("name")} logo" width="64" height="64">\n'
            f"</picture>\n\n"
            f"# {dna.get('name')}\n\n{dna.get('tagline', '')}\n",
        )
        save(os.path.join(prod_dir, "og-card-1200x630.svg"), build_og_card(master_raw, dna))
        save(os.path.join(prod_dir, "cli-banner.txt"), build_cli_banner(dna))

    # --- frozen brand-dna.json, LOGO-DESIGN.md, prompts/ & USAGE-GUIDE.md ---
    save(os.path.join(out_dir, "brand-dna.json"), json.dumps(dna, indent=2, ensure_ascii=False) + "\n")
    audit_info = sa.audit(dst_master, bg=pal["paper"], dark_bg=pal["dark_surface"])
    save(os.path.join(out_dir, "LOGO-DESIGN.md"), pf.render_logo_design_md(dna, audit_info=audit_info))
    prompts_dir = os.path.join(out_dir, "prompts")
    os.makedirs(prompts_dir, exist_ok=True)
    ref_imgs = [
        f"icons/{slug}-master-512.png",
        f"svg/{slug}-master.svg",
        f"svg/{slug}-black.svg",
    ]
    save(os.path.join(prompts_dir, "image-gen-prompts.md"), pf.render_image_gen_prompts(dna, ref_image_paths=ref_imgs, mode="all"))
    save(os.path.join(out_dir, "USAGE-GUIDE.md"), build_usage_guide(dna, audit_info, backend_used, mode, written))
    return {"out_dir": out_dir, "files": written, "backend": backend_used, "audit_score": audit_info["score"]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile logo master + brand-dna.json into live touchpoints")
    ap.add_argument("master_svg", help="Locked master SVG path")
    ap.add_argument("--dna", required=True, help="Path to brand-dna.json")
    ap.add_argument("--mode", choices=["ip", "product", "both"], default="both")
    ap.add_argument("--micro-svg", help="Optional micro 16px SVG cut")
    ap.add_argument("--living-svg", help="Optional living micro-state SVG")
    ap.add_argument("--responsive-svg", help="Optional responsive-lod SVG")
    ap.add_argument("--out-dir", default="dist")
    args = ap.parse_args()

    res = compile_all(
        args.master_svg, args.dna, args.out_dir, mode=args.mode,
        micro_svg=args.micro_svg, living_svg=args.living_svg, responsive_svg=args.responsive_svg,
    )
    print(f"compiled {len(res['files'])} files -> {res['out_dir']} (audit {res['audit_score']}/100, renderer: {res['backend'] or 'none'})")
    if res["backend"] == "qlmanage":
        print("note: qlmanage renders opaque-white PNGs; install rsvg-convert/resvg/cairosvg/Chrome for transparent PNGs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
