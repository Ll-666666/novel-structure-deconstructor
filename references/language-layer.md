# 语言构成层（language · v0.4.0）

这一层输出 `language.json`：把“语感”拆成**可执行的写作机制**。不是“文笔细腻/语言优美”这类形容词，也不是原文摘抄。只在用户要求“提炼文风/语言构成/语体”，或后面要按包写正文时加载；默认大纲流程不必读本文件。

## 1. 两种来源

- **拆解**：已有文本 + 其 `outline.json`。`book.source_type` 用 `full-text`/`partial-text`/`synopsis`/`notes`；`scope.anchors` 与 `dimensions[].evidence` 指向 outline 中已有的锚点。仅凭真正读过的内容写观察，不要用梗概冒充全文。
- **生成**：已有大纲，用户要求给故事设定语体。`book.source_type=generated`；锚点仍指向 outline 的 `source_map` 中计划章/卷；`quote` 通常省略。不要把它写成“拆解原文”的确定事实，`summary`/`observation` 是设计决策，`confidence` 用 `medium`/`low`。
- 不要把情节内容、主题分析或人物弧当语言层；这里只收叙述/句子/对白/用词/标点/意象的执行机制。

## 2. 输出契约字段

- `schema_version: "0.1.0"`、`layer: "language"`。
- `book: {slug,title,author,language,source_type}`；`scope: {unit,anchors,note?}`，`unit` 用 `book/volume/chapter/scene/sample`。
- `coverage: {units_total,units_read,unread_or_unverified,limitations}`；真实覆盖范围。
- `summary`：1–3 句语体主命题，具体说“叙述怎么做、句法/对白/意象如何配合”。
- `dimensions`：3–8 条，每条：
  - `id`（`lang01`…）、`name`（如“句长与节奏”“叙述距离”“对话与潜台词”“物件与意象”）；
  - `observation`：可核对的特征，不写空泛评价；
  - `evidence`：至少一个锚点；可加 `quote`（≤240 字符，必须逐字可查，禁止长段摘抄）；
  - `apply`：写新文本时具体怎么做；`avoid`：误用/反模式；`confidence` 只用 `medium`/`low`。
- `dialogue`（可选）：`{share,observation,evidence,apply,avoid,confidence}`；`share` 用 `none/low/medium/high/unknown`。
- `lexicon`（可选）：`{keywords,patterns,avoid,evidence}`；keywords 是可复用的用词域，不是原文人物名/设定清单。
- `do_not_copy`：必填，至少 1 条；写清不能复制的原文句子/人物/设定/专名。
- `open_questions`：未确定的语体问题。

## 3. 工作流

1. **定范围**：全书、某卷、某章或几个样本；`scope.anchors` 与实际读到的一致。
2. **取样回看**：读 3–8 个不同位置的段落，优先含叙述、对话、动作/物件描写的段落；不要只看同一类场景。
3. **找机制**：问“如果让我仿写，哪些可见选择会改变语感？”——句长、段落长度、叙述距离/视角、信息释放顺序、对白比例与直说程度、称谓与用词、比喻密度、标点习惯、开头/收束、反复物件。
4. **写成 apply/avoid**：每条维度都要能指导写作，“多短句/少形容词/让动作承担情绪”比“语言克制”有用。
5. **自查**：证据是否真的支持观察；引文是否逐字一致；是否把角色对白当成叙述者声音；是否只抄原文不改机制。
6. **写文件并校验**。

## 4. 高风险复核

- **引文**：`quote` 必须逐字来自源（或局部标点也一致）；太长的只留短句；不要整段复制。没有引文时可以只给锚点，但 observation 要可回查。
- **声音归属**：叙述者、人物对白、书信/引文的声音分开；不要把角色的粗口/口头禅写成全篇叙述规则。
- **证据跨度**：尽量来自不同锚点；至少不是只凭一句孤证。`confidence` 一律 `medium`/`low`。
- **可执行**：每条 `apply` 写成动作，不要用形容词替代；“句法复杂、文风华丽”不构成规则。
- **不搬运**：`do_not_copy` 必须包含原文句子/人物/设定/专名；生成模式也不照搬任意现有作品。
- **范围**：语言层不替代大纲；不把主题/意象分析搬进来。

## 5. 校验

```powershell
python scripts/validate_language.py --language <language.json>
```

可加 `--outline <outline.json>`（默认找同目录的 outline.json）与 `--source <source.md>` 检查锚点和引文。拆解模式务必传 `--source`；生成模式可传 `--outline`（`quote` 通常省略）。修到无错误、无警告。脚本不能判断文风分析是否准确，仍需人工/Agent 复核。

模板：`templates/language.json`；示例：`examples/original-demo/language.json`（拆解）与 `examples/generated-demo/language.json`（生成）。
