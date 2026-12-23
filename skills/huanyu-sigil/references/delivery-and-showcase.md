# 触点编译、安全区与展示红线

把静态 `logo.svg` 编译为直接贴上线的全平台活资产包（`dist/`），并守住展示包装不篡改主标的底线。

## 1. 触点编译器输出矩阵

运行 `compile_touchpoints.py --mode ip|product|both`：

| 目录 / 文件 | `ip` | `product` | 用途 |
| --- | :---: | :---: | --- |
| `svg/master.svg`、`black.svg`、`white.svg`、`mono-<hex>.svg` | ✓ | ✓ | 主矢量与单色/反白/品牌色变体 |
| `svg/micro.svg`、`responsive-lod.svg`、`living.svg` | ✓ | ✓ | 小尺寸光学简版、响应式单文件、微动效版 |
| `icons/favicon.svg` | ✓ | ✓ | 内置 `@media (prefers-color-scheme: dark)` 亮暗自适应矢量 Favicon |
| `icons/avatar-circle.svg`、`avatar-rounded.svg` | ✓ | ✓ | 圆形（X/GitHub/Discord）与圆角方（微信/公众号）安全区头像 |
| `icons/app-icon-light.svg`、`app-icon-dark.svg` | ✓ | ✓ | 22.5% 圆角 Squircle 桌面/移动应用图标 |
| `icons/site.webmanifest`、`head-snippet.html`、`favicon.ico` + PNGs | ✓ | ✓ | 网页与 PWA 图标接入包（PNG/ICO 视本地渲染后端可用性生成） |
| `ip/watermark-light.svg`、`watermark-dark.svg` | ✓ | — | 透明底落款水印（直连 `huanyu-stilus` 长图文与截图角标） |
| `ip/social-banner-1500x500.svg` | ✓ | — | X / 个人博客横幅（预留左下角头像避让区） |
| `ip/identity-card.html` | ✓ | — | 离线数字名片与色板复制卡 |
| `product/brand-tokens.css` | — | ✓ | 亮暗双主题 CSS 变量 + WCAG 对比度注释 |
| `product/BrandLogo.tsx` | — | ✓ | 可直接粘进 React/Next.js 的组件（`size`/`variant`/`animated`） |
| `product/readme-header-snippet.md` | — | ✓ | GitHub README 亮暗 `<picture>` 自适应代码段 |
| `product/og-card-1200x630.svg` | — | ✓ | Open Graph 社交分享卡片模板 |
| `product/cli-banner.txt` | — | ✓ | 等宽终端启动字符标 |
| `brand-dna.json` | ✓ | ✓ | 冻结的视觉基因单一真相源（供后续产品继承） |
| `USAGE-GUIDE.md` | ✓ | ✓ | 一页纸使用手册（留白、最小尺寸、色值、对比度、误用、审计与后端实况） |

## 2. 平台安全区规范

- **圆形头像（X / GitHub / Discord / 掘金）**：图形外接盒对角线须控制在画布直径的 **`66%–72%`** 内（即默认 `symbol_scale=0.58–0.64` 方形缩放，避免四角被圆弧裁断）。
- **圆角矩形头像（微信 / 小红书 / macOS Squircle）**：默认 `22.5%` 圆角矩形内保留 **`16%–20%`** 呼吸边距，防止和边框粘连。
- **PWA Maskable Icon**：关键图形必须落在中心 **`80%`** 圆形安全区内。
- **Social Banner（`1500×500`）**：左下角约 `x: 0–280, y: 260–500` 留给平台头像覆盖，主标与 Slogan 置中或偏右布置。

## 3. WCAG 对比度与暗黑适配

- **图形主色与背景对比度**：硬门槛 **`>= 3.0:1`**（WCAG 非文本 UI 元件基准）。
- **小号文字/水印说明**：目标 **`>= 4.5:1`**。
- **暗黑模式反转**：若主强调色在暗底 `#111317` 上对比度 `< 3.0:1`，必须在 `brand-dna.json` 中单独指定提亮的 `accent_dark`（如 `#C84B31` → `#E26A50`），`favicon.svg` 与 `brand-tokens.css` 会自动引用。

## 4. 本地渲染后端与诚实披露

`sigil_core.py` 按以下顺序自动探测 PNG 渲染后端：
`cairosvg` → `rsvg-convert` → `inkscape` → `resvg` → Chrome/Edge/Brave headless → macOS `qlmanage`。
- **注意 `qlmanage` 局限**：macOS 内置 `qlmanage` 输出的 PNG 固定为**不透明纯白底**，无法生成透明背景 PNG。在只有 `qlmanage` 的机器上，CLI 与 `USAGE-GUIDE.md` 必须如实声明该局限；需要透明 PNG 时，建议用户安装 `rsvg-convert`（`brew install librsvg`）、`resvg`、`cairosvg` 或 Chromium 浏览器后重跑 `compile_touchpoints.py`。

## 5. 可选解耦生图展示红线

本 Skill 默认用零 CDN 本地精排 HTML 完成定稿与交付，**不强制绑定任何付费生图 API**。若用户后续希望借助外部生图模型（如 Nano Banana / Gemini Image 等）制作影棚材质、周边或办公桌氛围海报：
1. **必须放在 Step 6 终稿定型之后**，严禁在概念过审前用氛围图“开美颜”。
2. **禁止让生图模型重绘或篡改主标矢量几何**：优先生成“纯背景/空场景 + 光影”，再在后期把确定性透明 SVG/PNG 精准叠合成图；若模型直接出图，必须标注为「仅作氛围参考（Moodboard），不作为正式 Logo 源文件」。
