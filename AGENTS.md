# huanyu-sigil AGENTS.md

## 项目简介
- 定位：面向个人 IP / 个人品牌与个人产品的 Logo 基因设计与触点编译 Skill（`朱白 · huanyu-sigil`，取传统篆刻「朱白相生、计白当黑」与拉丁语 *sigillum*「印章 / 信物」之义，与 `huanyu-stilus` 铁笔成对）。
- 技术栈：零第三方依赖内核（Python 3.9+ 标准库 + 离线零 CDN 单文件 HTML）；自动探测本地渲染后端（`cairosvg` / `rsvg-convert` / `inkscape` / `resvg` / Chrome / macOS `qlmanage`），可选解耦生图展示。
- 核心链路：灵魂切片 / 血缘检测 → 词图联想与反陈词滥调 → 参数化基因构造与规范成文（`dna_forge.py` + `prompt_forge.py`）→ 按任务形态与宿主生图能力双通道执行 → 黑白裸奔审计与实景压测（`sigil_audit.py` + `battlefield_sim.py`）→ 离线交互微调定稿（`sigil_lab.py`）→ 全触点编译上线资产（`compile_touchpoints.py`）。

## 开发约定
- 快测：`python3 -m unittest discover -s tests -v`
- 重测：端到端运行 `examples/01-personal-ip-huanyu` 与 `examples/02-personal-product-pulsepad`，渲染 SVG 为 PNG 并肉眼复核视觉平衡与 16px 清晰度
- 门禁：
  - 全部 `.py` 顶部声明 `from __future__ import annotations` 与 `sys.dont_write_bytecode = True`，零第三方依赖，兼容 Python 3.9.6
  - 离线 HTML 零外网 CDN（无 `http://` / `https://` 脚本、样式或字体）
  - 生成的 SVG 零 `<text>`、零假白色挖孔（必须 `fill-rule="evenodd"` 或分离路径）、零 `__pycache__` 入库
  - 单 Markdown 文件 `<= 400` 行（`SKILL.md` 与 `references/*.md` 目标 `<= 250` 行）
- 高风险目录：`skills/huanyu-sigil/SKILL.md` 与 `skills/huanyu-sigil/scripts/sigil_core.py`（改动需同步跑全量单测与双示例校验）
- 产物目录：演练与示例统一放 `examples/`，不污染 `skills/huanyu-sigil/`
