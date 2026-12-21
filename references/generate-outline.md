# 大纲层生成方法（v0.5.0）

这份文档负责 **生成模式**：把用户的一句话设定扩写为可执行的**全书大纲层** Novel Pack。它与拆解模式共用 `outline.json`，但方向相反：拆解是从已有文本提取，生成是从设定补全。

省 token：按 `templates/outline.json` 的字段骨架写，不要预读整份 schema；写完运行 validator，报错再局部查 schema。独立复核默认不做，用户要求或高风险时再做。

## 0. 何时使用

- 用户说“根据这句话/这个点子生成一份大纲/结构”时，使用本模式。
- 用户提供已有小说全文/梗概/笔记并要求“拆解”时，使用 `references/deconstruct-outline.md`，不要混用。

生成模式分三层输出：全书大纲（global）、卷内章纲（volume）、单章场景（chapter）；都不是正文。

## 1. 输入契约

- 必填：`generation.premise`（用户原始一句话/一小段）。
- 可选约束，尽量先问或从请求中提取，写入 `generation.constraints`：
  - 类型/媒介、平台/受众；
  - 篇幅与章节数；
  - 视角/时态；
  - 感情线与人物关系（单女主、群像、无 CP 等）；
  - 结构偏好（三幕、章回、单元、双线、非线性）；
  - 主题、情绪、读者承诺（爽点/虐点/氛围）；
  - 必须出现/禁止出现的情节元素；
  - 结局类型（闭合/开放/反转）。
- 信息不足时用合理默认值补全，写入 `generation.assumptions`；不要卡住不生成。对影响方向的关键空白，可在 `open_questions` 列出并给出默认方案。

## 2. 输出契约

复用拆解模式的 `outline.json`，但语义如下：

生成模式是**分层生成协议**。`generation.layer` 表示当前层（global/volume/chapter）；`generation.granularity` 表示本层计划粒度：

- 长篇优先用 `volume`：`source_map` 列计划卷/部（`p01…`），先不定死每一章；
- 短篇或已经能确定章节时用 `chapter`：`source_map` 列 `ch01…`；
- 二者并存用 `mixed`。

第一层只做全局骨架，**不展开逐章场景**；章级内容留给后续 `chapter`/`scene` 层。

| 字段 | 拆解模式 | 生成模式 |
|---|---|---|
| `book.source_type` | `full-text`/`partial-text`/`synopsis`/`notes` | `generated` |
| `source_map` | 源文本单元映射 | **计划章节/部分映射**：`anchor` 是计划章 `ch01…`，`label` 是章节标题或功能 |
| `premise` | 从原文提炼 | 从设定与约束设计 |
| `structure` | 描述实际结构 | 设计结构：model/pov/tense/parts/turning_points |
| `arcs` | 原文故事线 | 设计主线/支线/关系线 |
| `characters` | 原文人物 | 设计人物：want/need/lie_or_flaw 与弧线 |
| `ledgers.setups` | 原文伏笔/回收 | 设计伏笔—回收，保证 `paid/open/abandoned` 自洽 |
| `ledgers.information` | 原文信息差 | **设计信息差**：谁在何时知道什么，制造悬念/反讽/误会 |
| `themes`/`motifs` | 原文主题/意象 | 预先设定主题与反复意象，让结构有抓手 |
| `ending` | 原文结局 | 设计结局，回应 dramatic_question，或明确开放 |
| `transferable_rules` | 提炼可迁移写法 | **本作要执行的结构机制**；`apply`/`avoid`/`scope` 照写，`evidence` 指向计划章节 |
| `coverage` | 源覆盖范围 | 计划范围：`units_total` 是计划总章数，`units_read` 是已展开到章节级锚点的单元，`limitations` 写尚未展开/未定部分 |

`confidence` 在生成模式表示**设计确定度**：`high` 为用户要求或已敲定，`medium` 为拟定方案，`low` 为待定/可选。`characters`/`transferable_rules`/`themes`/`motifs` 的 `confidence` 用 `medium`/`low`。

## 3. 工作流

1. **解析设定**：把 `premise` 拆成“已锁定事实 + 待补全空白”；用户约束原样保留。
2. **定读者承诺**：决定类型、情绪、看点，写 `premise.reader_promise`。
3. **定结构与篇幅**：选结构模型，划 `parts`，定章数/节奏比例。
4. **定人物**：主角 want/need/flaw、阻力、镜像/群像，起终点弧线。
5. **定转折点**：按结构排 3–7 个方向性变化，每个都改变目标/风险/关系。
6. **种伏笔与信息差**：填 `ledgers.setups` 与 `ledgers.information`，让悬念、反转、误会可追踪。
7. **定主题与意象**：写 `themes`、`motifs`，与结构/人物/结局互相咬合。
8. **自检 + validator**：内部一致、无矛盾、伏笔有回收、结局回答主线问题；跑 `scripts/validate_outline.py`。独立复核仅在用户要求或高风险时按 `references/audit-outline.md` 做。

## 4. 硬性规则

