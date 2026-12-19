---
name: novel-structure-deconstructor
description: 拆解小说的大纲、章纲、单章构成、语言构成与人味纹理，产出可喂给写作 AI 的结构化创作包（Novel Pack），并支持按包生成与审计文本。用于：分析小说结构、提炼作者写法、将小说转成写作约束或提示词、判断并改写 AI 味文本。
---

# 小说结构拆解器（Novel Structure Deconstructor）

目标：把一本小说拆成**可迁移的写作依据**（Novel Pack），让另一个 AI 在没有原文的情况下，也能按相同的结构、章法、语感和“人味”约束写出新文本。产物不是读后感，也不是剧情缩写。

## 当前版本范围

- v0.1.1 已实现：**全书大纲层（含 0.1.1 契约加固）**。加固内容包括：锚点格式校验、synopsis/notes 的 `source_map`、按角色记录获知状态、结构化节律模式、以及“事实/推断/评价/未知”的标注纪律。
- 尚未实现：章纲、单章构成、语言构成、人味纹理、按包生成、文本审计。用户需要这些时，先说明当前只完成大纲层；不要引用尚不存在的参考文件，也不要把大纲层包装成完整拆解。
- 详细方法与字段定义：`references/deconstruct-outline.md`
- 输出契约：`schemas/outline.schema.json`
- 空白模板：`templates/manifest.yaml`、`templates/outline.json`
- 完整示例：`examples/original-demo/`

## 工作流程：全书大纲层

1. **确认输入**：弄清楚原文在哪里、以什么形式提供（全文、分章文本、梗概、研究摘要、笔记），以及语言、章数与来源。
   - 只有全文/分章文本才能声称读了原书；`partial-text` 要写明缺哪些单元。
   - 梗概、研究摘要、百科/书评整理：`source_type` 用 `synopsis`；作者笔记/设定/访谈用 `notes`。两者都必须建立 `source_map`，`total_words` 写 `null`，所有获知时点只表示**所给输入中的位置**，不是原著叙事时点；不得声称读过原文。
2. **建立锚点与来源映射**：卷 `p01`、章 `ch01`、场景 `ch01-s02`、无章节输入 `src01`。沿用源标题，但 ID 必须稳定；章节按阅读顺序编号。所有 `src` 单元都要在 `source_map` 中给出 `anchor` 与 `label`；使用 `src` 时 `coverage.units_read` 必须能在 `source_map` 中找到。
   - 锚点字段只写锚点 ID；`characters_learn_at[].at` 额外允许 `prior`、`never`、`unknown` 三个状态值，其他位置不得写解释文字。
   - 上下文装不下全书时，分卷/分章阅读，并如实记录哪些单元真正读过。
3. **两遍阅读**：
   - 第一遍看全局：主线、结构模型、幕/卷边界、核心转折、主要人物弧。
   - 第二遍回查：伏笔与回收、信息差、节奏与情绪曲线；只把能指到具体锚点的证据写进产物。
4. **写产物**到用户指定目录；未指定则用 `packs/<book-slug>/`：
   - `manifest.yaml`，按 `templates/manifest.yaml` 生成。
   - `outline.json`，按 `schemas/outline.schema.json` 的结构生成。
5. **推断审计**：在写完后、汇报前逐项检查。
   - 每个关键结论都要判定为**原文事实 / 合理推断 / 评价性判断 / 未知**；不得把四者混写。
   - 不得把动作的未明示后果（挂电话≠取消交易）、未写明的因果（并列≠同源）、人物内心信念/动机（“她起初相信……”）、未展示的重复频率（“每年上弦”）写成事实。
   - 合理推断使用“从……看 / 可能 / 暗示 / 据……回述”等措辞；高影响推断要写入 `open_questions` 或 `limitations`。
   - `confidence: high` 只用于有直接证据且锚点已核对的原文事实；`synopsis`/`notes` 输入最高 `medium`。
   - 核对：`known_by` 与 `characters_learn_at` 是否一致；`paid` 是否有明确的 `paid_at`；`stages` 是否按阅读顺序且不是静态人物配置；`rhythm.unit_type`、模式证据、`key_anchors` 是否符合定义。
   - 引文与指代保持原字，不把压缩改写放进引号；`open_questions` 的提问前提也不能预设未证实的因果/手段；摘要内部的数字或说法矛盾要写进 `limitations`/`open_questions`。
   - 核心设定（世界规则、关键组织、力量体系）必须进入 `premise`/`structure`/`arcs`/`ledgers` 的正文分析，不能只写在 `source_map` 注记。
6. **自检**：使用 `references/deconstruct-outline.md` 的自检清单；JSON 可解析；字段齐全；所有锚点真实存在（或为合法 `src`）；推断与事实分开；低置信度与未确定项已标注。
7. **汇报**：给出产物路径、实际覆盖范围、3–5 条最有用的可迁移规则、未确定项。不要复述整份 JSON。

## 硬性规则

- **证据优先**：没有读到的内容不编造锚点、不假装确定。无法核实时标为 `confidence: low`，或写进 `limitations` / `open_questions`。
- **推断不冒充事实**：原文没写的结果、因果、信念、动机、频率、人物评价，不能写成确定句；必要时降置信度并披露。原文未交代死亡时不用“留下的/遗物/已故”等暗示措辞；在场/看见不等于知情。具体禁止写法与改写示例见参考文档。
- **信息账本**：它是“关键事实 + 知情变化”账本，不是事件流水账，只收会改变知情状态、伏笔/承诺或故事判断的事实，不逐拍复制 `parts`/`arcs`。一条 `fact` 只承载一个故事世界命题（不要塞入多步事件链、获知说明或“某人回述”框架）；`known_by` 只列有“看见/知道”文本依据的已登记角色 `characters[].id`；`characters_learn_at` 用对象数组记录有判断价值的角色状态（锚点 / `prior` / `never` / `unknown`，未列出的角色是“未评估”）；`reader_learns_at` 在 synopsis/notes 中只表示摘要位置。
- **锚点纪律**：锚点字段只放合法 ID，不写“ch01（陆青）；……”这类说明；不使用未定义格式；时间线外溢、倒序阶段、静态人物配置都不算有效证据。身份/职位取得本身不是转折点，除非原文明确呈现取得事件及方向变化。
- **可迁移规则**：`transferable_rules` 写“怎么用 + 何时用 + 避免什么”，不要写“文风细腻”这类形容词；`evidence` 必须支持 `rule` 所写的机制，不能把相关/并列写成因果；证据不足时降低 `confidence`。`synopsis`/`notes` 中规则只能作为候选假设，不要引入摘要没有的时点、数量或规范性步骤。
- **区分**：作者手法与类型惯例；原文事实与拆解者推断；已读与未读。
- **不搬运**：不复制原书长段文字，不把原书的人物、设定、情节当作新作素材；只提炼手法与结构约束。
- **按需加载**：执行某一步时只读取本 skill 当前需要的资源，不要把参考文档整篇复述给用户。
- **语言跟随用户**；用户未指定时用中文。

## 资源地图

| 资源 | 何时读 |
|---|---|
| `references/deconstruct-outline.md` | 执行大纲层拆解前 |
| `schemas/outline.schema.json` | 写 `outline.json` 或校验时 |
| `templates/outline.json` | 需要空白骨架时 |
| `templates/manifest.yaml` | 新建创作包时 |
| `examples/original-demo/` | 需要参考一个完整大纲层示例时 |
