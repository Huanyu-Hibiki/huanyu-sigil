#!/usr/bin/env python3
from __future__ import annotations

"""Standardized LOGO-DESIGN.md & Adaptive Image-Gen Prompt Forge (zero dependencies).

Compiles brand-dna.json into:
1. LOGO-DESIGN.md  — 9-section standardized logo design specification (like DESIGN.md)
2. image-gen-prompts.md — Dual-channel prompts & reference image guide for:
   - Image-capable hosts (Gemini / ChatGPT / Grok / image-generator tool)
   - Non-image hosts (copy-paste pack for external professional image models)
"""

import argparse
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigil_core as sc  # noqa: E402


ROUTE_INFO: Dict[str, Tuple[str, str]] = {
    "vector-first": (
        "纯矢量优先（vector-first）",
        "当前原型强依赖精确几何、对称留白、16px 像素锐度与真负形（evenodd），代码 SVG 质量最高且零伪字；生图仅建议用于终稿拍板后的材质/场景氛围展示。",
    ),
    "hybrid-ref": (
        "矢量骨架 + 生图精修（hybrid-ref）",
        "当前原型兼顾结构识别与形象亲和力（如角色/印记/动态折带）。建议先以确定性矢量 PNG 作参考图锁死轮廓比例，再按需调用生图模型探索质感、表情或氛围延展。",
    ),
    "image-first": (
        "生图探索优先（image-first）",
        "该需求偏向有机手绘、插画肌理或复杂汉字定制造型，适合先用生图模型拉开概念跨度，人工筛除伪字后再矢量化回流并过审计门禁。",
    ),
}

ARCHETYPE_STYLE_HINTS: Dict[str, Tuple[str, str, str]] = {
    "modern-seal": (
        "现代印刻实块 / 建筑微圆方框",
        "clean architectural chop seal, geometric inner gate motif, flat solid vector ink and vermilion stamp",
        "避免繁琐篆书花边、景区印章、做旧斑驳裂纹",
    ),
    "slit-monogram": (
        "粗体几何无衬线骨 + 锐利斜切光缝",
        "bold geometric monogram letterform with crisp angled negative-space slit, balanced Swiss proportions",
        "避免现成系统字体直接套用、花哨衬线连笔",
    ),
    "folded-ribbon": (
        "精确角度折面几何 / 双平面空间关系",
        "minimal folded architectural ribbon planes, crisp parallel negative-space gap, two-tone flat geometry",
        "避免复杂 3D 透视阴影、彩虹流体丝带",
    ),
    "portal-frame": (
        "克制建筑框景 / 不对称负形开口",
        "minimalist architectural open portal frame with single vertical accent pillar, generous breathing room",
        "避免写实窗户/房屋剪贴画、细碎线框",
    ),
    "interlock-link": (
        "等宽圆角咬合双钩 / 中心旋转对称",
        "two interlocking 180-degree rotated rounded geometric hooks separated by crisp negative-space seam",
        "避免链条写实金属质感、交叉阴影重叠",
    ),
    "keystone-stack": (
        "阶梯建筑石块 / 顶部重音锚点",
        "stacked minimal architectural horizontal slabs with subtle offset and single accent keystone slab",
        "避免 3D 立方体透视堆叠、柱状图既视感",
    ),
    "character-badge": (
        "温润极简几何轮廓 + 镂空五官",
        "minimalist geometric mascot badge silhouette with clean cutout eyes, friendly restrained expression, single-color viable",
        "避免过度写实卡通、繁杂高光渐变、多色碎装饰",
    ),
    "custom-svg": (
        "自定义纯净矢量结构",
        "clean minimal flat vector brand symbol with balanced negative space and sharp reproducible silhouette",
        "避免杂乱纹理与不可复现的微小细节",
    ),
}


def resolve_route(dna: Dict[str, Any], requested: str = "auto") -> str:
    req = (requested or "auto").lower()
    if req in ROUTE_INFO:
        return req
    arch = str(dna.get("archetype", "modern-seal")).lower()
    entity = str(dna.get("entity_type", "personal-ip")).lower()
    if arch == "character-badge":
        return "hybrid-ref"
    if arch == "custom-svg" and entity == "personal-ip":
        return "hybrid-ref"
    if arch in ("modern-seal", "portal-frame", "slit-monogram", "interlock-link", "keystone-stack", "folded-ribbon"):
        return "vector-first"
    return "hybrid-ref"


