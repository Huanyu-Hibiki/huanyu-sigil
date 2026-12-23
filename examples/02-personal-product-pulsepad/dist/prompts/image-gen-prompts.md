# 生图提示词与参考图指引 — 脉笺（PulsePad）

> 由 `huanyu-sigil/prompt_forge.py` 基于 `LOGO-DESIGN.md` 与 `brand-dna.json` 编译 · 建议工艺：**纯矢量优先（vector-first）**

## 0. 具体问题具体分析：路由与执行通道
- **推荐工艺**：纯矢量优先（vector-first） — 当前原型强依赖精确几何、对称留白、16px 像素锐度与真负形（evenodd），代码 SVG 质量最高且零伪字；生图仅建议用于终稿拍板后的材质/场景氛围展示。
- **如果你是具备生图能力的模型（Gemini / ChatGPT / Grok / 已挂 `image-generator` 工具）**：仅在任务适合生图（如有机角色、肌理探索、复杂中文字标草图或终稿氛围展示）时，按下方对应模块 **带参考图直接调用生图能力**，生成后必须检查零伪字与几何一致。
- **如果你不具备生图能力（纯文本/纯代码模型）**：直接把本文件连同下方参考图路径交给用户，由用户在 Gemini / ChatGPT / Grok / Recraft V3 / Ideogram / Midjourney 中执行。

## 1. 建议随提示词附带的参考图
- `icons/pulsepad-master-512.png`
- `svg/pulsepad-master.svg`
- `svg/pulsepad-black.svg`
- *使用说明*：精修与氛围展示**必须**上传 `*-master-512.png` 或 `*-black.svg`（若平台支持 SVG）以锁死主标轮廓；概念发散可不传参考图。

## 2. Prompt A — 概念探索（Concept · 纯白平底）
> 适合：`image-first` 造型发散、手绘角色 IP、中文字标灵感草图。**不放 Mockup，不加氛围背景。**

**中文 Prompt**
```text
为「脉笺 / PulsePad」（把零散灵感折叠成清晰结构）设计一枚极简扁平矢量 Logo 核心图形。
主角与结构：克制建筑框景 / 不对称负形开口；克制微圆切角（Refined Micro-Rounded） · 均衡稳重（Medium-Bold，16px 最优）；微圆/平直混用，外框柔和、内切利落。单一主角、一个主记忆动作，至少保留 40% 留白。
配色：纯白不透明背景 #FFFFFF；主体墨色 #141619，单一强调色 #2B5B84，共不超过 2 色，无渐变、无阴影、无发光、无 3D 效果。
构图：1:1 正方形画布绝对居中，四周保留 >= 20% 白边，保证缩小到 16px 依然一眼可辨，且可转换为单色黑白版。
严格禁用：鹅毛笔、铅笔、书本、灯泡、气泡框；避免写实窗户/房屋剪贴画、细碎线框；不要任何样机、文字口号、网格标尺或装饰性点阵。
```

**English Prompt（推荐用于 Recraft V3 / Ideogram / Midjourney / Gemini）**
```text
Minimalist flat vector logo mark for "PulsePad" (把零散灵感折叠成清晰结构).
Subject & form: minimalist architectural open portal frame with single vertical accent pillar, generous breathing room. Line grammar: uniform medium-bold weight, corner ratio ~0.20, real negative-space cutouts, single focal idea, generous 40%+ whitespace.
Palette: solid pure white #FFFFFF background, primary ink #141619, single accent #2B5B84. Flat solid colors only, strictly monochrome-viable.
Composition: 1:1 square, centered with >=20% margin, razor-sharp edges, legible at 16px favicon size.
Negative / Avoid: 鹅毛笔, 铅笔, 书本, 灯泡, 气泡框, gradients, drop shadows, glow, glassmorphism, 3D mockup, dot-matrix particles, cluttered details, extra text, watermarks.
```

