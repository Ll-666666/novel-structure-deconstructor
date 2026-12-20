---
name: novel-structure-deconstructor
description: 拆解小说的大纲、章纲、单章构成、语言构成与人味纹理，或根据一句话设定生成全书大纲，产出可喂给写作 AI 的结构化创作包（Novel Pack）。用于：分析小说结构、提炼作者写法、把小说转成写作约束或提示词、根据设定生成大纲、判断并改写 AI 味文本。
---

# 小说结构拆解器（Novel Structure Deconstructor）

目标：把一本小说拆成**可迁移的写作依据**（Novel Pack），让另一个 AI 在没有原文的情况下，也能按相同的结构、章法、语感和“人味”约束写出新文本。产物不是读后感，也不是剧情缩写。

## 模式选择

- **拆解模式**：用户提供已有文本（全文、分章、梗概、研究摘要、笔记），要求“拆解/分析”时，按下面的工作流执行，读 `references/deconstruct-outline.md`。
- **生成模式**：用户提供一句话设定或点子，要求“生成大纲/结构”时，读 `references/generate-outline.md`，输出 `source_type=generated` 的 Novel Pack；不要套用下面的拆解工作流。
   - 第一层：一句话 → 全书大纲（`layer=global`）。
   - 第二层：已有第一层全局大纲时，指定某卷/部 → 卷内章纲（`layer=volume`、`granularity=chapter`）。
   - 第三层：已有第二层卷内章纲时，指定某章 → 单章场景构成（`layer=chapter`、`granularity=scene`）。

## 当前版本范围

- v0.3.0 已实现：**全书大纲层 + 分层生成协议的第一、二、三层**。拆解模式保留 v0.1.3 的全部精度加固；生成模式第一层 `layer=global`（一句话 → 全书大纲），第二层 `layer=volume`（由全局大纲展开一卷 → 卷内章纲），第三层 `layer=chapter`（由卷内章纲展开一章 → 单章场景构成）。`generation` 元数据含 premise/constraints/assumptions/layer/granularity/parent/scope。语言构成、人味纹理与按包生成正文仍未实现。
- 尚未实现：章纲、单章构成、语言构成、人味纹理、按包生成、文本审计。用户需要这些时，先说明当前只完成大纲层；不要引用尚不存在的参考文件，也不要把大纲层包装成完整拆解。
- 详细方法与字段定义：`references/deconstruct-outline.md`
- 输出契约：`schemas/outline.schema.json`
- 空白模板：`templates/manifest.yaml`、`templates/outline.json`
- 完整示例：`examples/original-demo/`

## 工作流程（拆解模式）：全书大纲层

1. **确认输入**：弄清楚原文在哪里、以什么形式提供（全文、分章文本、梗概、研究摘要、笔记），以及语言、章数与来源。
   - 只有全文/分章文本才能声称读了原书；`partial-text` 要写明缺哪些单元。
   - 梗概、研究摘要、百科/书评整理：`source_type` 用 `synopsis`；作者笔记/设定/访谈用 `notes`。两者都必须建立 `source_map`，`total_words` 写 `null`，所有获知时点只表示**所给输入中的位置**，不是原著叙事时点；不得声称读过原文。
2. **建立锚点与来源映射**：卷 `p01`、章 `ch01`、场景 `ch01-s02`、无章节输入 `src01`。沿用源标题，但 ID 必须稳定；章节按阅读顺序编号。所有 `src` 单元都要在 `source_map` 中给出 `anchor` 与 `label`；使用 `src` 时 `coverage.units_read` 必须能在 `source_map` 中找到。
   - 锚点字段只写锚点 ID；`characters_learn_at[].at` 额外允许 `prior`、`never`、`unknown` 三个状态值，其他位置不得写解释文字。
   - 上下文装不下全书时，分卷/分章阅读，并如实记录哪些单元真正读过。
3. **两遍阅读**：
   - 第一遍看全局：主线、结构模型、幕/卷边界、核心转折、主要人物弧。
   - 第二遍回查：伏笔与回收、信息差、节奏与情绪曲线、关键引语的说话人/对象/场合、终章最后场景、主要人物/意象；只把能指到具体锚点的证据写进产物。
4. **写产物**到用户指定目录；未指定则用 `packs/<book-slug>/`：
   - `manifest.yaml`，按 `templates/manifest.yaml` 生成。
   - `outline.json`，按 `schemas/outline.schema.json` 的结构生成。
   - full-text 输入必须填写 `ending`（最后场景与结局）、`themes`（主题清单）、`motifs`（意象/母题）；这些字段是后续审计/写作的抓手，不能省略。
