# Handoff — `huanyu-sigil` v0.2.0

## 新鲜度锚点
- **生成时间**：`2026-12-23 11:10 +08:00`
- **主体仓库**：`/Users/kabuto/Desktop/huanyu-hibiki/coding/repos/huanyu-sigil`
- **当前分支 / Commit SHA**：`master` / `unborn HEAD`（已执行 `git init`，尚未创建首个 commit，无远端）
- **工作区状态**：dirty（全部 v0.2.0 文件处于未跟踪 `??` 状态：`.gitignore`、`AGENTS.md`、`CLAUDE.md`、`LICENSE`、`README.md`、`examples/`、`skills/`、`tests/`、`docs/`）
- **运行环境实测**：macOS、Python `3.9.6`、Node `v24.21.0`、`rsvg-convert`（已可用，输出真透明 PNG）与 `qlmanage` + `sips` 兜底

---

## 1. 当前目标与可判定完成标准
打造并持续演进面向**个人 IP / 个人品牌**与**个人产品**的 Logo 基因设计与触点编译 Skill：`huanyu-sigil`（当前版本 `0.2.0`）。

可判定完成标准（本阶段已全部达成）：
- 零第三方依赖内核（Python 3.9+ 标准库 + 离线零 CDN 单文件 HTML）在当前机器端到端跑通；
- 6 条差异化创新支柱 + 标准化 9 节 `LOGO-DESIGN.md` + 双通道自适应生图路由（有生图能力直调 vs 无生图能力输出提示词与参考图清单）全部落地；
- `python3 -m unittest discover -s tests -v` 全量通过，`sigil_audit.py --strict` 0 FAIL / 0 WARN；
- 两个真实演练示例（个人 IP「环宇」+ `endorsed` 血缘继承产品「脉笺」）完成 `dist/` 编译与目视验图。

## 2. 已确认决策与明确不做（Out of Scope）
**已确认决策（用户拍板）**：
- 命名：`huanyu-sigil`（取拉丁语 *sigillum* 印章/信物之意，与 `huanyu-stilus` 成对），目录位于 `/Users/kabuto/Desktop/huanyu-hibiki/coding/repos/huanyu-sigil`。
- 技术栈：零外部依赖内核（纯 Python 3.9+ 标准库 + 离线零 CDN HTML），自动探测渲染后端。
- 全部 6 条创新支柱均纳入 v1：① 参数化基因工作台（`dna_forge.py` + `sigil_lab.py`）；② IP–产品血缘协议（`brand-dna.json` + `family`/`endorsed`/`standalone`）；③ 触点编译器（`compile_touchpoints.py`）；④ 中英双轨与东方现代印记；⑤ 反 AI 味审计与真实数字战场模拟器；⑥ 光学 LOD + `prefers-reduced-motion` 数字微态 + CLI Banner。
- v0.2.0 增强：① 生图路由拆为「任务形态判别（具体问题具体分析）」+「宿主生图能力双通道（Gemini/ChatGPT/Grok 等有生图能力时按需直调，无生图能力时输出双语提示词与参考图清单）」；② 新增类似 `DESIGN.md` 的标准化 9 节 `LOGO-DESIGN.md` 规范。

**明确不做（Out of Scope）**：
- 不强绑付费生图 API Key（默认零依赖纯本地运行，生图能力保持宿主自适应/可选外挂）；
- 不在 `huanyu-sigil` 内置第三方商标 SVG 图库（避免体量膨胀与版权灰区）；
- 不在主标 SVG 中强塞 LLM 盲写复杂汉字 `<path>`，也不把位图氛围图当正式 Logo 源文件；
- 未改动 `huanyu-home` 仓库，未推远端。

## 3. 已完成进展与客观证据
### 核心文件指针
- 仓库规范：[AGENTS.md](../../AGENTS.md) · [CLAUDE.md](../../CLAUDE.md)（`@AGENTS.md`）· [README.md](../../README.md) · [LICENSE](../../LICENSE) · [.gitignore](../../.gitignore)
- Skill 入口：[skills/huanyu-sigil/SKILL.md](../../skills/huanyu-sigil/SKILL.md)（96 行，`metadata.version: "0.2.0"`）
- 6 篇按需参考（总计 337 行，全部 `<= 96` 行）：
  - `skills/huanyu-sigil/references/discovery-and-dna.md`（96 行）
  - `skills/huanyu-sigil/references/logo-design-spec.md`（37 行，9 节 `LOGO-DESIGN.md` v1.0）
  - `skills/huanyu-sigil/references/image-gen-routing.md`（46 行，双层自适应生图路由）
  - `skills/huanyu-sigil/references/cjk-and-seals.md`（58 行）
  - `skills/huanyu-sigil/references/parametric-and-lod.md`（49 行）
  - `skills/huanyu-sigil/references/delivery-and-showcase.md`（51 行）
