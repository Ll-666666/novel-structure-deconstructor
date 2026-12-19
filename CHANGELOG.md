# Changelog

本项目遵循 [Semantic Versioning](https://semver.org/)，版本日志按发布记录最重要的变化。

## [Unreleased]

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
