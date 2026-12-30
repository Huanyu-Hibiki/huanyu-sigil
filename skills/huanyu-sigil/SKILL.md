---
name: huanyu-sigil
description: "朱白（huanyu-sigil）——个人 IP / 个人品牌与个人产品的 Logo 基因设计与触点编译 Skill（取传统篆刻「朱白相生、计白当黑」与拉丁语 sigillum 印章/信物之意）。支持灵魂切片访谈、brand-dna.json 血缘继承、标准化 LOGO-DESIGN.md 规范、现代印章与中英双轨排版、参数化 SVG 与三级 Optical LOD、离线 Logo Lab 滑块微调、自适应生图路由（有生图能力的模型如 Gemini/ChatGPT/Grok 按需直调，无生图能力则输出可复制提示词与参考图包）、反 AI 科技味几何审计、实景压测，以及一键编译自适应 favicon、双安全区头像、落款水印、CSS Tokens、TSX 组件、README 片段与 CLI Banner。"
metadata:
  version: "0.2.0"
---

# 朱白 · huanyu-sigil

取中国传统篆刻「朱白相生、计白当黑」之义，对应拉丁语 *sigillum*（印章、信物）。Logo 的本质是 **0.3 秒内激活身份认同、且能在全平台数字触点低摩擦复用的最小熵识别密钥**。

## 四条不可破底线

1. **黑白裸奔先过审（Truth-First Gate）**：概念阶段严禁用氛围图、渐变或发光滤镜掩盖弱图形。必须先以纯黑白/灰度通过 `sigil_audit.py` 与 16px/实景压测并由用户 Checkpoint 拍板，再编译整套触点包。
2. **单一主角 + 反 AI 科技味**：每个方向只保留一个主角与一个主记忆动作；默认拉黑同心点阵、四角星、大脑、芯片、齿轮、对话框、发光圆环等陈词滥调。
3. **中英双轨零伪字**：复杂汉字绝不靠 LLM 盲写 `<path>` 或生图盲盒充当终稿矢量。矢量主标聚焦抽象几何、现代极简印或字母骨；复杂中文名走「结构选型卡 + 共享基线锁排 + 免商用字体转曲指引」。
4. **规范成文、血缘继承、交付即上线**：每个项目同步沉淀人机共读的 `LOGO-DESIGN.md` 与机器可读 `brand-dna.json`；产品按需继承；最终直达可贴上线的 `dist/` 活资产包。

## 入口模式与生图路由

| 用户诉求 | 模式 | 起点 |
| --- | --- | --- |
| 打造个人 IP / 创作者 / 主页品牌标 | **Origin（母体）** | Step 1 → 全流程，`--mode ip` |
| 为独立产品 / App / 开源项目设计 Logo | **Product（子体）** | Step 1 检查既有 `brand-dna.json` → 全流程，`--mode product` |
| 同时建 IP + 首个产品或全平台通吃 | **Both** | `--mode both` |
| 审查 / 翻新现有 SVG Logo | **Audit / Redesign** | 直接跑 `sigil_audit.py` + `battlefield_sim.py` 输出问题清单与改进稿 |
| 已有终稿 SVG，仅需导出上线资产包 | **Compile** | 直接跳到 Step 6 运行 `compile_touchpoints.py` |

**自适应生图路由（具体问题具体分析）**：读 [生图能力自适应路由](references/image-gen-routing.md)。
- 先判断**工艺需求**：几何/印章/字母/Favicon 走 `vector-first`；有机角色或质感探索走 `hybrid-ref` / `image-first`。
- 再判断**宿主能力**：具备生图能力的模型（如 Gemini、ChatGPT、Grok 或已挂载生图工具）在判定适合生图时**带参考图直接调用并核验零伪字**；不具备生图能力时，通过 `prompt_forge.py` 输出中英双语生图提示词与本地参考图清单，交由用户在专业生图模型中生成。

## 6 步工作流

脚本统一位于本 Skill 的 `scripts/` 目录（下以 `$S` 代称），全套为零第三方依赖 Python 3.9+ 标准库。

### Step 1 — 灵魂切片 / 血缘检测
读 [发现访谈与 Brand DNA](references/discovery-and-dna.md) 与 [LOGO-DESIGN.md 规范](references/logo-design-spec.md)。
- 快速模式一次最多问 **5 个聚焦问题**（名称与准确中英文写法、面向谁、3–5 个气质词、讨厌什么、首批上线触点）；信息不全时显式列出默认假设并继续。
- 若做个人产品，主动探测母体 `brand-dna.json`，让用户选定血缘继承度：`family` / `endorsed` / `standalone`。
- **完成标准**：写出简短 `brief.md` 与初始 `spec.json`（含 `entity_type`、`inheritance`、色板与原语意图）。

### Step 2 — 词图联想与反陈词滥调
- 明确列出该细分领域的 **5+ 条禁用陈词滥调**。
- 从名称、职能、气质词发散物理关系，交叉提取 **6–9 条一句话概念**，筛选出 **3 个原型与气质明显拉开**的方向，并判定各自工艺路由（`vector-first` / `hybrid-ref` / `image-first`）。
- 含中文或双语时，读 [中英双轨与现代印记](references/cjk-and-seals.md) 并附简短结构选型卡。
- **完成标准**：3 个方向各自能用一句话说清“核心关系”与“谁是主角”，无同类雷同。

