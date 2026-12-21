---
name: novel-structure-deconstructor
description: 拆解小说结构、提炼写法、语体与人味纹理，或根据一句话设定生成 Novel Pack 大纲（全书/卷/章），并按包生成/审计正文。用于分析小说、把小说转成写作约束、提炼语言构成/语体、生成大纲、按包写正文与文本审计。
---

# Novel Structure Deconstructor

把已有小说拆成可迁移的写作依据，或把一句话设定生成结构化大纲。产物是 `manifest.yaml` + `outline.json`。

## 省 token 读取规则

- 默认只读：本文件 + **当前模式的一份参考** + 小模板。不要预读 schema、全部 examples 或校验脚本源码。
- 拆解读 `references/deconstruct-outline.md`（精简核心）；需要细查字段/推理示例时再读 `references/deconstruct-outline-full.md` 的对应段。
- 生成读 `references/generate-outline.md`。
- 只有用户要求“语言构成/语体/文风”或要按包写正文时，才读 `references/language-layer.md`；不要默认加载。
- 只有用户要求“人味/人物毛边/不AI味”或要按包写正文时，才读 `references/texture-layer.md` 与 `references/anti-ai-flavor.md`；不要默认加载。
- 只有用户明确要求写正文或审计正文时，才读 `references/generate-text.md`、`references/audit-text.md`；默认不生成正文、不启动文本审计。
- **独立复核默认关闭**：先自检并运行 validator；只有用户要求、长篇或高风险事实密集时才读 `references/audit-outline.md` 并另起审查者。
- `schemas/outline.schema.json` 只在 validator 报错或字段约束不确定时局部查，不要整份读。
- 不要复述整份 JSON。

## 模式选择

- **拆解**：有已有文本（全文/分章/梗概/笔记）→ 读 `references/deconstruct-outline.md`，按下面拆解流程。
- **生成**：一句话/设定 → 读 `references/generate-outline.md`，不要套用拆解流程。分层：
  - 第一层 `global`：一句话 → 全书大纲；长篇 `granularity=volume`（只列卷/部），短篇可用 `chapter`。
  - 第二层 `volume`：全局大纲 → 指定一卷 → 卷内章纲（`granularity=chapter`）。
  - 第三层 `chapter`：卷内章纲 → 指定一章 → 单章场景（`granularity=scene`）。
- **语言层（按需）**：已有大纲（或原文）→ 读 `references/language-layer.md`，输出 `language.json`（语体设计/语言构成）。默认大纲流程不加载；它不是情节分析。
- **人味纹理层（按需）**：已有大纲（或原文），用户要“人味/生活细节/去 AI 味”时 → 读 `references/texture-layer.md`，输出 `texture.json`；草稿或生成后用 `references/anti-ai-flavor.md` 自查。
- **按包生成 / 文本审计（按需）**：用户要求写正文或审正文时 → 读 `references/generate-text.md`（生成）或 `references/audit-text.md`（审计）；需要 chapter 层大纲与 language/texture 包。

## 当前版本 v1.0.0（稳定 · schema 冻结）

已实现：拆解全书大纲 + 生成模式三层 + 语言构成层（`language.json`）+ 人味纹理层（`texture.json`、反 AI 味清单）+ 按包生成正文协议 + 文本审计方法 + 语料切分/统计脚本 + 示例校验套件与 CI + 多类型示例（科幻、都市情感）+ 盲测协议/评分表。`generation` 含 `premise/constraints/assumptions/layer/granularity/parent/scope`。
`outline`/`language`/`texture` schema 已冻结在 1.0.0；兼容新增走次版本，破坏性改动等 2.0.0。
已知限制：没有独立的自动续写 CLI；实际盲测对比尚未跑出结论——不要声称已有盲测胜率。

## 拆解工作流（最短版）

1. 定 `source_type` 与读取范围：全文/分章为 `full-text`；缺章为 `partial-text`；梗概为 `synopsis`；作者笔记为 `notes`。后两者必须有 `source_map`、`total_words=null`，不得说读过原文。
2. 建锚点：`p01` 卷、`ch01` 章、`ch01-s02` 场、无章节输入 `src01`。`coverage.units_read` 必须真实，`src` 全部映射。
3. 两遍读：先全局（主线/结构/转折/人物弧），再回查（伏笔、信息差、节奏、引语场合、终章、意象）。
4. 写 `manifest.yaml` + `outline.json`。按 `templates/outline.json` 的字段骨架写；full-text 必须填 `ending`/`themes`/`motifs`。
5. 运行 `python scripts/validate_outline.py --outline <outline.json>`（可加 `--chapters <章节表>`）；修到无错误、无警告。脚本检查不了的内容再人工核对。
6. 自检：按 `references/deconstruct-outline.md` 的“高风险复核”短表；默认不启动独立复核。
7. 汇报：路径、覆盖、3–5 条可迁移规则、未定项；不复述 JSON。

## 生成工作流（最短版）

1. 读 `references/generate-outline.md`，确定 `layer`、`granularity`、`parent`、`scope`。
2. 填写 `generation`（`premise/constraints/assumptions`；用户要求与 AI 假设必须分开）；`source_type=generated`，`total_words=null`。
3. 按模板写 `outline.json`；`source_map` 是计划章/卷列表；锚点只能是其中存在的 ID。
4. 运行 validator；修到无错误、无警告。默认不启动独立复核。
5. 汇报：产物、覆盖、关键设计规则、未定项。

