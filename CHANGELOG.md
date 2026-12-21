# Changelog

本项目遵循 [Semantic Versioning](https://semver.org/)，版本日志按发布记录最重要的变化。

## [Unreleased]

## [1.0.0] - 2026-12-21

### Added

- `INSTALL.md`: DSH install paths (Windows PowerShell / macOS / Linux), verification, quick-start prompts, update notes.
- `CONTRIBUTING.md`: local checks, example requirements, validator rules, versioning/schema-freeze policy, PR checklist.
- `README.en.md`: English overview of capabilities, installation, usage, validation, repository layout, limitations.
- `VERSION` file (`1.0.0`).

### Changed

- **Schema freeze**: `outline`, `language`, and `texture` schemas now declare version `1.0.0`; package version and all templates/examples updated to `1.0.0`.
- `SKILL.md`/README status moved to v1.0.0 stable; validators updated for schema version `1.0.0`.
- `README` links to English/install/contributing docs and records the stability policy.

## [0.7.1] - 2026-12-21

### Added

- 多类型示例：`examples/sci-fi-demo/`（科幻悬疑）与 `examples/romance-demo/`（都市情感），均含 `prompt.md`、`manifest.yaml`、`outline.json` 并通过 validator。
- `references/blind-test.md`：双盲对比协议、5 维评分表（结构、因果、人物、约束、原创性）与记录模板。

### Changed

- `scripts/check_examples.py` 纳入两个新类型示例（现在共 12 项检查）。
- `SKILL.md`、README、CHANGELOG 与版本号升至 `0.7.1`；README 路线图明确“实际盲测跑分待做”。
- `outline.schema.json` / `pack_version` 升至 `0.7.1`；模板与示例版本同步。

## [0.7.0] - 2026-12-21

### Added

- `scripts/split_corpus.py`：按 Markdown 标题切章，输出 `chapters.json`、`chapters/*.md` 与 `corpus_stats.json`。
- `scripts/text_stats.py`：字数（含扩展区汉字）、段落、对白比例、句长分布、标点等机械统计。
- `scripts/check_examples.py`：一次校验全部 outline/language/texture 示例，并做切分/统计工具 smoke test。
- `.github/workflows/validate.yml`：push/PR 自动编译脚本、运行全部示例校验。

### Changed

- `SKILL.md` 与 README 增加辅助脚本说明；`generate-text.md`/`audit-text.md`/拆解精简核心增加统计或切章用法。
- `outline.schema.json` / `pack_version` 升至 `0.7.0`；模板、示例与文档版本同步。
- 路线图：v0.7.0 为工具与 CI；多类型示例/盲测移至 v0.7.1。

## [0.6.0] - 2026-12-21

### Added

- 按包生成正文协议：`references/generate-text.md`，用 chapter 层 `outline.json` + `language.json` + `texture.json` 生成正文，产出 `drafts/*.md` 与 `generation-brief.md`。
- 正文审计协议：`references/audit-text.md`，独立审查场景目标、POV/知识边界、约束、语言/人味执行度、反 AI 味；按高/中/低输出 `audit-report.md`。
- 示例：`examples/generated-demo-text/`（`ch01.md` 669 汉字、`generation-brief.md`、`audit-report.md`、README）。

### Changed

- `SKILL.md` 增加 `generate-text` / `audit-text` 按需路由；默认仍不自动生成正文、不启动文本审计。
- `outline.schema.json` / `pack_version` 升至 `0.6.0`；模板与示例版本同步。
- 路线图：v0.6.0 为按包生成与文本审计；语料统计、CI、盲测移入 v0.7.0。

## [0.5.0] - 2026-12-21

### Added

- 人味纹理层：新增 `texture.json`、`schemas/texture.schema.json`、`templates/texture.json`、`scripts/validate_texture.py`。
- `references/texture-layer.md`：从原文提炼或为大纲设计“人味”的机制（生活工序、无用动作、错位对白、小自欺、未回收物等）。
- 反 AI 味清单：`references/anti-ai-flavor.md`，16 条可执行自查与改写方向，供生成草稿/审校时按需使用。
- 示例：`examples/original-demo/texture.json`（按原文提取，含引文）与 `examples/generated-demo/texture.json`（生成设计）。

### Changed

- `SKILL.md` 增加人味纹理层路由与最短工作流；反 AI 味清单按需读，不进入默认大纲流程。
- `outline.schema.json`/`pack_version` 升到 `0.5.0`；模板与示例版本同步。
- 路线图：v0.5.0 为人味纹理层 + 反 AI 味清单；按包生成与独立文本审计移入 v0.6.0。

## [0.4.0] - 2026-12-21

### Added

- 语言构成层：新增 `language.json`、`schemas/language.schema.json`、`templates/language.json`、`scripts/validate_language.py`。
- `references/language-layer.md`：从已有文本提炼语体（拆解）或给大纲设计语体（生成）的方法；3–8 条可执行维度、证据锚点、apply/avoid、confidence。
- 示例：`examples/original-demo/language.json`（按原文提取，含引文）与 `examples/generated-demo/language.json`（生成语体设计，无引文）。

### Changed

- `SKILL.md` 增加语言层路由与最短工作流；语言层按需加载，不进入默认大纲流程，保持省 token。
- `outline.schema.json`/`pack_version` 升到 `0.4.0`；模板与示例版本同步。
- 路线图：v0.4.0 为语言构成层；人味纹理、生成协议、审计移入后续版本。

## [0.3.1] - 2026-12-21

### Changed

- 省 token：`SKILL.md` 大幅精简，只保留模式路由、最短工作流、硬性规则与资源地图。
- 默认不再预读 `schemas/outline.schema.json`、全部 examples 或校验脚本源码；改用小模板，validator 报错时再局部查 schema。
- 独立复核默认关闭：先自检 + 运行 validator；仅在用户要求、长篇或高风险事实密集时启用 `references/audit-outline.md`。
- 拆解参考拆成两份：`references/deconstruct-outline.md` 为精简核心（默认读），原完整版保留在 `references/deconstruct-outline-full.md`（需要时局部查）。

## [0.3.0] - 2026-12-20

### Added

- 分层生成协议第三层：`layer=chapter`，由第二层卷内章纲展开一章为单章场景构成（`granularity=scene`）。
- `generation.granularity` 增加 `scene`。
- 新增 `examples/generated-demo-chapter/`：把第一章「剑醒」展开为三场场景构成的第三层示例。

### Changed

- `schema_version`/`pack_version` 升级到 `0.3.0`；`generate-outline.md` 增加第三层工作流；SKILL 路由与 README 路线图同步。

## [0.2.0] - 2026-12-20

### Added

- 分层生成协议第二层：`layer=volume`，由第一层全局大纲展开指定卷/部为卷内章纲（`granularity=chapter`）。
- `generation` 元数据新增 `parent`、`scope`，用于记录本产物由哪个上层大纲扩展而来、覆盖哪一卷/哪些章节。
- 新增 `examples/generated-demo-volume/`：把第一卷「入局」展开为三章章纲的第二层示例。

### Changed

- `schema_version`/`pack_version` 升级到 `0.2.0`；`generate-outline.md` 增加第二层工作流；SKILL 路由与 README 路线图同步。

## [0.1.5] - 2026-12-20

### Added

- 生成模式正式化为分层生成协议的**第一层**：`generation.layer`（global/volume/chapter/scene/language/texture）与 `generation.granularity`（volume/chapter/mixed）。
- 长篇第一层可只规划卷/部（`granularity=volume`），短篇可 `granularity=chapter`；`references/generate-outline.md` 新增第一层使用方式。

### Changed

- `schema_version`/`pack_version` 升级到 `0.1.5`；生成模式的 `generation` 元数据新增必填 `layer` 和可选 `granularity`。

## [0.1.4] - 2026-12-20

### Added

- 新增生成模式：`book.source_type` 支持 `generated`，顶层 `generation` 元数据记录 `premise/constraints/assumptions/status`。
- 新增 `references/generate-outline.md`：一句话设定 → 全书大纲层的方法、字段语义、工作流、硬性规则与自检。
- 新增 `examples/generated-demo/`：一句话设定的生成示例。

### Changed

- `schema_version`/`pack_version` 升级到 `0.1.4`；生成模式必须提供 `generation`、`source_map`、`ending`、`themes`、`motifs`，`total_words` 为 `null`。
- `SKILL.md` 增加模式路由（拆解 / 生成）与生成模式入口；`README`、模板、示例版本同步。
- 校验脚本增加生成模式分支：检查 `total_words=null`、`generation` 存在及计划章节锚点。

## [0.1.3] - 2026-12-20

### Changed

- `schema_version`/`pack_version` 升级到 `0.1.3`；只做语义加固，未改既有字段类型。`ending`、`information.fact`、`known_by` 的字段说明收紧：ending 要承接最后段落对前文意象的类比/回忆；fact 要单命题、公开事件与内心状态分开；明确听到/读到/被告知/报告事实的已登记角色应列入 `known_by`，仅在场而不明确知情者不列入。
- 校验脚本新增 `information.fact` 打包警告：用分号或多个句号串起的 fact 会被标记；SKILL/参考文档要求处理警告。
- 风险复核新增：主弧 `resolution` 与 `ending` 一致；事件章节锚点/主语核对；明确得知者与被报告事实的知情范围；生僻字/扩展区计数（如“𬻻”）。
- 再次明确 `want/need/lie_or_flaw`：推断可写但必须标明，否则用 `null`。
- 新增 `references/audit-outline.md`：草稿生成后由独立审查者核对引语场景、终章、fact 单命题、`known_by`、字数、主语/事件章节与锚点的清单和提示词；`SKILL.md` 工作流加入独立复核步骤。
- `total_words` 口径明确为“正文汉字，包含生僻字/扩展区字符，不含书名/章节标题/题署作者/末尾落款日期/来源行/标点空白”。

### Fixed

- 针对 v0.1.2 回归中的 6 个中等问题（ending 缺狼眼、字数漏“𬻻”、information 多命题、known_by 过宽、小D报信错章、赵秀才破费归因）补入对应规则和校验提示；字段与脚本文档术语统一为“主弧/ending/known_by”。

## [0.1.2] - 2026-12-20

### Added

- Schema 新增 `ending`、`themes`、`motifs`：full-text 输入必须提供，均带证据锚点；`ending` 要求 `summary`/`anchors`/`confidence`，`themes`/`motifs` 使用解释性置信度。
- 新增 `scripts/validate_outline.py`：校验 schema 子集、锚点格式/映射、`setup` 条件、`known_by`/`characters_learn_at` 等；README 与 SKILL 提供使用方式。
- 方法与 SKILL 增加“写完之后的风险复核”：逐条核对引语说话人/对象/场合/时间、时间词、终章最后动作/台词/意象、具名人物覆盖、问题字段。

### Changed

- `schema_version`/`pack_version` 升级到 `0.1.2`。
- `characters[].want/need/lie_or_flaw` 允许 `null`（文本未说明时不再硬写空泛句），人物账本包含重要配角/群像；`characters` 置信度改用 `interpretive_confidence`（`medium`/`low`）。
- 新增 `$defs.interpretive_confidence`：`characters`、`transferable_rules`、`themes`、`motifs` 等解读性字段最高 `medium`；直接事件/结局概述仍可用 `high`（synopsis/notes 最高 `medium`）。
- 参考文档补充人物覆盖、主题/母题、结局、说话场合与时间核对、自动校验等硬性规范；示例新增 `themes`/`motifs`/`ending` 并把规则置信度降为 `medium`。
- 复核补充：明确 `want/need/lie_or_flaw` 可写带标记的推断、否则为 `null`；风险复核增加主语/施动者、事件章节锚点、生僻字计数、ending 必须自承接最后意象、公开信息与内心状态的知情边界。

## [0.1.1] - 2026-12-19

### Changed

- 输出契约升级到 `schema_version: "0.1.1"`：`$defs/anchor` 改为带格式约束的锚点（`pNN`、`chNN`、`chNN-sNN`、`srcNN`）；`paid_at` 必须是锚点或 `null`。
- 新增顶层 `source_map`：`synopsis`/`notes` 输入必须提供，至少一个条目；所有使用的 `src` 锚点都要能在这里找到。
- `book.total_words` 在 `synopsis`/`notes` 输入中必须为 `null`；平台或简介字数改为写入 `limitations`。
- `ledgers.setups`：`status: paid` 时必须提供真实 `paid_at`，其他状态 `paid_at` 必须为 `null`。
- 信息账本重做：`fact` 必须是一条单一故事事实；`known_by` 改为 `characters[].id`；`characters_learn_at` 从字符串改为对象数组 `{ character, at }`，`at` 可为锚点、`prior`、`never`、`unknown`；`reader_learns_at` 在 `synopsis`/`notes` 中只代表输入位置。
- `rhythm` 新增必填 `unit_type`（`chapter`/`scene`/`part`/`source-unit`/`mixed`）；`patterns` 从字符串数组改为 `{ pattern, evidence, confidence }` 对象数组。
- 契约/方法加入“事实、推断、评价、未知”四分法与推断纪律：禁止把未明示的动作后果、因果、人物内心信念、未展示的重复频率写成事实；`synopsis`/`notes` 输入最高 `medium` 置信度。
- 方法进一步要求：`information.fact` 为单命题、多步事件链拆分；引用保持原字和指代；`open_questions` 的前提不得预设未证实事实；摘要内部数字/说法矛盾要记录；核心设定必须进入正文分析；synopsis/notes 的规则只能作为候选假设，不引入超出摘要的时点、数量或规范性步骤。
- 回归后再次收紧：信息账本只收关键事实而不是事件流水账；在场/看见不等于知情；避免用“留下的/遗物”暗示未写明的死亡；身份/职位取得本身不作为转折点；核心设定要逐项核对落点。
- `examples/original-demo/outline.json` 按新契约修订：加入 `source_map`、新的信息账本与节律模式；移除“父亲已故”“决定留下继续营业”“取消交易”等未明写的断言，改为动作描述或推断并列入 `open_questions`。
- `examples/original-demo/outline.json` 的 `information` 已拆成单命题条目，父亲相关引文保留原文“他”，`characters_learn_at` 明确“未列出的角色为未评估”。
- 模板、示例 manifest、README 的版本号更新为 0.1.1。

### Added

- `references/deconstruct-outline.md`：新增推断纪律、`source_map`、`characters_learn_at`、节律模式、`key_anchors` 语义和扩充后的自检清单。
- `SKILL.md`：新增推断审计步骤与锚点/信息账本硬性规则。

### Fixed

- 修复 `characters_learn_at` 只能容纳单个字符串、被迫写入“锚点+说明文字”的契约缺陷。
- 修复 setup 的 `paid` 与 `paid_at` 不一致、摘要输入的 `src` 映射不可追溯、平台字数口径与正文字段冲突等问题。

## [0.1.0] - 2026-12-17

### Added

- `SKILL.md`：skill 路由、大纲层工作流与硬性规则。
- `references/deconstruct-outline.md`：全书大纲拆解方法与字段说明。
- `schemas/outline.schema.json`：`outline.json` 的 JSON Schema 输出契约。
- `templates/manifest.yaml` 与 `templates/outline.json`：Novel Pack 模板。
- `examples/original-demo/`：原创短篇《停摆》及其大纲层拆解示例。
