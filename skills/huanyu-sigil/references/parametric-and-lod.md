# 参数化原型、光学修正与微态

把 LLM 最擅长的「概念与审美判断」和确定性代码最擅长的「精确几何与光学数学」解耦，并原生生成多尺度分级与数字微态。

## 1. 7 个参数化原型 + `custom-svg`

均在整数画布 `viewBox="0 0 256 256"` 上构造，坐标保留 `<= 2` 位小数，斜角严格锁定 `0/15/30/45/60/75/90°`，所有负形洞口使用真实 `fill-rule="evenodd"` 或独立分离路径。

| 原型 (`archetype`) | 几何语言 | 最适合场景 | 专属参数 |
| --- | --- | --- | --- |
| `modern-seal` | 现代微圆方印 + 内部结构骨 + 可选微光角缝 | 中文个人 IP、作者落款、独立工作室 | `seal_style`: `yang` / `yin`；`motif`: `arch-gate` / `grid-cut` / `monogram-h` / `twin-pillars` / `cross-slit` |
| `slit-monogram` | 粗体几何字母骨 + 精准斜角光缝切分 | 首字母强识别产品/IP | `glyph`: `H/S/A/M/P/K/N/V/X/O/C/L/T/E/Z/frame`；`cut_angle_deg`: `0/15/30/45/60` |
| `folded-ribbon` | 双平面几何折带（对标逻辑折叠感） | AI 工具、数据流、笔记/编译产品 | `fold_angle`: `15/30/45` |
| `portal-frame` | 不对称建筑框景 + 内部锚点窗口/主柱 | 编辑器、写作、知识管理、沉静 IP | `inner_offset`: `-0.12..0.12`；`opening_ratio`: `0.28..0.55` |
| `interlock-link` | 180° 旋转咬合的双钩几何环 | 协作、同步、工作流、桥梁类产品 | `ring_thickness` 通过 `stroke_ratio` 控制 |
| `keystone-stack` | 2–3 层错落建筑石块 + 顶部重音拱心石 | 架构、底座、组件库、方法论品牌 | `slab_count`: `2/3`；`step_offset`: `0..0.14` |
| `character-badge` | 极简几何小角色轮廓 + `evenodd` 真实镂空眼眸 | 友好创作者 IP、轻社区、趣味小工具 | `ear_style`: `cat/round/crest`；`expression`: `calm/wink/curious` |
| `custom-svg` | 包装自定义手写纯净 SVG | 已有定制草图或超出上述原型范围时 | `custom_svg_path` |

## 2. 光学修正硬标准

数学绝对居中/等宽往往看起来“歪”或“肥”，需遵循 4 条光学法则：
1. **过冲（Overshoot）**：圆形、尖角比矩形平顶/平底略微伸出 `1.5%–3%` 视觉线，否则显得更矮。
2. **反白变粗补偿（Irradiation）**：深底白字会显得膨胀约 `5%–10%`；深底反白与暗黑 favicon 尽量确保内部间隙宽松（`gap_ratio >= 0.06`）。
3. **光学居中偏移（Optical Offset Y）**：视觉中心略高于几何中心。上重下轻或带耳饰/圆弧的图标建议 `optical_offset_y` 取 `-0.01` 至 `-0.025`（上移 1–2.5%）。
4. **单色优先验证**：哪怕终稿为双色（墨色 + 强调色），也必须先验证全黑单色版是否仍能讲清全部核心关系。

## 3. 三级光学 LOD（Optical Level of Detail）

拒绝“256px 海报图硬缩到 16px”。`dna_forge.py` 自动按比例输出 4 个文件：

| 档位 | 目标尺寸 | 光学策略 |
| --- | --- | --- |
| `hero` | `>= 128px` | 完整细节、细腻切角与辅助重音点，适于主页 Hero 与展示板 |
| `standard` | `32–128px` | 均衡主标，用于导航栏、README、社媒卡片与日常母版 |
| `micro` | `16–24px` | 笔画加粗 `+20%`、间隙加宽 `+25%`、剔除次要微重音，确保浏览器 16px Tab 清晰锐利 |
| `responsive-lod` | 全尺寸自适应 | 单文件内嵌 `.lod-micro` / `.lod-standard` / `.lod-hero`，经 `@media (max-width)` 自动切换 |

## 4. 数字微态（Living Micro-States）与无障碍

`<slug>-living.svg` 与 `BrandLogo.tsx` 仅提供克制、与概念强绑定的微动效，并**强制包在 `@media (prefers-reduced-motion: no-preference)` 内**：
- `stamp-settle`（印章落定）：轻柔缩放 `0.94 → 1` + 微弱沉降，模拟盖印瞬间（适合 `modern-seal` / 个人 IP）。
- `slit-breathe`（光缝呼吸）：强调色构件做 4.5s 低频透明度/微移呼吸（适合 `portal-frame` / `slit-monogram`）。
- `fold-unfold`（折面展开）：次级折带微幅展开归位（适合 `folded-ribbon` / `interlock-link` / `keystone-stack`）。
- `none`：完全静态（适合极端克制或嵌入式环境）。

## 5. CLI / 终端 ASCII Banner

`compile_touchpoints.py` 针对 `product` / `both` 模式自动把产品 `micro` 轮廓或几何骨架与名称编译为 `cli-banner.txt`（纯 Unicode 方块/细线字符，兼容 macOS / Linux / Windows 现代等宽终端，无强制彩色依赖），可直接放进 CLI `--help` 或启动屏。
