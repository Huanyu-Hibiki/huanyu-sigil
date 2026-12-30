# 朱白 · huanyu-sigil

> 取中国传统篆刻「朱白相生、计白当黑」之义，对应拉丁语 *sigillum*（印章、信物），与 [huanyu-stilus](https://github.com/Huanyu-Hibiki)（铁笔）成对：一支铁笔秉笔直书，一方朱白钤印立信。

面向**个人 IP / 个人品牌**与**个人产品**的参数化 Logo 基因设计与触点编译 Skill——零第三方依赖（纯 Python 3.9+ 标准库 + 离线零 CDN 单文件 HTML），把「画一张静态图」重构为「沉淀可继承的视觉基因 → 裸奔过审 → 交互微调 → 编译全平台上线资产」。

## 为什么做 `huanyu-sigil`

传统 AI Logo Skill 大多停在三条旧路上：纯生图提示词（中文易伪字、无矢量无法上线）、几何点阵生成器（千篇一律 AI 科技味、无审计）、欧美传统企业 VI 流程（太重、缺个人 IP 与中文双语、止步静态压缩包）。

`huanyu-sigil` 用 6 条差异化支柱换掉底座：

| 支柱 | 解决什么问题 | 对应能力 |
| --- | --- | --- |
| **1. 参数化基因工作台** | LLM 写死坐标 SVG 难以微调 | `dna_forge.py` 参数生成 + `sigil_lab.py` 离线滑块微调、实时导出干净 SVG & DNA |
| **2. IP–产品血缘协议** | 个人主页和多个产品画风打架、零复利 | `brand-dna.json` 沉淀母体基因，产品支持 `family` / `endorsed` / `standalone` 继承 |
| **3. 触点编译器** | 拿到 Logo 后 80% 时间花在切图/暗黑/代码适配 | `compile_touchpoints.py` 一键直出自适应 `favicon.svg`、双安全区头像、落款水印、CSS Tokens、TSX 组件、README 片段、OG 卡、CLI Banner |
| **4. 中英双轨与东方印记** | 汉字生图伪字 vs 盲写路径畸变 | 现代朱文/白文印、低可见度改造、6 种结构选型卡、中英共构锁排与免商用字体指引 |
| **5. 反 AI 味审计与实景压测** | 炫酷背景掩盖平庸图形 | `sigil_audit.py` 量化拦截点阵群/低透明糊层/假挖孔/细线/畸变角；`battlefield_sim.py` 离线模拟微信/X/GitHub/15-Tab/Dock/水印/CLI |
| **6. 光学 LOD 与数字微态** | 一图通吃导致 16px 糊、网页死板 | `micro` / `standard` / `hero` / `responsive-lod` 四档输出 + `prefers-reduced-motion` 守卫的极简 CSS 微动效 |
| **7. 标准化 `LOGO-DESIGN.md` + 自适应生图路由** | 每次重画风格漂移、生图能力错配 | 9 节人机共读规范 + `prompt_forge.py`：有生图能力的模型（Gemini/ChatGPT/Grok）按需带参考图直调，无生图能力则输出双语提示词与参考图清单 |

## 两种使用场景

- **个人 IP 母体（Origin）**：轻量灵魂切片访谈 → 产出个人主标（如现代印章、抽象门框、极简符号）+ 冻结一份可跨仓库携带的 `brand-dna.json` + 社交双安全区头像与图文落款水印。
- **个人产品子体（Product）**：自动读取个人 `brand-dna.json`，按 `family`（家族同源）/ `endorsed`（隐性联名）/ `standalone`（完全独立）派生产品标，一键编译亮暗自适应 Favicon、App Icon、`brand-tokens.css`、`BrandLogo.tsx`、README `<picture>` 片段与 CLI Banner。

## 安装

零第三方依赖，兼容支持 `SKILL.md` 的 Agent（Antigravity、Claude Code、Codex、Cursor 等）：

```bash
# 方式 1：软链接（推荐本地开发）
ln -s /path/to/huanyu-sigil/skills/huanyu-sigil ~/.agents/skills/huanyu-sigil

# 方式 2：复制
cp -R /path/to/huanyu-sigil/skills/huanyu-sigil ~/.claude/skills/huanyu-sigil
```

## 工具链速查（纯 Python 3.9+ 标准库）

```bash
SCRIPTS=skills/huanyu-sigil/scripts

# 1. 参数化生成 7 种原型之一（或 custom-svg）及 LOD/Living/DNA
python3 $SCRIPTS/dna_forge.py --spec concept.json --out-dir out/
python3 $SCRIPTS/dna_forge.py --spec product.json --parent-dna ip/dist/brand-dna.json --inheritance endorsed --out-dir out/
python3 $SCRIPTS/dna_forge.py --list-archetypes

# 2. 确定性几何与反 AI 科技味审计
python3 $SCRIPTS/sigil_audit.py out/*.svg --bg "#F7F6F2" --dark-bg "#111317" --strict

# 3. 离线交互参数微调工作台（零 CDN）
python3 $SCRIPTS/sigil_lab.py out/my-mark-dna.json -o out/logo-lab.html

# 4. 离线实景压测场（黑白裸奔门禁 + 微信/X/GitHub/15-Tab/Dock/水印/CLI）
python3 $SCRIPTS/battlefield_sim.py a.svg b.svg --names "A" "B" --dna out/my-mark-dna.json --greyscale -o out/battlefield.html

# 5. 编译标准化 LOGO-DESIGN.md 与双通道生图提示词包
python3 $SCRIPTS/prompt_forge.py --dna out/my-mark-dna.json --out-dir out/ --route auto

# 6. 全触点编译器（自动内嵌 LOGO-DESIGN.md 与 prompts/image-gen-prompts.md）
python3 $SCRIPTS/compile_touchpoints.py out/my-mark-standard.svg --dna out/my-mark-dna.json --mode both \
  --micro-svg out/my-mark-micro.svg --living-svg out/my-mark-living.svg --responsive-svg out/my-mark-responsive-lod.svg \
  --out-dir out/dist/
```

## 渲染后端说明

SVG、离线 HTML、CSS/TSX、README 片段与 `brand-dna.json` 无需任何外部依赖。PNG / `favicon.ico` 导出按顺序自动探测：`cairosvg` → `rsvg-convert` → `inkscape` → `resvg` → Chrome/Edge/Brave → macOS `qlmanage`。若仅命中 `qlmanage`，导出的 PNG 为不透明纯白底，CLI 与 `USAGE-GUIDE.md` 会如实标注。

## 内置实测示例

- [examples/01-personal-ip-huanyu](examples/01-personal-ip-huanyu/)：个人 IP「环宇 / HUANYU」（`modern-seal` 朱文印记，含完整 `dist/` 与离线 Lab / Battlefield）。
- [examples/02-personal-product-pulsepad](examples/02-personal-product-pulsepad/)：个人产品「脉笺 / PulsePad」（继承环宇 `brand-dna.json` 的 `endorsed` 子体，`portal-frame` 原型）。

## 自检测试

```bash
python3 -m unittest discover -s tests -v
```

## 仓库结构

```text
huanyu-sigil/
├── AGENTS.md / CLAUDE.md / LICENSE / README.md
├── skills/huanyu-sigil/
│   ├── SKILL.md
│   ├── references/
│   │   ├── discovery-and-dna.md     # 灵魂切片访谈、反陈词滥调表、brand-dna.json 协议
│   │   ├── logo-design-spec.md      # 9 节标准化 LOGO-DESIGN.md 规范（v1.0）
│   │   ├── image-gen-routing.md     # 自适应生图路由（具体问题具体分析 + 双通道）
│   │   ├── cjk-and-seals.md         # 中英双轨、低可见度改造、现代印章与字体转曲指引
│   │   ├── parametric-and-lod.md    # 参数化原型、光学修正、三级 LOD、微态与 CLI 规范
│   │   └── delivery-and-showcase.md # 触点矩阵、安全区、WCAG、解耦生图展示红线
│   └── scripts/
│       ├── sigil_core.py            # 公共 SVG 解析、色彩 WCAG、DNA 继承、多后端渲染与 ICO
│       ├── dna_forge.py             # 7 原型 + custom-svg 参数化生成器
│       ├── prompt_forge.py          # 编译 LOGO-DESIGN.md 与双通道中英生图提示词包
│       ├── sigil_audit.py           # 几何与反 AI 科技味审计器
│       ├── sigil_lab.py             # 离线零 CDN 参数微调工作台
│       ├── battlefield_sim.py       # 离线零 CDN 真实数字战场模拟器
│       └── compile_touchpoints.py   # 全触点资产与代码片段编译器
├── tests/test_huanyu_sigil.py
└── examples/
```