def _line_personality(corner_ratio: float, stroke_ratio: float) -> Tuple[str, str]:
    if corner_ratio <= 0.08:
        corner_desc = "硬朗建筑直角（Sharp Architectural）"
        cap_desc = "平头直角端点（Butt / Miter）"
    elif corner_ratio <= 0.24:
        corner_desc = "克制微圆切角（Refined Micro-Rounded）"
        cap_desc = "微圆/平直混用，外框柔和、内切利落"
    else:
        corner_desc = "温润有机圆角（Friendly Rounded / Organic）"
        cap_desc = "全圆角平滑转折（Round Join）"
    if stroke_ratio < 0.075:
        weight_desc = "纤细轻盈（Light-Regular）"
    elif stroke_ratio <= 0.115:
        weight_desc = "均衡稳重（Medium-Bold，16px 最优）"
    else:
        weight_desc = "敦实厚重（Heavy Block，强远距离识别）"
    return f"{corner_desc} · {weight_desc}", cap_desc


def _hex_to_rgb_str(hx: str) -> str:
    r, g, b = sc.hex_to_rgb(hx)
    return f"rgb({r}, {g}, {b})"


def render_logo_design_md(
    dna: Dict[str, Any],
    audit_info: Optional[Dict[str, Any]] = None,
    route: str = "auto",
) -> str:
    dna = sc.validate_dna(dna)
    p = dna["params"]
    pal = dna["palette"]
    typo = dna["typography"]
    arch = str(dna.get("archetype", "modern-seal")).lower()
    style_label, _, arch_avoid = ARCHETYPE_STYLE_HINTS.get(arch, ARCHETYPE_STYLE_HINTS["custom-svg"])

    eff_route = resolve_route(dna, route)
    route_label, route_reason = ROUTE_INFO[eff_route]

    corner = float(p.get("corner_ratio", 0.22))
    stroke = float(p.get("stroke_ratio", 0.09))
    gap = float(p.get("gap_ratio", 0.06))
    offset_y = float(p.get("optical_offset_y", -0.01))
    stroke_256 = round(256 * stroke, 1)
    gap_256 = round(256 * gap, 1)
    corner_256 = round(196 * corner, 1)
    stroke_16 = round(16 * stroke * 1.2, 2)
    line_style, cap_style = _line_personality(corner, stroke)

    r_ink = sc.contrast_ratio(pal["ink"], pal["paper"])
    r_acc = sc.contrast_ratio(pal["accent"], pal["paper"])
    r_dk = sc.contrast_ratio(pal.get("accent_dark", pal["accent"]), pal["dark_surface"])
    cliches = dna.get("cliche_blacklist") or ["四角星", "齿轮", "大脑", "神经网络点阵", "现成字体首字母圆圈"]
    cliches_md = "、".join(str(x) for x in cliches)
    endorsed = f"`@{dna['endorsed_by']}`（继承模式：`{dna.get('inheritance')}`）" if dna.get("endorsed_by") else f"`{dna.get('inheritance', 'origin')}`（独立源头）"
    audit_line = (
        f"当前主标评分：`{audit_info['score']}/100`（锚点 `{audit_info.get('anchors', 0)}` · 颜色 `{len(audit_info.get('colors', []))}` 种）"
        if audit_info
        else "门禁目标：`sigil_audit.py --strict` 0 FAIL、0 Slop WARN、评分 `>= 90/100`"
    )

    seal_note = ""
    if arch == "modern-seal":
        seal_note = f"- **印章专有**：刻法 `{p.get('seal_style', 'yang')}`（`yang` 朱文阳刻 / `yin` 白文阴刻） · 内部结构骨 `{p.get('motif', 'arch-gate')}`\n"
    elif arch == "character-badge":
        seal_note = f"- **角色专有**：耳型 `{p.get('ear_style', 'cat')}` · 表情 `{p.get('expression', 'calm')}` · 眼眸须独立于耳朵做 `evenodd` 负形镂空\n"
    elif arch == "slit-monogram":
        seal_note = f"- **字母专有**：字骨 `{p.get('glyph', 'H')}` · 切缝倾角锁死 `{p.get('cut_angle_deg', 30)}°` 干净角度\n"

    return f"""# LOGO-DESIGN.md — {dna.get('name')}（{dna.get('name_en')}）

> 标准化 Logo 设计规范 v1.0（人机共读，同步自 `brand-dna.json`）· 任何衍生变体、前端组件或生图 Prompt 须遵守本文件。

## 1. Identity & Lineage（身份与血缘）
- **品牌名**：{dna.get('name')} / `{dna.get('name_en')}`
- **Handle / Slug**：`@{dna.get('handle') or dna['slug']}`（`{dna['slug']}`）
- **一句话定位**：{dna.get('tagline', '')}
- **实体类型**：`{dna.get('entity_type', 'personal-ip')}`
- **血缘归属**：{endorsed}
- **唯一主角与风格**：`{arch}`（{style_label}）

## 2. Form & Line Grammar（造型与线条规范）
- **线条性格**：{line_style}
- **端点与转角**：{cap_style}
- **基准画布**：`viewBox="0 0 256 256"`（整数网格，坐标 `<= 2` 位小数）
- **关键几何度量**：
  - 笔画粗细比 `stroke_ratio`: `{stroke:.3f}`（`≈ {stroke_256}px @256`；Micro 加粗后 `≈ {stroke_16}px @16`）
  - 最小留白间隙 `gap_ratio`: `{gap:.3f}`（`≈ {gap_256}px @256`，防缩小时粘连）
  - 圆角张力 `corner_ratio`: `{corner:.2f}`（主容器 `rx ≈ {corner_256}px @196`）
  - 光学重心偏移 `optical_offset_y`: `{offset_y:.3f}`（负值微上移补偿视觉下沉）
- **角度纪律**：斜线与切口严格锁定 `0° / 15° / 30° / 45° / 60° / 75° / 90°`（允许偏差 `<= 0.3°`）。
- **负形规则**：所有镂空/内洞使用真实 `fill-rule="evenodd"` 或分离路径；**严禁**在深色图形上盖白色补丁做假挖孔。
{seal_note}
## 3. Color System（色彩系统与 WCAG）
- **面积比例**：`70%` 主识别形态（`ink`） / `20%` 辅助识别或结构锚点（`accent`） / `10%` 环境留白与描述信息。

| 角色 | Hex | RGB | 对比度与用法 |
| --- | --- | --- | --- |
| **Ink（主墨）** | `{pal['ink']}` | `{_hex_to_rgb_str(pal['ink'])}` | 对 Paper `{r_ink:.1f}:1` · 浅底主体 |
| **Accent（强调色）** | `{pal['accent']}` | `{_hex_to_rgb_str(pal['accent'])}` | 对 Paper `{r_acc:.1f}:1` · 记忆重音 / 色底瓷砖 |
| **Accent Dark（暗底强调）** | `{pal.get('accent_dark', pal['accent'])}` | `{_hex_to_rgb_str(pal.get('accent_dark', pal['accent']))}` | 对 Dark `{r_dk:.1f}:1` · 暗黑模式提亮 |
| **Paper（浅底）** | `{pal['paper']}` | `{_hex_to_rgb_str(pal['paper'])}` | 主展示/头像浅底 |
| **Dark Surface（深底）** | `{pal['dark_surface']}` | `{_hex_to_rgb_str(pal['dark_surface'])}` | 暗黑 UI / Favicon 深底 |

- **反转规则**：深底自动将 `ink` 切至 `#F5F6F8` 并启用 `accent_dark`；纯色 `accent` 底上须同时把 `ink` 与 `accent` 替换为高对比单色（`#FFFFFF` 或 `#141619`）。

## 4. Typography & CJK Lockup（字体与中英双语锁排）
- **中文配对（开源免商用）**：`{typo['cjk_font']}`
- **英文配对**：`{typo['latin_font']}`
- **等宽代码/Handle**：`{typo['mono_font']}`
- **中文字标原则**：先字后概念、低可见度改造优先；复杂中文名走「结构选型卡 + 共享基线锁排」，不在主标 SVG 中强塞 LLM 盲写汉字路径。
- **锁排模数**：图形与文字间距取主标高度的 `0.35–0.5×`，中英文共享同一水平视觉轴线；正式印刷或商标注册前需在矢量工具中 *转曲（Create Outlines）*。

## 5. Optical Scale & LOD（多尺度光学分级）
| 档位 | 适用尺寸 | 策略 |
| --- | --- | --- |
| **Hero** | `>= 128px` | 完整结构与精致重音细节 |
| **Standard** | `32–128px` | 均衡母版（默认导航、README、名片） |
| **Micro** | `16–24px` | 笔画 `+20%`、间隙 `+25%`、剔除细碎装饰点 |

- **最小尺寸红线**：`< 32px` 强制使用 `micro.svg` 或自适应 `favicon.svg`。

## 6. Container & Safe Zones（容器与安全区）
- **容器风格**：`{dna.get('container_style', 'squircle')}`（应用图标圆角 `22.5%`）
- **四周留白（Clear Space）**：至少保留画布宽度的 `15%`
- **圆形头像（X / GitHub / Discord）**：主标居中缩放 `62%`，防止四角裁切
- **圆角方标（微信 / macOS）**：主标居中缩放 `66%`
- **PWA Maskable Icon**：核心视觉落在中心 `80%` 安全圆内
- **Social Banner（`1500×500`）**：左下角 `x: 0–280, y: 260–500` 留给头像覆盖

## 7. Living Motion & Terminal Identity（微态与终端）
- **动效语法**：`{dna.get('motion', 'stamp-settle')}`（必须包在 `@media (prefers-reduced-motion: no-preference)` 内）
- **终端字符标**：随 `product/cli-banner.txt` 输出纯 Unicode 方块字符标，零强制 ANSI 依赖。

## 8. Rendering & Image-Gen Contract（工艺路由与生图契约）
- **推荐路径**：**{route_label}**
  - 判定依据：{route_reason}
- **宿主双通道规则**：
  - 具备生图能力的模型（Gemini / ChatGPT / Grok / `image-generator`）：在判定适合生图时，按本规范与 `prompts/image-gen-prompts.md` **附参考图直接调用**并逐字核验；
  - 不具备生图能力的模型：输出 `prompts/image-gen-prompts.md` 与参考图路径，交由用户在专业生图模型中生成。
- **陈词滥调黑名单**：{cliches_md}；{arch_avoid}。

## 9. Hard Don'ts & Quality Gate（红线与质量门禁）
- 严禁拉伸/压扁/擅自旋转主标；
- 严禁添加模糊阴影、外发光、玻璃拟态滤镜掩盖弱图形；
- 严禁在终稿主标保留活 `<text>`、内嵌位图或 `>= 10` 个装饰性点阵小圆；
- 严禁将生图模型重绘或篡改过的氛围图当作正式 Logo 源文件；
- {audit_line}。
"""


