---
name: novel-structure-deconstructor
description: 拆解小说的大纲、章纲、单章构成、语言构成与人味纹理，产出可喂给写作 AI 的结构化创作包（Novel Pack），并支持按包生成与审计文本。用于：分析小说结构、提炼作者写法、将小说转成写作约束或提示词、判断并改写 AI 味文本。
---

# 小说结构拆解器（Novel Structure Deconstructor）

目标：把一本小说拆成**可迁移的写作依据**（Novel Pack），让另一个 AI 在没有原文的情况下，也能按相同的结构、章法、语感和“人味”约束写出新文本。产物不是读后感，也不是剧情缩写。

## 当前版本范围

- v0.1 已实现：**全书大纲层**。
- 尚未实现：章纲、单章构成、语言构成、人味纹理、按包生成、文本审计。用户需要这些时，先说明当前只完成大纲层；不要引用尚不存在的参考文件，也不要把大纲层包装成完整拆解。
- 详细方法与字段定义：`references/deconstruct-outline.md`
- 输出契约：`schemas/outline.schema.json`
- 空白模板：`templates/manifest.yaml`、`templates/outline.json`
- 完整示例：`examples/original-demo/`

## 工作流程：全书大纲层

1. **确认输入**：弄清楚原文在哪里、以什么形式提供（全文、分章文本、梗概、笔记），以及语言、章数与来源。若只有梗概，`source_type` 用 `synopsis`，并在 `limitations` 中写明无法核实原文。
2. **建立锚点**：卷 `p01`、章 `ch01`、场景 `ch01-s02`。沿用原书标题，但 ID 必须稳定；章节按阅读顺序编号。上下文装不下全书时，分卷/分章阅读，并如实记录哪些单元真正读过。
3. **两遍阅读**：
   - 第一遍看全局：主线、结构模型、幕/卷边界、核心转折、主要人物弧。
   - 第二遍回查：伏笔与回收、信息差、节奏与情绪曲线；只把能指到具体章节的证据写进产物。
4. **写产物**到用户指定目录；未指定则用 `packs/<book-slug>/`：
   - `manifest.yaml`，按 `templates/manifest.yaml` 生成。
   - `outline.json`，按 `schemas/outline.schema.json` 的结构生成。
5. **自检**：JSON 可解析；顶层字段齐全；所有 `anchor`/`evidence` 指向真实读过的单元；推断与事实分开，低置信度写进 `confidence`；未确定项放进 `open_questions` 或 `limitations`。
6. **汇报**：给出产物路径、实际覆盖范围、3–5 条最有用的可迁移规则、未确定项。不要复述整份 JSON。

## 硬性规则

- **证据优先**：没有读到的内容不编造锚点、不假装确定。无法核实时标为 `confidence: low`，或写进 `limitations`。
- **可迁移**：`transferable_rules` 写“怎么用 + 何时用 + 避免什么”，不要写“文风细腻”这类形容词。
- **区分**：作者手法与类型惯例；原文事实与拆解者推断。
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
