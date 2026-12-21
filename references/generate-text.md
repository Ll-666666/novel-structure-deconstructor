# 按包生成正文（generate-text · v1.0.0）

按包生成：把 Novel Pack（`outline.json` + `language.json` + `texture.json`）当约束写正文。它不凭空发明情节，不复制原文，也不把清单原样塞进正文。**只在用户明确要求写正文时加载本文件**；默认大纲/语言/纹理流程不用读。

## 1. 输入

必须准备：

- 目标范围的 `outline.json`：优先用 `layer=chapter`（已有场景锚点）；没有就先用 `generate-outline.md` 生成这一层。
- `language.json`：语体规则（`dimensions`、`dialogue`、`lexicon`）。
- `texture.json`：人味纹理（`markers`）。
- 目标范围与预算：章/场锚点、目标字数或区间、POV/时态、必须保留/禁止出现的内容。
- 用户若只给了一个全局大纲，先补出目标章的场景层，不要直接凭全书大纲编一整章。

可选：`references/anti-ai-flavor.md`（写草稿和自查时读）。

## 2. 输出

- 正文写入用户指定文件，例如 `drafts/ch01.md`；文件只放标题、必要的场景分隔和正文，不放分析。
- 另写一个简短的 `generation-brief.md`（或用户指定名）记录：目标锚点、预算、使用的包文件、刻意偏离/未定项。不要把包内容整段复制进去。
- 若用户要求审计，交给 `references/audit-text.md` 生成 `audit-report.md`；生成者不要自己宣布审计通过。

字数/句长/对白比例可用 `python scripts/text_stats.py --text <draft.md>` 做机械统计（不是质量评判）。

## 3. 工作流

1. **读包**：只读本任务需要的字段（目标章的场景、相关弧线/人物/信息差、language dimensions、texture markers）；不要重读全部示例或 schema。
2. **做场景卡**：每个场景写清四件事——进入状态、想要/阻碍、转折或信息变化、出口钩子。字数预算按场景分配；不改变 outline 的因果。
3. **定知识边界**：当前锚点之前，叙述者/人物能知道什么？按 outline 的 `known_by`/`characters_learn_at` 执行；不让人物提前知道后文信息。
4. **选语体**：从 `language.dimensions` 选 2–4 条最相关的 `apply`；用 `dialogue`/`lexicon` 控制对白和用词。不要每条都同时拉满。
5. **加人味**：从 `texture.markers` 选 2–4 条，分散落到动作、物件、对白停顿里；不要在一句话里塞三个“人味标记”。
6. **写**：先按场景顺序写完整草稿，再回压字数和删解释。优先动作/物件/对白，少心理说明与总结；不写“这说明/这意味着/他终于明白”这类回指。
7. **自检**：按下一节和 `anti-ai-flavor.md` 逐条查；改完才交付。需要独立评价时调用 `audit-text.md`，按严重度修 high/medium 项后再复读。

## 4. 生成时的硬规则

- **不复制**：不复制原文句子、段落、独特比喻、人物、设定、专名；只执行 `do_not_copy` 允许的机制。
- **不改因果**：不新增会改变后续的既成事实；需要补细节时用最小改动，并把偏离写进 `generation-brief.md`。
- **不泄底**：不让人物/叙述者知道当前锚点不可能知道的事；第一人称限知尤其要检查。
- **场景有出口**：每场结尾留一个动作、信息或选择的钩子；章末钩子服从 outline 的 `ending`/下一章。
- **语体服务场景**：`language` 的 `avoid` 与 `texture` 的 `avoid` 同样有效；不要为了仿写而牺牲可读性。
- **反 AI 味不是口号**：不要每段金句、对称排比、全知解释、人物都说漂亮话；用具体生活细节和不整齐的口气。
- **篇幅**：按预算写；宁少勿超。未指定时按目标场景的强度定 400–900 中文字一段，不要自动拉成长篇。
- **未定项**：需要超纲决定时，选对后续影响最小的方案，记入 brief 的 `open_questions`，不要擅自改大纲。

## 5. 写前自检（最小版）

- [ ] 每个场景有目标、阻碍/变化、出口；场景顺序与 anchors 一致。
- [ ] 叙述人称/时态符合 outline；没有越权信息。
- [ ] 对白短、有潜台词；人物声音不混同；无长篇设定说明。
- [ ] 有具体生活细节/物件/动作；不是只用形容词和总结。
- [ ] 无模板化排比、段段金句、频繁主题词；没有“这说明”式回指。
- [ ] 字数在预算内；没有复制原文/既有作品。
- [ ] `generation-brief.md` 记录了使用的包与偏离。

模板式调用：

```text
用 novel-structure-deconstructor 的按包生成协议，以 packs/jian-yu 的
outline.json（layer=chapter）、language.json、texture.json 写 ch01，
写成 drafts/ch01.md，目标 600–900 汉字，第一人称限知、过去时。
```

示例：`examples/generated-demo-text/`（用 `examples/generated-demo-chapter/` + `examples/generated-demo/{language,texture}.json` 写成的一章草稿与自查示例）。
