# `LOGO-DESIGN.md` 标准化规范（v1.0）

仿照前端设计系统里的 `DESIGN.md`，为每个个人 IP 或个人产品沉淀一份**人机共读、跨工具通用**的单一真相源规范文件 `LOGO-DESIGN.md`。无论后续交给代码生成器、设计师、还是 Gemini / ChatGPT / Grok 等生图模型，都读这一份标准，避免每次重画风格漂移。

## 1. 标准 9 节结构

所有由 `prompt_forge.py`、`dna_forge.py` 与 `compile_touchpoints.py` 生成的 `LOGO-DESIGN.md` 均包含以下 9 节：

| 节号 | 标题 | 核心定义要素 |
| --- | --- | --- |
| **1** | **Identity & Lineage** | 中英文名、Handle、Slogan、实体类型（`personal-ip` / `personal-product`）、血缘模式（`origin` / `family` / `endorsed` / `standalone`）与母体归属、唯一主角与核心隐喻 |
| **2** | **Form & Line Grammar** | 原型（`archetype`）、线条样式（硬朗直角 / 建筑微圆 / 温润有机 / 印刻实块）、笔画粗细比（含 `@256px` 与 `@16px` 像素换算）、最小间隙、圆角张力、端点/转角、精确角度集、光学重心偏移与负形规则（真 `evenodd`） |
| **3** | **Color System** | `ink` / `accent` / `accent_dark` / `paper` / `dark_surface` 的 Hex 与 RGB、70/20/10 面积配比、WCAG 对比度、单色/反白/色底自动替换策略 |
| **4** | **Typography & CJK Lockup** | 开源免商用中文 / 英文 / 等宽字体族、中文「先字后概念：低可见度改造优先」与结构选型卡、双语共享基线与锁排间距模数、转曲授权提醒 |
| **5** | **Optical Scale & LOD** | `Hero (>=128px)`、`Standard (32–128px)`、`Micro (16–24px)` 细节增减表与最小可用尺寸 |
| **6** | **Container & Safe Zones** | 容器圆角（Squircle `22.5%` / 圆形 `50%`）、四周 `>=15%` 留白、圆形头像 `62%` 与微信方标 `66%` 安全区、PWA Maskable `80%`、Social Banner 左下避让区 |
| **7** | **Living Motion & Terminal Identity** | 微动效语法（`stamp-settle` / `slit-breathe` / `fold-unfold` / `none`）、强制 `prefers-reduced-motion` 守卫、CLI 字符标风格 |
| **8** | **Rendering & Image-Gen Contract** | 推荐工艺路由（`vector-first` / `hybrid-ref` / `image-first`）、正向视觉锚定词、负面约束（Negative Prompt）与行业陈词滥调黑名单 |
| **9** | **Hard Don'ts & Quality Gate** | 不可破红线清单、当前 `sigil_audit.py` 分数与 0 FAIL / 0 Slop Gate 标准 |

## 2. 怎么消费 `LOGO-DESIGN.md`

- **写给 Agent**：在扩写衍生子产品标、修改旧标、生成海报或审查视觉一致性时，先读仓库根目录或 `dist/LOGO-DESIGN.md`；任何偏离规范的调整须同步回写 `brand-dna.json` 并重新编译。
- **写给生图模型**：`prompt_forge.py` 直接读取 `brand-dna.json` 中的线条、圆角、色板、禁用词与推荐路由，自动把本规范翻译成**精确可粘贴的中英双语生图 Prompt**。
- **与 `brand-dna.json` 的关系**：
  - `brand-dna.json` 是**机器可读参数真相源**（供 `dna_forge.py`、`sigil_lab.py`、`compile_touchpoints.py` 消费）；
  - `LOGO-DESIGN.md` 是**语义化规范说明书**（供人、代码 Agent 与外部生图/设计工具消费）；
  - 两者同步生成、禁止人工单侧改写造成漂移。

## 3. 最小必填项（手写或自定义原型时）

若用户不经 `dna_forge.py`、而是自带手写 `custom-svg` 撰写 `LOGO-DESIGN.md`，至少须写明：
1. 唯一主角与一句话核心关系；
2. 线条粗细/圆角/端点与负形原则；
3. 主墨 + 强调色 + 浅底 + 深底 Hex；
4. 中英字体配对与禁用陈词滥调清单；
5. 推荐工艺路由（`vector-first` / `hybrid-ref` / `image-first`）。