- 7 个零依赖 Python 脚本（`skills/huanyu-sigil/scripts/`）：
  - `sigil_core.py`（SVG 几何解析、WCAG、DNA 血缘合并、自动探测渲染后端、纯标准库 ICO、`qlmanage >= 512 + sips` 修复与中文 `slug` 回退）
  - `dna_forge.py`（7 种原型 + `custom-svg`，同步产出 `hero`/`standard`/`micro`/`responsive-lod`/`living`/`dna.json`/`<slug>-LOGO-DESIGN.md`；已修复 `character-badge` 耳朵与头部 `evenodd` 重叠掏空）
  - `prompt_forge.py`（编译 9 节 `LOGO-DESIGN.md` 与双通道中英 `image-gen-prompts.md`）
  - `sigil_audit.py`（几何、WCAG 与反 AI 科技味熔断审计，`--strict` / `--json`）
  - `sigil_lab.py`（已修复 `HTML_TEMPLATE` 改为 raw string `r"""` 解决 JS `SyntaxError`；默认浅底、色底/暗底自适应反色、补齐 `slit-monogram` 16 字母与刻法/表情次级选择器、修复 `character-badge` 圆耳重叠）
  - `battlefield_sim.py`（零 CDN 离线实景压测场：灰度裸奔、微信/X/GitHub/15-Tab/Dock/水印/CLI）
  - `compile_touchpoints.py`（全触点编译 + 自动产出 `dist/LOGO-DESIGN.md`、`dist/prompts/image-gen-prompts.md`、`dist/USAGE-GUIDE.md`；已修复 `favicon.svg` 重复 `class` 属性）
- 测试：[tests/test_huanyu_sigil.py](../../tests/test_huanyu_sigil.py)
- 双场景端到端示例：
  - `examples/01-personal-ip-huanyu/`（个人 IP「环宇 / HUANYU」，`modern-seal` 朱文印，`dist/` 33 文件）
  - `examples/02-personal-product-pulsepad/`（个人产品「脉笺 / PulsePad」，`endorsed` 继承环宇 DNA，`portal-frame`，`dist/` 34 文件）

### 已核验命令与结果
- `python3 -m unittest discover -s tests -v` → **12/12 PASS**（`0.338s`，含 `prompt_forge`、`character-badge` 三耳型分离路径、全部生成 HTML 的 `node --check` 与 Node `vm` DOM 交互冒烟）
- `python3 skills/huanyu-sigil/scripts/sigil_audit.py examples/01-personal-ip-huanyu/dist/svg/huanyu-master.svg examples/01-personal-ip-huanyu/dist/svg/huanyu-micro.svg examples/02-personal-product-pulsepad/dist/svg/pulsepad-master.svg examples/02-personal-product-pulsepad/dist/svg/pulsepad-micro.svg --bg "#F7F6F2" --dark-bg "#111317" --strict` → 4 份全部 **`99/100`**（0 FAIL / 0 WARN，仅预期 `INFO [dark-contrast-note]`）
- 渲染后端：本机最新重编译已命中 **`rsvg-convert`**（真透明 PNG）；前期也目视验证了 `huanyu` / `pulsepad` 主标、Micro、`watermark-light`、`social-banner-1500x500`、`og-card-1200x630` 与修复后的 `character-badge`（`round` 耳 + `curious` 表情，无月牙重叠空洞）。
- 浏览器验证：`ego-browser` 实测打开 `examples/01-personal-ip-huanyu/work/logo-lab.html` 确认首屏 SVG/滑块/刻法/底色/`slit-monogram` 字母 `K` 联动正常；用户亦回传截图确认 `logo-lab.html` 正常显示交互。
- 卫生检查：`find . -name '__pycache__' -o -name '*.pyc'` 为空。

## 4. 阻塞点、未决假设与已知风险
- **尚未提交首个 git commit / 无远端**：仓库仅执行了 `git init`，跨机接手前需先确认并提交首个 commit（以及按需建远端仓库）。
- **尚未安装/登记到全局与 Home Repo**：尚未将 `skills/huanyu-sigil` 软链到 `~/.agents/skills/huanyu-sigil`，也尚未在 `huanyu-home/repos/projects.md` 登记。
- **外部生图接口未实调**：`prompt_forge.py` 生成的 Gemini / ChatGPT / Grok / Recraft V3 / Ideogram / Midjourney 双语 Prompt 与参考图路径已通过单测与内容核查，但未在真实外部生图模型 API 上跑过实图回归。
- **历史 `ego-browser` 小坑**：`file://` 页面在 `ego-browser` 中 `captureScreenshot` 易超时（`evaluate` / DOM 断言正常）；如需截图验证可先起临时本地 HTTP server 或直接用 `rsvg-convert` 渲染 SVG。
- **双机跨环境提示**：`huanyu-home` 有另行修改（`M repos/projects.md`、`M repos/sandbox.md`），与本仓库无关，下一棒请勿混改或误提交。

## 5. 推荐下一棒动作
1. 先读 [AGENTS.md](../../AGENTS.md) 与 [skills/huanyu-sigil/SKILL.md](../../skills/huanyu-sigil/SKILL.md)。
2. 运行基准检查确认环境一致：
   ```bash
   cd /Users/kabuto/Desktop/huanyu-hibiki/coding/repos/huanyu-sigil
   git status -s && python3 -m unittest discover -s tests -v
   ```
3. 与用户确认下一步收口方向（三选一或组合）：
   - 执行首个 `git add` + `git commit` 固化 `v0.2.0` 基线；
   - 软链到本机技能目录：`ln -s /Users/kabuto/Desktop/huanyu-hibiki/coding/repos/huanyu-sigil/skills/huanyu-sigil ~/.agents/skills/huanyu-sigil`（并在 `huanyu-home/repos/projects.md` 登记）；
   - 用真实个人 IP / 新个人产品需求实跑一次完整工作流（含在具备生图能力的模型上实测 `image-gen-prompts.md` 效果），根据实图反馈微调 Prompt 模板或新增原型。
4. 接手核验完成后，按汇合点协议将本文件移入 `docs/handoff/archive/`。
