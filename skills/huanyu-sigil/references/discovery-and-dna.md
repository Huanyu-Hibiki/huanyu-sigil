# 发现访谈与 Brand DNA 协议

把模糊审美诉求压缩为可执行的 `brief.md` 与跨仓库可继承的 `brand-dna.json`。

## 1. 快速访谈（最多 5 问）

### 个人 IP 母体（Origin）—— 灵魂切片
抛弃企业 SWOT 问卷，只抓真正能区分“你是谁”的切片：
1. **署名与双语写法**：常用名/英文 Handle/中文笔名（确认大小写与准确字形）。
2. **你是谁、写什么/做什么**：一句话身份 + 目标读者/关注者常在哪里遇到你（微信、X、GitHub、小红书、个人站）。
3. **3–5 个气质词 + 2 个绝对不要的感觉**：例如「克制、有建筑感、东方现代、利落」；不要「赛博霓虹、廉价网红风」。
4. **个人母题与物象**：有没有反复出现在你表达里的意象、器物、空间关系或颜色锚点？
5. **首批上线触点**：圆头像、公众号/微信方标、图文截图水印、主页 Header 或现代落款印。

### 个人产品子体（Product）
1. **产品名、一句话用途与目标用户**：准确中英文拼写及 Slogan。
2. **血缘关系**：是否已有个人 IP 的 `brand-dna.json`？期望 `family` / `endorsed` / `standalone` 哪一档？
3. **3–5 个产品气质词** 与 **最想避开的竞品视觉**。
4. **核心动作/转折隐喻**：产品让用户完成了哪一个瞬间（如「折叠」「归位」「落笔」「连接」「切开噪音」）？
5. **首批触点**：浏览器 Tab Favicon、macOS/iOS Dock 图标、GitHub README、Web 导航栏或 CLI 终端。

信息缺失时不要连环追问：显式写明「我采用的默认假设」，先推进到 Checkpoint 供用户纠偏。

## 2. 细分赛道陈词滥调黑名单

Concept 阶段必须先显式写下本赛道的禁用套路：

| 赛道 | 默认禁用（除非做出极强的反常识重组） |
| --- | --- |
| AI / Agent / LLM | 四角星、闪烁火花、大脑轮廓、神经网络点阵、机器人头像、紫蓝霓虹渐变 |
| 开发者工具 / CLI / SDK | 齿轮、终端 `>_` 生搬硬套、六边形套娃、芯片引脚、无意义节点连线 |
| 写作 / 知识库 / 编辑器 | 鹅毛笔、铅笔图标、打开的书本、气泡框、灯泡 |
| 效率 / SaaS / 财务 | 盾牌、锁头、对勾、折线箭头、硬币/猪猪存钱罐 |
| 摄影 / 音乐 / 生活方式 | 相机镜头、胶片、音符、耳机、咖啡杯、山峰加太阳 |
| 个人 IP / 独立创作者 | 现成黑体首字母圆圈、过度写实 AI 头像重绘、堆砌书法龙飞凤舞和传统繁琐花边 |

## 3. 词图联想（Word Mapping）

从 4 个锚点（**名称 / 动作 / 气质 / 承诺**）各自发散「可绘制的具体关系」而非物件，圈出**两支交叉点**：

```text
名称「脉笺」 → 脉络、节奏、切口、信笺、折痕
动作「记录」 → 落点、停顿、归档、窗口
气质「冷静」 → 等宽、留白、垂直轴、建筑切角
交叉点 → ① 留有侧边光缝的建筑门框（信笺 + 窗口） ② 一条斜切折叠的双色纸带（折痕 + 脉动）
```

每个方向必须能用 **1 句不超过 20 字的话**说清核心关系；若需要一段话解释，直接废弃。

## 4. `brand-dna.json` Schema

```json
{
  "schema_version": "1.0",
  "slug": "huanyu",
  "name": "环宇",
  "name_en": "HUANYU",
  "handle": "huanyu-hibiki",
  "tagline": "独立创造 · 清晰结构",
  "entity_type": "personal-ip",
  "inheritance": "origin",
  "endorsed_by": null,
  "archetype": "modern-seal",
  "params": {
    "corner_ratio": 0.22,
    "stroke_ratio": 0.085,
    "gap_ratio": 0.06,
    "optical_offset_y": -0.015,
    "seal_style": "yang",
    "motif": "arch-gate"
  },
  "palette": {
    "ink": "#141619",
    "accent": "#C84B31",
    "accent_dark": "#E26A50",
    "paper": "#F7F6F2",
    "dark_surface": "#111317"
  },
  "typography": {
    "cjk_font": "Noto Serif SC, Source Han Serif SC, Songti SC, serif",
    "latin_font": "Inter, system-ui, -apple-system, sans-serif",
    "mono_font": "JetBrains Mono, ui-monospace, Menlo, monospace"
  },
  "motion": "stamp-settle",
  "container_style": "squircle",
  "cliche_blacklist": ["四角星", "齿轮", "现成字体首字母圆圈"]
}
```

## 5. 三档血缘继承语义

| 模式 | 继承自母体 `brand-dna.json` 的字段 | 子体保留独立 | 适用场景 |
| --- | --- | --- | --- |
| `family`（家族同源） | `ink` / `paper` / `dark_surface` / `accent` / `accent_dark` / `corner_ratio` / `container_style` / `motion` / `typography` | `slug`、`name`、`tagline`、`archetype`（可同可异）与 `params` 内核心符号 | 个人工具矩阵，强化强家族归属感（类似 Linear / JetBrains） |
| `endorsed`（隐性联名） | `ink` / `paper` / `dark_surface` / `corner_ratio` / `container_style` + 自动写入 `endorsed_by` | `accent` / `accent_dark`、`archetype`、`motion`、部分参数 | 独立面向市场的个人产品，同时暗藏创作者血缘 |
| `standalone`（完全独立） | 不继承（仅记录 `inheritance: "standalone"`） | 全部字段独立 | 面向完全不同受众、刻意解耦个人身份的实验项目 |
