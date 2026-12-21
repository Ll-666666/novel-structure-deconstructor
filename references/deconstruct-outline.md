# 全书大纲层拆解方法（精简核心 · v0.7.1）

默认读这一份即可。需要更细的推理示例、字段边界或完整核对说明时，再局部查 `deconstruct-outline-full.md`。

## 0. 输入与边界

- `full-text`：完整全文；缺单元时用 `partial-text` 并在 `coverage.limitations` 写清缺什么。两者都只根据真正读过的内容写证据。
- `synopsis`：梗概/简介/剧情介绍；`notes`：作者笔记、设定、访谈、书评整理。两者必须有 `source_map`，`total_words=null`，不得声称读过原文；获知时点只表示“所给输入中的位置”。
- 未知、推断、评价分别处理：原文事实才可直接断言；“可能/暗示/据……”是推断；评价写“解读/评价”；无依据写未知/null。
- 不编造锚点、因果、后果、人物内心、重复频率；高影响推断写进 `open_questions`/`limitations`。

## 1. 锚点与覆盖

- 卷 `p01`、章 `ch01`、场 `ch01-s02`、无章节输入 `src01`。编号按阅读顺序稳定，锚点字段只放合法 ID。
- `source_map`：`{anchor,label}` 列表。`synopsis`/`notes` 必须有；`src` 单元全部映射。full-text 可选，用于标题/来源说明。
- `coverage`：`units_total`、`units_read`（真实读过的单元）、`unread_or_unverified`、`limitations`。不能把未读写成已读。
- 上下文装不下：分卷/分章读；维护读完的单元清单，再全局汇总。
- 源文有 Markdown 标题但还没有章节表时，可运行 `python scripts/split_corpus.py --source <source.md> --out-dir <dir>`，生成 `chapters.json`、`chapters/*.md` 与 `corpus_stats.json`；没有 Markdown 标题就请用户提供章节表。

## 2. 两遍阅读

1. **全局**：主线、结构模型、卷/幕边界、核心转折、主要人物弧、读者承诺。
2. **回查**：伏笔与回收、信息差、节奏与情绪、关键引语的说话人/对象/场合、终章最后场景、主题/意象、主语与事件所在章。

## 3. 字段骨架

- `book`：`slug,title,author,language,source_type,total_chapters,total_words`。`total_words` 为正文汉字，**含生僻字/扩展区字符**，不含书名、章节标题、题署作者、末尾落款日期、来源行、标点空白；未知/null。synopsis/notes 为 null。
- `premise`：`logline,dramatic_question,theme,counter_theme,reader_promise`。theme 写价值问题，不是题材标签。
- `structure`：`model,pov,tense,parts,turning_points`。`parts` 用 `{id,label,chapters,function,summary}`，不重叠；`turning_points` 用 `{id,label,anchor,what_changes,why_it_matters,confidence}`，每项是改变方向的事件，不是静态设定。
- `arcs`：`{id,kind,name,function,question,stages[{anchor,state}],resolution}`。`kind` 用 main/subplot/relationship；stages 按阅读顺序，resolution 与结局一致。
- `characters`：`{id,name,role,want,need,lie_or_flaw,arc_summary,key_anchors,confidence}`。有独立功能/反复出现的配角与群像应覆盖；未说明的 want/need/lie_or_flaw 写 `null`；未登记的重要人物写进 coverage.limitations。
- `themes`：`{id,name,statement,evidence,confidence}`。主题层级覆盖主主题与重要次主题，statement 写价值判断/命题，不写题材标签。
- `motifs`：`{id,name,function,evidence,confidence}`。收反复出现并有叙事/主题功能的物件、空间、身体标记或图像。
- `ending`：`{summary,anchors,confidence}`。summary 写最后场景的关键动作、台词或收束意象，以及最后段落对前文意象的类比/回忆；不能只写主题总结；不能只在 motifs 里提。主线 resolution 与它一致。
- `ledgers.setups`：`{id,setup,planted_at,paid_at,status,note}`。status 用 paid/open/abandoned；paid 必须给真实 paid_at，其他状态 paid_at=null；不要把“逐步揭示”当 paid。
- `ledgers.information`：`{id,fact,known_by,reader_learns_at,characters_learn_at,note}`。一条 fact 只承载一个故事世界命题，**不用分号/第二个句号串多个**；公开事件与人物内心状态分开；不要把“某人说/回述”框架塞进 fact。`known_by` 只列明确看见/听到/知道/被告知/报告的已登记 `characters[].id`，明确得知者应列入，仅在场不算；内心状态不因旁观者在场而共享。`characters_learn_at` 是对象数组（anchor / prior / never / unknown），未列角色为未评估；`reader_learns_at` 在 synopsis/notes 只表示摘要位置。
- `rhythm`：`{unit_type,chapters:[{anchor,tension,dominant_emotion,note}],patterns:[{pattern,evidence,confidence}]}`。`unit_type` 按源单元；模式只写有证据的局部手法，不写全称规律。
- `transferable_rules`：`{id,layer,rule,apply,avoid,evidence,confidence,scope}`。写清怎么用/何时用/避免什么；证据必须支持机制；不写“文笔细腻”这类形容词。
- `open_questions`：字符串数组。提问前提不能预设未证实事实。
- `source_map` / `coverage` 见上。

## 4. 高风险复核（写完必做）

1. **引语/场景**：逐条核对说话人、对象、场合、时间；同一章的不同场景（如牢房 vs 公堂）不得合并，不能把 A 场景的话移到 B 场景。
2. **终章**：回看最后 1–2 个单元；`ending.summary` 和主线 resolution 含最后动作、台词/核心意象及最后段落的类比/回忆。
3. **信息账本**：每条 fact 单命题；公开事件与内心分开；known_by 不因在场而列，明确得知者不遗漏；characters_learn_at 一致。
4. **主语/事件章节**：谁付款、谁报信、谁获知、事件实际发生在哪章；不要把相邻句子的动作换主语或错章。
5. **数字/字数**：`total_words` 按上述口径重算并含扩展区字（如“𬻻”）；summary 中的数字与原文核对。
6. **时间与因果**：前/后、次日、若干年前等逐处核对；相关≠因果，未明示的后果不写。
7. **锚点/阶段**：锚点真实、阶段按阅读顺序、parts 不重叠、paid 有回收、synopsis/notes 无误用 high。
8. **置信度**：characters/rules/themes/motifs 的 `confidence` 用 `medium`/`low`；`synopsis`/`notes` 最高 `medium`；高影响推断披露。

## 5. 自动校验

写完运行：

```powershell
python scripts/validate_outline.py --outline <outline.json>
```

若手上有章节表，加 `--chapters <chapters.json>`。脚本会查 schema、锚点/来源映射、setup、known_by/characters_learn_at、fact 打包等；**必须修到无错误、无警告**。脚本不能替代引语/时间/主题等内容核对。需要 schema 的具体字段约束时，只局部查 `schemas/outline.schema.json`，不必整份读。

## 6. 输出

- `manifest.yaml`：按 `templates/manifest.yaml` 填版本、源信息、已完成层/计划层。
- `outline.json`：按 `templates/outline.json` 骨架填；JSON 可解析；`schema_version` 与清单版本一致。
- 示例：`examples/original-demo/`（拆解），`examples/generated-demo*`（生成三层）。仅在需要示例时读。

更详细的原版规则与例子见 `deconstruct-outline-full.md`。