def render_image_gen_prompts(
    dna: Dict[str, Any],
    ref_image_paths: Optional[List[str]] = None,
    mode: str = "all",
    route: str = "auto",
) -> str:
    dna = sc.validate_dna(dna)
    p = dna["params"]
    pal = dna["palette"]
    arch = str(dna.get("archetype", "modern-seal")).lower()
    slug = dna["slug"]
    name = dna.get("name", "Sigil")
    name_en = dna.get("name_en", slug.upper())
    tagline = dna.get("tagline", "")
    style_label, style_en, arch_avoid = ARCHETYPE_STYLE_HINTS.get(arch, ARCHETYPE_STYLE_HINTS["custom-svg"])
    line_style, cap_style = _line_personality(float(p.get("corner_ratio", 0.22)), float(p.get("stroke_ratio", 0.09)))
    eff_route = resolve_route(dna, route)
    route_label, route_reason = ROUTE_INFO[eff_route]
    cliches = "、".join(str(x) for x in (dna.get("cliche_blacklist") or ["四角星", "齿轮", "大脑", "神经网络点阵"]))
    cliches_en = ", ".join(str(x) for x in (dna.get("cliche_blacklist") or ["four-point sparkle", "gear", "brain", "dot-matrix swarm"]))

    refs = ref_image_paths or [
        f"icons/{slug}-master-512.png",
        f"svg/{slug}-master.svg",
        f"svg/{slug}-black.svg",
    ]
    refs_md = "\n".join(f"- `{rp}`" for rp in refs)

    sections: List[str] = [
        f"# 生图提示词与参考图指引 — {name}（{name_en}）\n",
        f"> 由 `huanyu-sigil/prompt_forge.py` 基于 `LOGO-DESIGN.md` 与 `brand-dna.json` 编译 · 建议工艺：**{route_label}**\n",
        "## 0. 具体问题具体分析：路由与执行通道",
        f"- **推荐工艺**：{route_label} — {route_reason}",
        "- **如果你是具备生图能力的模型（Gemini / ChatGPT / Grok / 已挂 `image-generator` 工具）**：仅在任务适合生图（如有机角色、肌理探索、复杂中文字标草图或终稿氛围展示）时，按下方对应模块 **带参考图直接调用生图能力**，生成后必须检查零伪字与几何一致。",
        "- **如果你不具备生图能力（纯文本/纯代码模型）**：直接把本文件连同下方参考图路径交给用户，由用户在 Gemini / ChatGPT / Grok / Recraft V3 / Ideogram / Midjourney 中执行。\n",
        "## 1. 建议随提示词附带的参考图",
        refs_md,
        "- *使用说明*：精修与氛围展示**必须**上传 `*-master-512.png` 或 `*-black.svg`（若平台支持 SVG）以锁死主标轮廓；概念发散可不传参考图。\n",
    ]

    if mode in ("all", "concept"):
        sections.extend([
            "## 2. Prompt A — 概念探索（Concept · 纯白平底）",
            "> 适合：`image-first` 造型发散、手绘角色 IP、中文字标灵感草图。**不放 Mockup，不加氛围背景。**\n",
            "**中文 Prompt**",
            "```text",
            f"为「{name} / {name_en}」（{tagline}）设计一枚极简扁平矢量 Logo 核心图形。",
            f"主角与结构：{style_label}；{line_style}；{cap_style}。单一主角、一个主记忆动作，至少保留 40% 留白。",
            f"配色：纯白不透明背景 #FFFFFF；主体墨色 {pal['ink']}，单一强调色 {pal['accent']}，共不超过 2 色，无渐变、无阴影、无发光、无 3D 效果。",
            f"构图：1:1 正方形画布绝对居中，四周保留 >= 20% 白边，保证缩小到 16px 依然一眼可辨，且可转换为单色黑白版。",
            f"严格禁用：{cliches}；{arch_avoid}；不要任何样机、文字口号、网格标尺或装饰性点阵。",
            "```\n",
            "**English Prompt（推荐用于 Recraft V3 / Ideogram / Midjourney / Gemini）**",
            "```text",
            f'Minimalist flat vector logo mark for "{name_en}" ({tagline}).',
            f"Subject & form: {style_en}. Line grammar: uniform medium-bold weight, corner ratio ~{float(p.get('corner_ratio', 0.22)):.2f}, real negative-space cutouts, single focal idea, generous 40%+ whitespace.",
            f"Palette: solid pure white #FFFFFF background, primary ink {pal['ink']}, single accent {pal['accent']}. Flat solid colors only, strictly monochrome-viable.",
            "Composition: 1:1 square, centered with >=20% margin, razor-sharp edges, legible at 16px favicon size.",
            f"Negative / Avoid: {cliches_en}, gradients, drop shadows, glow, glassmorphism, 3D mockup, dot-matrix particles, cluttered details, extra text, watermarks.",
            "```\n",
        ])

    if mode in ("all", "refine"):
        sections.extend([
            "## 3. Prompt B — 参考图精修（Ref-Guided · 锁死几何）",
            "> 适合：上传 `icons/" + slug + "-master-512.png` 后微调圆润度、角色表情或手绘质感，**不改变整体轮廓与品牌色**。\n",
            "**中文 Prompt（需同时上传参考图）**",
            "```text",
            f"严格以参考图中的「{name} / {name_en}」核心轮廓、比例和负形结构为唯一基准，保持 1:1 居中纯白背景 #FFFFFF。",
            f"只做细微工艺精修：{line_style}，统一边缘弧度与视觉重心，确保各构件间距宽松不粘连。",
            f"锁定配色：墨色 {pal['ink']}、强调色 {pal['accent']}，纯平填色，禁止添加渐变、阴影、外发光或额外装饰元素。",
            f"严禁重新发明图形、严禁增删构件、严禁添加文字；禁止出现：{cliches}。",
            "```\n",
            "**English Prompt (attach reference PNG)**",
            "```text",
            f'Use the attached logo mark for "{name_en}" as a strict geometric reference. Preserve its exact silhouette, proportions, and negative-space cutouts on a solid pure white #FFFFFF 1:1 canvas.',
            f"Apply subtle craft polish only: uniform crisp edges, refined {float(p.get('corner_ratio', 0.22)):.2f} corner tension, balanced optical center, clean flat solid fills ({pal['ink']} and {pal['accent']}).",
            "Do NOT redesign, redraw into a different metaphor, add text, add shadows, add gradients, add backgrounds, or introduce small details that disappear at 16px.",
            "```\n",
        ])

    if mode in ("all", "showcase"):
        sections.extend([
            "## 4. Prompt C — 终稿氛围展示（Showcase · 严禁篡改主标）",
            "> 适合：**终稿拍板后**生成材质海报、纸本压纹或办公场景。上传 `icons/" + slug + "-master-512.png` 作参考图；若要求 100% 几何零误差，优先让生图模型只出「空白场景底图」，再在本地把透明 SVG 精准叠合上去。\n",
            "**English Prompt (attach reference PNG)**",
            "```text",
            f'Create an editorial brand presentation photograph featuring the exact attached logo mark for "{name_en}".',
            f"Preserve the logo geometry verbatim without distortion or redrawing. Place it cleanly on a tactile warm paper surface ({pal['paper']}) or matte anodized dark slate ({pal['dark_surface']}) with subtle soft natural daylight and generous negative space.",
            f"Color discipline: stick strictly to {pal['ink']}, {pal['accent']}, and {pal['paper']}. Calm, architectural, understated craftsmanship — zero neon glow, zero cyberpunk clutter, zero extra logos or gibberish text.",
            "Note: For Moodboard / Presentation preview only, not a replacement for the master SVG.",
            "```\n",
        ])

    sections.extend([
        "## 5. 分平台调用建议",
        "- **Gemini（原生生图 / Nano Banana）**：适合同时上传 `*-master-512.png` 与完整中英规范段，要求「strictly preserve silhouette, flat vector look on #FFFFFF」。",
        "- **ChatGPT（GPT Image）**：擅长理解结构化语义约束与中文品牌语境；若做 `Concept`，建议一次要求 3 个**不同结构思路**而不是微调同一图。",
        "- **Grok（Aurora / Image）**：对高对比海报与氛围展示响应快；做概念标时务必强调 `flat solid vector, no 3D, no glossy reflection`。",
        "- **Recraft V3 / Ideogram**：`Recraft V3` 支持直接输出干净扁平 SVG 矢量风格；`Ideogram` 对英文/短字标排版更稳（复杂中文仍须人工核字）。",
        "- **Midjourney**：追加 `--no gradient, shadow, mockup, 3d, realistic, photo, busy, sparkles` 与 `--style raw`。\n",
        "## 6. 生成后验收清单",
        "- [ ] 纯白底/单色成立，缩到 `16px` 仍能一眼辨认；",
        "- [ ] 若含中文，逐字核对笔画与偏旁，确认零伪字；",
        "- [ ] 未混入黑名单陈词滥调；",
        "- [ ] 若作为正式主标，先矢量化/描边清理并跑 `sigil_audit.py --strict`，再进入 `compile_touchpoints.py` 编译触点包。\n",
    ])
    return "\n".join(sections)