### Step 3 — 参数化基因构造、规范成文与生图路由
读 [参数化原型、光学修正与微态](references/parametric-and-lod.md) 与 [生图能力自适应路由](references/image-gen-routing.md)。
- 用 `$S/dna_forge.py` 生成 7 种确定性原型（或 `custom-svg`），一次产齐 `hero` / `standard` / `micro` / `responsive-lod` / `living`、`<slug>-dna.json` 与标准化 `<slug>-LOGO-DESIGN.md`。
- 若方向判定为 `hybrid-ref` / `image-first`：
  - **宿主有生图能力**：基于 `LOGO-DESIGN.md` 与 `prompt_forge.py` 生成的结构化 Prompt（必要时附矢量骨架 PNG）直接调用生图能力，并逐张核验零伪字与构图简洁度；
  - **宿主无生图能力**：运行 `$S/prompt_forge.py --dna <dna.json> --out-dir out/` 交付 `image-gen-prompts.md` 与参考图路径清单。
- **完成标准**：3 个方向的矢量骨架与规范文档落盘（`viewBox="0 0 256 256"`、零 `<text>`、真 `evenodd` 负形），生图分支已按宿主能力准确路由。

### Step 4 — 确定性审计、实景压测与渲染自看
- 跑几何与反 AI 味审计：`python3 $S/sigil_audit.py out/*.svg --bg "<paper>" --dark-bg "<dark>" --strict`
- 跑离线实景压测场（默认灰度裸奔）：`python3 $S/battlefield_sim.py a.svg b.svg c.svg --names "A" "B" "C" --notes "..." --recommend 1 --greyscale -o out/battlefield.html`
- 将候选 SVG 渲染为 PNG 并**用读图工具亲自看图**（未装 Cairo/Chrome 的 Mac 自动走 `qlmanage + sips`），修复任何畸变角、过小细节、Slop 告警或重叠缺陷后重跑。
- **完成标准**：候选主标全部 0 `FAIL`、0 Slop `WARN`，且已目视确认无视觉瑕疵（无渲染后端须明示）。

### Step 5 — Checkpoint 交互定稿（必须停下来）
- 生成离线交互调参工作台：`python3 $S/sigil_lab.py a-dna.json --extra-specs b-dna.json c-dna.json -o out/logo-lab.html`
- 呈现推荐与 3 方向对比、审计分、`battlefield.html`、`logo-lab.html` 及 `LOGO-DESIGN.md`（若无生图能力且需生图，同步附上 `image-gen-prompts.md`）。
- **完成标准**：停在此处等待用户拍板方向与微调参数；未经确认不进入 Step 6 编译整套触点包。

### Step 6 — 全触点编译与冻结规范
读 [触点编译、安全区与展示红线](references/delivery-and-showcase.md)。
- 运行：`python3 $S/compile_touchpoints.py <master.svg> --dna <dna.json> --mode ip|product|both --micro-svg <micro.svg> --living-svg <living.svg> --responsive-svg <responsive.svg> --out-dir dist/`
- 自动冻结 `dist/brand-dna.json`、`dist/LOGO-DESIGN.md`、`dist/prompts/image-gen-prompts.md`（预填真实参考图路径）与 `dist/USAGE-GUIDE.md`。
- 如需终稿高定氛围展示海报：有生图能力时带 `icons/<slug>-master-512.png` 直接调用并检查零变形；无生图能力时交付 `dist/prompts/image-gen-prompts.md` 中的 Showcase Prompt。
- **完成标准**：`dist/` 产物齐全、`LOGO-DESIGN.md` 与 `USAGE-GUIDE.md` 如实标注对比度/审计分/渲染后端限制、终稿复跑 `sigil_audit.py --strict` 通过。

## 脚本速查

| 脚本 | 作用 |
| --- | --- |
| `scripts/sigil_core.py` | SVG 几何解析、WCAG、DNA 血缘合并、多后端渲染（`qlmanage + sips` 修复）与纯标准库 ICO |
| `scripts/dna_forge.py` | 生成 7 种原型 / `custom-svg`，输出三级 LOD + `living` + `dna.json` + `<slug>-LOGO-DESIGN.md` |
| `scripts/prompt_forge.py` | 编译标准化 9 节 `LOGO-DESIGN.md` 与双通道中英 `image-gen-prompts.md` |
| `scripts/sigil_audit.py` | 几何健康度、WCAG 对比度与反 AI 科技味熔断审计（`--strict` / `--json`） |
| `scripts/sigil_lab.py` | 零 CDN 离线交互调参工作台（实时改圆角/笔画/间隙/刻法/表情/配色并导出 SVG & DNA） |
| `scripts/battlefield_sim.py` | 零 CDN 离线实景压测场（像素化、微信/X/GitHub/15-Tab/Dock/水印/CLI） |
| `scripts/compile_touchpoints.py` | 编译全套上线资产 + 冻结 `brand-dna.json`、`LOGO-DESIGN.md`、`prompts/` 与手册 |

## 参考文档路由

| 什么时候读 | 文件 |
| --- | --- |
| Step 1 访谈、陈词滥调黑名单、定义/继承 `brand-dna.json` | [发现访谈与 Brand DNA](references/discovery-and-dna.md) |
| 定义/审校 9 节标准化 `LOGO-DESIGN.md` 规范 | [LOGO-DESIGN.md 规范](references/logo-design-spec.md) |
| 判断是否生图、区分 Gemini/ChatGPT/Grok 直调 vs 输出提示词 | [生图能力自适应路由](references/image-gen-routing.md) |
| 涉及中文名、中英双语锁排、现代朱文/白文印、免商用字体 | [中英双轨与现代印记](references/cjk-and-seals.md) |
| Step 3 选原型参数、做光学修正、配置 LOD 与微动效/CLI Banner | [参数化原型、光学修正与微态](references/parametric-and-lod.md) |
| Step 6 编译触点、核查安全区与 WCAG、解耦生图展示红线 | [触点编译、安全区与展示红线](references/delivery-and-showcase.md) |