5. **推断审计**：在写完后、汇报前逐项检查。
   - 每个关键结论都要判定为**原文事实 / 合理推断 / 评价性判断 / 未知**；不得把四者混写。
   - 不得把动作的未明示后果（挂电话≠取消交易）、未写明的因果（并列≠同源）、人物内心信念/动机（“她起初相信……”）、未展示的重复频率（“每年上弦”）写成事实。
   - 合理推断使用“从……看 / 可能 / 暗示 / 据……回述”等措辞；高影响推断要写入 `open_questions` 或 `limitations`。
   - `confidence: high` 只用于有直接证据且锚点已核对的原文事实；`synopsis`/`notes` 输入最高 `medium`。
   - 核对：`known_by` 与 `characters_learn_at` 是否一致；`paid` 是否有明确的 `paid_at`；`stages` 是否按阅读顺序且不是静态人物配置；`rhythm.unit_type`、模式证据、`key_anchors` 是否符合定义。
   - 引文与指代保持原字，不把压缩改写放进引号；`open_questions` 的提问前提也不能预设未证实的因果/手段；摘要内部的数字或说法矛盾要写进 `limitations`/`open_questions`。
   - 核心设定（世界规则、关键组织、力量体系）必须进入 `premise`/`structure`/`arcs`/`ledgers` 的正文分析，不能只写在 `source_map` 注记。
   - **说话人/场合/时间核对**：任何引语或转述都要回看上下文，确认是谁对谁、在哪个场景、哪个时间；同一章内的不同场景（例如牢房与公堂）不得合并。时间词（前/后、次日、若干年前）要逐处核对。
   - **终章与人物覆盖**：`ending.summary` 必须承接最后一章的关键动作、最后台词或核心意象，以及最后段落对前文意象的类比/回忆；不能只写主题总结；主线 `resolution` 要与 `ending` 一致。人物账本要覆盖有独立功能/反复出现的具名人物，次要人物可用 `null` 表示未说明，未列入的重要人物写进 `coverage.limitations`。
   - **主题/意象覆盖**：`themes` 至少覆盖主主题与重要次主题，`motifs` 收反复出现并有叙事/主题功能的物件、空间、身体标记或图像；每项都要有锚点。
   - **主语与回归核对**：确认谁做了什么/谁付钱/谁报信/谁获知及其所在章；不要把相邻句子的动作换主语或错章。`total_words` 要包含生僻字/扩展区汉字；`ending` 必须自己承接最后的核心意象，即使 `motifs` 也记录了它。
6. **独立复核（强烈推荐；环境支持时使用）**：另起一个只读审查者（新上下文/独立子代理），提供源文件、草稿、schema 与 `references/audit-outline.md`；要求它优先核对引语场景、终章/主线 resolution、fact 单命题与 `known_by`、字数/主语/事件章节、锚点/覆盖。生成者按问题清单修正。不要让同一上下文自评替代这一步；若环境不支持独立审查，至少另起一遍只读复核。
7. **自检与自动校验**：使用 `references/deconstruct-outline.md` 的自检清单；JSON 可解析；字段齐全；所有锚点真实存在（或为合法 `src`）；推断与事实分开；低置信度与未确定项已标注。若环境有 Python，优先运行 `scripts/validate_outline.py --outline <outline.json>` 检查 schema/锚点/账本一致性及其 fact 打包警告，并修正到无错误/无警告；自动校验不能代替上面的内容核对。
8. **汇报**：给出产物路径、实际覆盖范围、3–5 条最有用的可迁移规则、未确定项。不要复述整份 JSON。

## 硬性规则

- **证据优先**：没有读到的内容不编造锚点、不假装确定。无法核实时标为 `confidence: low`，或写进 `limitations` / `open_questions`。
- **推断不冒充事实**：原文没写的结果、因果、信念、动机、频率、人物评价，不能写成确定句；必要时降置信度并披露。原文未交代死亡时不用“留下的/遗物/已故”等暗示措辞；在场/看见不等于知情。具体禁止写法与改写示例见参考文档。
- **引语、场景与时间**：引语保持原字/原指代；说话人、对象、场合、时间必须与原文一致；不要把同一章的不同场景合并，不要把“据调查/传闻/似乎”写成确定事实。
- **完整性与置信度**：`ending`/`themes`/`motifs` 是 full-text 的必需内容，不能只当可选装饰；人物判断、规则、主题、母题使用 `interpretive_confidence`（最高 medium），只有直接可核对的事件/事实才用 `high`；`synopsis`/`notes` 不使用 `high`。
- **信息账本**：它是“关键事实 + 知情变化”账本，不是事件流水账，只收会改变知情状态、伏笔/承诺或故事判断的事实，不逐拍复制 `parts`/`arcs`。一条 `fact` 只承载一个故事世界命题（不要用分号/第二个句号串多个命题，不要塞入多步事件链、获知说明或“某人回述”框架）；公开事件与人物内心状态要拆开；`known_by` 只列有“看见/听到/知道/报告”文本依据的已登记角色 `characters[].id`，明确被告知/报告事实者应列入，仅在场不列入，内心状态不因旁观者在场而共享；`characters_learn_at` 用对象数组记录有判断价值的角色状态（锚点 / `prior` / `never` / `unknown`，未列出的角色是“未评估”）；`reader_learns_at` 在 synopsis/notes 中只表示摘要位置。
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
| `references/generate-outline.md` | 执行“一句话 → 大纲”生成前 |
| `references/audit-outline.md` | 草稿完成后的独立复核（高风险清单与审查提示词） |
| `schemas/outline.schema.json` | 写 `outline.json` 或校验时 |
| `templates/outline.json` | 需要空白骨架时 |
| `templates/manifest.yaml` | 新建创作包时 |
| `examples/original-demo/` | 需要参考一个完整大纲层示例时 |
| `examples/generated-demo/` | 需要参考生成模式的输入与产物时 |
| `scripts/validate_outline.py` | 写完 `outline.json` 后做自动校验（可选但推荐） |