## 语言层工作流（按需）

1. 读 `references/language-layer.md`；`source_type` 按来源用拆解类型或 `generated`。
2. 写 `language.json`：3–8 条 `dimensions`，每条有观察、证据锚点、`apply`、`avoid`、`confidence`（只用 `medium`/`low`）；`do_not_copy` 必填。
3. 拆解模式加 `quote` 时必须逐字可查且 ≤240 字符；生成模式通常省略 `quote`。不把角色对白当叙述者声音。
4. 运行 `python scripts/validate_language.py --language <language.json>`；拆解加 `--source`，生成用同目录 outline 校验锚点；修到无错误、无警告。

## 人味纹理层工作流（按需）

1. 读 `references/texture-layer.md`；`source_type` 按来源用拆解类型或 `generated`。
2. 写 `texture.json`：3–8 条 `markers`，每条有观察、证据锚点、`apply`、`avoid`、`confidence`（只用 `medium`/`low`）；`do_not_copy` 必填；引文 `quote` ≤240 字符且拆解时逐字可查。
3. 生成/审校草稿时读 `references/anti-ai-flavor.md` 的清单自查，不要把清单原文塞进 `texture.json`。
4. 运行 `python scripts/validate_texture.py --texture <texture.json>`；拆解加 `--source`，生成用同目录 outline 校验锚点；修到无错误、无警告。

## 按包生成 / 文本审计（按需）

1. 用户要写正文：读 `references/generate-text.md`，需要 chapter 层 outline、`language.json`、`texture.json`；先出场景卡，再写正文。
2. 输出正文到用户指定文件（例 `drafts/ch01.md`），另写 `generation-brief.md` 记录目标、预算、使用的包与偏离；不要把分析写进正文。
3. 写后按 `references/anti-ai-flavor.md` 自查；需要独立检查时读 `references/audit-text.md`，生成 `audit-report.md`，修 high/medium 后重审。
4. 默认不自动生成正文、不启动文本审计；这两步只在用户明确要求时做。

## 硬性规则

- **拆解不编造**：没有原文依据的不写，推断用“可能/暗示/据……”并降 `confidence`；`high` 只用于直接可核对的事件。
- **引语与场景**：说话人、对象、场合、时间、事件章节、谁付款/谁报信/谁获知都要回原文核对；同一章不同场景不得合并。
- **终章**：`ending.summary` 要承接最后动作、台词、核心意象及最后段落对前文的类比/回忆；主线 `resolution` 与 `ending` 一致。
- **信息账本**：一条 `fact` 一个命题，不用分号/第二个句号串多个；公开事件与内心状态分开；`known_by` 只列明确看到/听到/被告知/报告的已登记角色，仅在场不算。
- **字数**：`total_words` 为正文汉字，含生僻字/扩展区字符，不含书名、章标题、题署、末尾落款日期、来源行、标点空白。
- **置信度**：人物/规则/主题/母题的 `confidence` 用 `medium`/`low`；`synopsis`/`notes` 最高 `medium`。
- **锚点**：只写合法 ID；阶段按阅读顺序；`setup.paid` 必须有 `paid_at`。
- **不搬运**：不复制原书长段，不把原书人物/情节当新作素材；只提炼结构。
- 未指定的 `want/need/lie_or_flaw` 可以写 `null`；关键推断写进 `open_questions`/`limitations`。语言跟随用户。

## 资源地图

| 资源 | 何时读 |
|---|---|
| `references/deconstruct-outline.md` | 拆解前（精简核心，默认） |
| `references/deconstruct-outline-full.md` | 仅在需要细查推理示例/完整字段时 |
| `references/generate-outline.md` | 生成前（三层工作流） |
| `references/language-layer.md` | 语言构成/语体层（按需） |
| `references/texture-layer.md` | 人味纹理层（按需） |
| `references/anti-ai-flavor.md` | 写草稿/审校时查反 AI 味（按需） |
| `references/generate-text.md` | 用户要求按包写正文时 |
| `references/audit-text.md` | 用户要求正文审计时 |
| `references/blind-test.md` | 仅做盲测/评测方案时（维护者用） |
| `references/audit-outline.md` | 仅做独立复核时 |
| `templates/outline.json`、`templates/manifest.yaml` | 写产物时（小模板） |
| `templates/language.json` | 写 `language.json` 时 |
| `templates/texture.json` | 写 `texture.json` 时 |
| `schemas/outline.schema.json` | 仅在 validator 报错或字段不确定时局部查 |
| `schemas/language.schema.json` | 仅在 language validator 报错时局部查 |
| `schemas/texture.schema.json` | 仅在 texture validator 报错时局部查 |
| `scripts/validate_outline.py` | 写完产物后运行（不必读源码） |
| `scripts/validate_language.py` | 写完 `language.json` 后运行 |
| `scripts/validate_texture.py` | 写完 `texture.json` 后运行 |
| `scripts/split_corpus.py` | 源文有 Markdown 标题、需要切章并生成 chapters.json 时（可选） |
| `scripts/text_stats.py` | 需要正文/语料的机械字数、对白比例、句长统计时 |
| `scripts/check_examples.py` | 改动了示例/校验脚本后做本地自检（可选） |
| `examples/` | 仅在不熟悉格式或用户要示例时 |
| `examples/generated-demo-text/` | 仅需要按包生成/审计示例时 |