## 3. Prompt B — 参考图精修（Ref-Guided · 锁死几何）
> 适合：上传 `icons/pulsepad-master-512.png` 后微调圆润度、角色表情或手绘质感，**不改变整体轮廓与品牌色**。

**中文 Prompt（需同时上传参考图）**
```text
严格以参考图中的「脉笺 / PulsePad」核心轮廓、比例和负形结构为唯一基准，保持 1:1 居中纯白背景 #FFFFFF。
只做细微工艺精修：克制微圆切角（Refined Micro-Rounded） · 均衡稳重（Medium-Bold，16px 最优），统一边缘弧度与视觉重心，确保各构件间距宽松不粘连。
锁定配色：墨色 #141619、强调色 #2B5B84，纯平填色，禁止添加渐变、阴影、外发光或额外装饰元素。
严禁重新发明图形、严禁增删构件、严禁添加文字；禁止出现：鹅毛笔、铅笔、书本、灯泡、气泡框。
```

**English Prompt (attach reference PNG)**
```text
Use the attached logo mark for "PulsePad" as a strict geometric reference. Preserve its exact silhouette, proportions, and negative-space cutouts on a solid pure white #FFFFFF 1:1 canvas.
Apply subtle craft polish only: uniform crisp edges, refined 0.20 corner tension, balanced optical center, clean flat solid fills (#141619 and #2B5B84).
Do NOT redesign, redraw into a different metaphor, add text, add shadows, add gradients, add backgrounds, or introduce small details that disappear at 16px.
```

## 4. Prompt C — 终稿氛围展示（Showcase · 严禁篡改主标）
> 适合：**终稿拍板后**生成材质海报、纸本压纹或办公场景。上传 `icons/pulsepad-master-512.png` 作参考图；若要求 100% 几何零误差，优先让生图模型只出「空白场景底图」，再在本地把透明 SVG 精准叠合上去。

**English Prompt (attach reference PNG)**
```text
Create an editorial brand presentation photograph featuring the exact attached logo mark for "PulsePad".
Preserve the logo geometry verbatim without distortion or redrawing. Place it cleanly on a tactile warm paper surface (#F7F6F2) or matte anodized dark slate (#111317) with subtle soft natural daylight and generous negative space.
Color discipline: stick strictly to #141619, #2B5B84, and #F7F6F2. Calm, architectural, understated craftsmanship — zero neon glow, zero cyberpunk clutter, zero extra logos or gibberish text.
Note: For Moodboard / Presentation preview only, not a replacement for the master SVG.
```

## 5. 分平台调用建议
- **Gemini（原生生图 / Nano Banana）**：适合同时上传 `*-master-512.png` 与完整中英规范段，要求「strictly preserve silhouette, flat vector look on #FFFFFF」。
- **ChatGPT（GPT Image）**：擅长理解结构化语义约束与中文品牌语境；若做 `Concept`，建议一次要求 3 个**不同结构思路**而不是微调同一图。
- **Grok（Aurora / Image）**：对高对比海报与氛围展示响应快；做概念标时务必强调 `flat solid vector, no 3D, no glossy reflection`。
- **Recraft V3 / Ideogram**：`Recraft V3` 支持直接输出干净扁平 SVG 矢量风格；`Ideogram` 对英文/短字标排版更稳（复杂中文仍须人工核字）。
- **Midjourney**：追加 `--no gradient, shadow, mockup, 3d, realistic, photo, busy, sparkles` 与 `--style raw`。

## 6. 生成后验收清单
- [ ] 纯白底/单色成立，缩到 `16px` 仍能一眼辨认；
- [ ] 若含中文，逐字核对笔画与偏旁，确认零伪字；
- [ ] 未混入黑名单陈词滥调；
- [ ] 若作为正式主标，先矢量化/描边清理并跑 `sigil_audit.py --strict`，再进入 `compile_touchpoints.py` 编译触点包。