1. **约束优先**：用户说“单女主/不写死主角/HE”等，必须遵守；要改动只能写进 `assumptions` 或提问。
2. **允许补全，禁止矛盾**：可以生成人物和情节，但同一事实前后一致。
3. **可追溯**：区分“用户给定 / AI 创作 / 未定”，不把补全伪装成要求。
4. **可执行**：规则和结构要能落地成“怎么写”，不要形容词空话。
5. **结局闭环**：`ending` 回应 `dramatic_question`，或明确开放并给可执行的开放方式。
6. **不搬运**：不套用已有作品的人物/情节，只生成结构。
7. **锚点自洽**：所有 `chNN` 都在 `source_map` 中；转折点、弧线阶段、伏笔、信息差、节律采样按阅读顺序落在对应章。
8. **默认假设透明**：信息不足用默认值并写进 `assumptions`；关键空白列入 `open_questions`。

## 5. 自检清单

- [ ] `source_type=generated`；`generation.premise/constraints/assumptions` 已填；用户约束没有丢失。
- [ ] `total_words=null`；`source_map` 至少一条；`ending`/`themes`/`motifs` 已填且有锚点。
- [ ] `structure.model/pov/tense` 明确；`parts` 覆盖计划章节且不重叠；`turning_points` 3–7 个且改变方向。
- [ ] 主角 want/need/lie_or_flaw 与弧线自洽；人物关系与支线可追踪；未知动机写 `null`。
- [ ] `setups` 每个伏笔有 `planted_at` 和明确的 `paid/open/abandoned`；`paid` 有回收锚点。
- [ ] `information` 每条一个命题；`known_by`/`characters_learn_at` 一致；信息差设计成可执行的悬念/反讽。
- [ ] `themes`/`motifs` 与结构、人物、结局咬合，不是装饰。
- [ ] `ending` 回答主线问题或明确开放；主线 `resolution` 与 `ending` 一致。
- [ ] 规则/人物/主题/母题使用 `interpretive_confidence`；生成锚点全部可校验。
- [ ] 已运行 `scripts/validate_outline.py` 且无错误/警告；如启用独立复核已处理其问题。

## 6. 最小示例

见 `examples/generated-demo/`：一句话设定“能听见器物记忆的少女被会说话的旧剑胁迫，追查十年前灭门真相”，生成一份 10 章的大纲层 Novel Pack。示例可作为生成粒度与约束记录方式的参考。

## 7. 长篇的第一层怎么用

1. 用一句话生成全局大纲，`generation.layer=global`、`generation.granularity=volume`；`source_map` 只列卷/部，`parts` 按“起承转合/大幕”划分，`turning_points` 只放会改变全书方向的关键转折。
2. 把核心人物、主线/支线、核心伏笔、主题、意象、结局和节律趋势定下，不要在这一层填逐章细节。
3. 在 `coverage.limitations` 写明“第一层只到卷/部，未展开到章级”。
4. 后续再对每卷单独生成 `layer=volume`（卷内骨架），最后再逐章 `layer=chapter`；独立复核默认不做，高风险或用户要求时再做，最后全局交叉校验一致性。

## 8. 第二层：卷内大纲（volume）

当已有第一层 `global` 大纲，需要展开其中一卷/一部时，使用 `layer=volume`：

1. 输入：一份 `global` 大纲 + 指定要展开的卷/部（例如 `p01`）。
2. 输出：该卷的章纲级 Novel Pack：
   - `generation.layer=volume`、`generation.granularity=chapter`；
   - `generation.parent` 写上层 global 大纲的标识/路径；
   - `generation.scope` 写本卷范围（如 `p01（入局，ch01–ch03）`）；
   - `source_map` 只列本卷章节（`ch01…`），`book.total_chapters` 为本卷章数（全书总数仍未知可写 null 或另注）。
3. 展开到**章纲粒度**：每章有功能与事件推进，但不做到场景/对白级；`structure.parts` 描述本卷内部节拍，`turning_points` 放本卷关键转折，`arcs` 放本卷主线/支线。
4. 只继承上层已锁定的设定，不要在本卷擅自推翻；需要修改时写进 `assumptions`/`open_questions`。
5. 本卷结束点要与上层大纲一致，并写清进入下一卷的钩子；`ending` 是“本卷收束”，不是全书结局。
6. 校验：`source_type=generated`、`total_words=null`、`generation` 元数据齐全、锚点自洽；如启用独立复核再做。

示例见 `examples/generated-demo-volume/`（把第一层第一卷展开为三章章纲）。

## 9. 第三层：单章场景构成（chapter）

当已有第二层卷内章纲，需要展开其中一章为场景构成时，使用 `layer=chapter`：

1. 输入：一份 `volume` 章纲 + 指定要展开的章节（例如 `ch01`）。
2. 输出：该章的场景级 Novel Pack：
   - `generation.layer=chapter`、`generation.granularity=scene`；
   - `generation.parent` 写上层 volume 大纲的标识/路径；
   - `generation.scope` 写本章范围（如 `ch01（剑醒）`）；
   - `source_map` 列本章场景（`ch01-s01…`），`book.total_chapters` 为 1，`coverage.units_total` 为场景数。
3. 展开到**场景粒度**：每场有功能、推进与出入钩子；`structure.parts` 描述本章内部节拍，`turning_points` 放本章关键转折，`arcs` 放本章微型弧线。
4. `rhythm.unit_type=scene`，按场景采样；`ending` 是“本章收束 + 章末钩子”，不是全书结局。
5. 只继承上层锁定设定；需要修改时写进 `assumptions`/`open_questions`。
6. 校验：`source_type=generated`、`total_words=null`、`generation` 元数据齐全、场景锚点自洽；如启用独立复核再做。

示例见 `examples/generated-demo-chapter/`（把第一章「剑醒」展开为三场场景构成）。