def forge_docs(
    dna_path: str,
    out_dir: str,
    ref_images: Optional[List[str]] = None,
    mode: str = "all",
    route: str = "auto",
    spec_out: Optional[str] = None,
    audit_info: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    dna = sc.load_dna(dna_path)
    os.makedirs(out_dir, exist_ok=True)
    spec_path = spec_out or os.path.join(out_dir, "LOGO-DESIGN.md")
    prompts_path = os.path.join(out_dir, "image-gen-prompts.md")
    os.makedirs(os.path.dirname(os.path.abspath(spec_path)), exist_ok=True)
    with open(spec_path, "w", encoding="utf-8") as fh:
        fh.write(render_logo_design_md(dna, audit_info=audit_info, route=route))
    with open(prompts_path, "w", encoding="utf-8") as fh:
        fh.write(render_image_gen_prompts(dna, ref_image_paths=ref_images, mode=mode, route=route))
    return {"logo_design_md": spec_path, "prompts_md": prompts_path}


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile brand-dna.json into LOGO-DESIGN.md and image-gen-prompts.md")
    ap.add_argument("--dna", required=True, help="Path to brand-dna.json")
    ap.add_argument("--out-dir", default="out", help="Directory to write generated Markdown files")
    ap.add_argument("--ref-images", nargs="*", default=None, help="Reference image paths to embed in prompts")
    ap.add_argument("--mode", choices=["concept", "refine", "showcase", "all"], default="all")
    ap.add_argument("--route", choices=["auto", "vector-first", "hybrid-ref", "image-first"], default="auto")
    ap.add_argument("--spec-out", help="Custom output path for LOGO-DESIGN.md")
    args = ap.parse_args()

    out = forge_docs(
        args.dna,
        args.out_dir,
        ref_images=args.ref_images,
        mode=args.mode,
        route=args.route,
        spec_out=args.spec_out,
    )
    for k, p in out.items():
        print(f"wrote {k:14s} -> {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
