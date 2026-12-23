# 环宇（HUANYU）视觉识别使用手册

> 由 `huanyu-sigil` 触点编译器自动生成 · 模式：`ip` · 血缘模式：`origin`

## 1. 审计与质量基线
- 主标评分：`99/100`（锚点 `28` · 颜色 `2` 种）
- 本次 PNG / ICO 渲染后端：`rsvg-convert`。

## 2. 色彩系统与 WCAG 对比度
| 角色 | Hex | 对比度参考 |
| --- | --- | --- |
| Ink（主墨） | `#141619` | 对 Paper `16.8:1` |
| Accent（强调色） | `#C84B31` | 对 Paper `4.3:1` |
| Accent Dark（暗底强调） | `#E5735B` | 对 Dark `6.1:1` |
| Paper（浅底） | `#F7F6F2` | — |
| Dark Surface（深底） | `#111317` | — |

## 3. 安全区与最小尺寸
- **安全留白（Clear Space）**：四周至少保留画布宽度的 `15%` 无干扰空间。
- **最小尺寸**：`< 32px` 强制使用 `svg/micro.svg` 或自适应 `icons/favicon.svg`。
- **圆形头像**：使用 `icons/avatar-circle.svg`（核心图形处于 `64%` 圆形安全区内）。
- **圆角方头像（微信 / macOS）**：使用 `icons/avatar-rounded.svg` 或 `icons/app-icon-*.svg`。

## 4. 中英字体与授权提示
- 中文默认配对：`Noto Serif SC, Source Han Serif SC, Songti SC, serif`
- 英文默认配对：`Inter, system-ui, -apple-system, sans-serif`
- 等宽代码配对：`JetBrains Mono, ui-monospace, Menlo, monospace`
- 商标与印刷前请确认字体商用许可，并在矢量软件中对双语锁排文字执行 *转曲（Create Outlines）*；`svg/master.svg` 本身零 `<text>`，可直接投入数字与印刷生产。

## 5. 误用清单（Don'ts）
- 不拉伸、不压扁、不擅自旋转主标；
- 不添加外发光、投影、玻璃拟态滤镜掩盖轮廓；
- 不在低对比度或杂乱照片上裸放主标（改用 `white.svg` / `black.svg` 或容器衬底）；
- 不把生图模型重绘的氛围图当作正式 Logo 源文件。

## 6. 已编译资产清单
- `LOGO-DESIGN.md`
- `brand-dna.json`
- `icons/app-icon-dark.svg`
- `icons/app-icon-light.svg`
- `icons/apple-touch-icon.png`
- `icons/avatar-circle-512.png`
- `icons/avatar-circle.svg`
- `icons/avatar-rounded.svg`
- `icons/favicon-16.png`
- `icons/favicon-32.png`
- `icons/favicon-48.png`
- `icons/favicon.ico`
- `icons/favicon.svg`
- `icons/head-snippet.html`
- `icons/huanyu-master-1024.png`
- `icons/huanyu-master-512.png`
- `icons/icon-192.png`
- `icons/icon-512.png`
- `icons/maskable-512.png`
- `icons/site.webmanifest`
- `ip/identity-card.html`
- `ip/social-banner-1500x500.svg`
- `ip/watermark-dark.svg`
- `ip/watermark-light.svg`
- `prompts/image-gen-prompts.md`
- `svg/huanyu-black.svg`
- `svg/huanyu-living.svg`
- `svg/huanyu-master.svg`
- `svg/huanyu-micro.svg`
- `svg/huanyu-mono-c84b31.svg`
- `svg/huanyu-responsive-lod.svg`
- `svg/huanyu-white.svg`
