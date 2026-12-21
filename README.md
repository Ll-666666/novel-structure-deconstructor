# 小说结构拆解器（Novel Structure Deconstructor）

一个给 AI Agent 用的 skill：把小说拆成可迁移的结构、章法、语言与人味约束，输出可以直接喂给写作 AI 的 **Novel Pack**，而不是只能给人看的读书笔记。

> **当前状态：v1.0.0（稳定 · schema 冻结）** — 已实现「全书大纲」层（拆解 + 生成两个模式，生成含第一、二、三层）、**语言构成层**（`language.json`）、**人味纹理层**（`texture.json` + 反 AI 味清单）、**按包生成正文/文本审计协议**，以及语料切分/统计脚本、示例校验套件、GitHub Actions CI、多类型示例与盲测协议。实际盲测跑分尚未完成。

[English README](README.en.md) · [安装指南](INSTALL.md) · [贡献指南](CONTRIBUTING.md)

## 它解决什么问题

常见的“拆书”产出是剧情梗概或“文风细腻”之类的形容词，换一个 AI、换一个故事就不起作用。本项目要求每条结论都尽量具备：

- **证据锚点**：能指回原书的章节/场景；
- **可执行写法**：`apply` 怎么说、怎么用，`avoid` 避开什么；
- **置信度与适用范围**：区分原文事实、拆解者推断与类型惯例；
- **分层产物**：先读短卡，再按需加载大纲、章纲、语言与人味规则。

最终目标：另一个 AI 只拿到 Novel Pack，就能按同一套结构约束与语感约束写新文本；人类也可以用它审校 AI 生成内容里的“AI 味”。

## 当前能力（v1.0.0）

- 从全文、分章文本、梗概或笔记中拆出**全书大纲**；
- 输出 `manifest.yaml` 和机器可读的 `outline.json`；
- 可迁移规则包含 `rule`、`apply`、`avoid`、`evidence`、`confidence`、`scope`；
- 伏笔/回收账本、信息差账本、人物弧、节奏与情绪采样；
- 如实记录覆盖范围与未验证内容，不编造证据；
- `source_map` 记录 `src` 单元对应关系；按角色记录获知状态；节律模式带证据与置信度；
- `ending`/`themes`/`motifs`：full-text 输入的结局概述、主题清单与意象/母题清单，每一项带证据锚点；
- 人物账本支持 `null` 未说明字段，次要/群像人物可按功能登记；
- 强制的“事实/推断/评价/未知”标注纪律，防止把未明示的后果、因果、人物信念写成事实；解释性字段使用 `medium`/`low` 置信度；
- 附带 `scripts/validate_outline.py`，可对 schema、锚点映射、setup 条件、知情人字段做机械校验。
- 校验脚本还会提示用分号/多句打包的 `information.fact`；方法与风险复核要求公开事件与人物内心状态分开、旁观者不因在场被写成知情者。
- 提供 `references/audit-outline.md`：可选的独立复核清单与提示词；仅在用户要求、长篇或高风险时另起只读审查者核对引语、终章、fact 单命题、known_by、字数与锚点。
- 支持 `source_type=generated`：根据一句话设定生成全书大纲层，记录用户约束与 AI 假设，见 `references/generate-outline.md`。
- 生成模式带 `generation.layer` / `granularity`：长篇先做 `global + volume` 骨架，短篇可 `global + chapter`，为后续分层扩展预留。
- 第二层 `volume`：由第一层全局大纲展开指定卷/部为卷内章纲（`granularity=chapter`），并记录 `parent` / `scope`。
- 第三层 `chapter`：由第二层卷内章纲展开指定一章为单章场景构成（`granularity=scene`）。
- 语言构成层：`language.json` 把语感拆成 3–8 条可执行维度（观察 + 证据锚点 + apply/avoid + confidence）；支持拆解（从原文）与生成（给大纲设计语体）两种来源；带 `scripts/validate_language.py`。
- 人味纹理层：`texture.json` 把“人味”拆成 3–8 条生活细节/无用动作/口气毛边/小自欺等可执行机制；支持拆解与生成；带 `scripts/validate_texture.py`。
- 反 AI 味清单：`references/anti-ai-flavor.md`，写草稿或审校时按需读，提供 16 条具体自查与改写方向。
- 按包生成协议：`references/generate-text.md`，用 chapter 层 `outline.json` + `language.json` + `texture.json` 写正文，输出 `drafts/ch01.md` 与 `generation-brief.md`。
- 文本审计：`references/audit-text.md`，独立检查场景目标、POV/知识边界、约束、语言/人味执行度与反 AI 味，按高/中/低输出 `audit-report.md`。
- 示例：`examples/generated-demo-text/`（用现有包写成的第一章草稿、生成简报与自查报告）。
- 语料工具：`scripts/split_corpus.py` 按 Markdown 标题切章并生成 `chapters.json` / `corpus_stats.json`；`scripts/text_stats.py` 统计汉字数、段落、对白比例与句长分布。
- 示例校验套件：`scripts/check_examples.py` 一次校验全部 outline/language/texture 示例并做工具 smoke test；`.github/workflows/validate.yml` 在 push/PR 时运行。
- 多类型示例：`examples/sci-fi-demo/`（科幻悬疑）与 `examples/romance-demo/`（都市情感），另有原示例（拆解短篇、悬疑微奇幻及三层生成）；全部经 validator。
- 盲测协议：`references/blind-test.md` 给出双盲、评分表（结构/因果/人物/约束/原创性）和记录模板；实际跑分尚未完成。

## 省 token 读取策略（v0.3.1）

- `SKILL.md` 只保留模式路由、最短工作流、硬性规则与资源地图。
- 默认只读当前模式的一份参考 + 小模板；**不预读整份 schema、全部示例或校验脚本源码**。validator 报错或字段约束不确定时再局部查 schema。
- 拆解默读精简版 `references/deconstruct-outline.md`；完整细节保留在 `references/deconstruct-outline-full.md`，需要时再查。
- 独立复核默认关闭：先自检 + 运行 validator；仅用户要求、长篇或高风险事实密集时再启用。

## 安装（DeepSeek Harness）

仓库推送后，将仓库克隆到 DSH 的用户级 skill 目录，并保留目录名 `novel-structure-deconstructor`：

```powershell
git clone https://github.com/<你的用户名>/novel-structure-deconstructor.git "$env:USERPROFILE\.dsh\skills\novel-structure-deconstructor"
```

也可以放在项目级目录：`<项目根>\.dsh\skills\novel-structure-deconstructor\` 或 `<项目根>\.agents\skills\novel-structure-deconstructor\`。这是 DSH 的 skill 发现格式：一级子目录内的 `SKILL.md`，frontmatter 含 `name`（kebab-case）和 `description`。重新打开会话后，skill 应出现在可用列表中。

## 使用

把待拆解的小说文本（或分章文件、目录、梗概）提供给 Agent，然后提出类似请求：

> 用 novel-structure-deconstructor 拆解这本小说的大纲，把产物写到 packs/我的小说/。

当前版本支持大纲层、语言构成层、人味纹理层与按包生成/文本审计协议；完整拆解会随版本逐步补齐。产物默认结构：

```
packs/<book-slug>/
  manifest.yaml
  outline.json
  language.json          # 可选：仅在需要语言构成/语体时生成
  texture.json           # 可选：仅在需要人味纹理时生成
```

一个使用原创短篇的完整示例见 [`examples/original-demo/`](examples/original-demo/)。

要提炼语体或给大纲设计语言构成，可以在请求里说：

> 用 novel-structure-deconstructor 的语言构成层，根据这本小说（或这份大纲）产出 `language.json`，写到同一个包目录。

要提炼或设计“人味”/去 AI 味，可以在请求里说：

> 用 novel-structure-deconstructor 的人味纹理层，产出 `texture.json`；再用反 AI 味清单检查这段草稿。

要按包写正文或审计正文，可以这样说：

> 用 novel-structure-deconstructor 的按包生成协议，根据这个 pack 的 chapter 层 outline、language 与 texture 写第一章，输出 `drafts/ch01.md` 和 `generation-brief.md`。

> 用 novel-structure-deconstructor 的文本审计协议，独立审查这份正文并写 `audit-report.md`。

## 校验

有 Python 时可运行：

```powershell
python scripts/validate_outline.py --outline packs/<book-slug>/outline.json

python scripts/validate_language.py --language packs/<book-slug>/language.json --source <源文件>

python scripts/validate_texture.py --texture packs/<book-slug>/texture.json --source <源文件>

# 语料切分与统计（可选）
python scripts/split_corpus.py --source source.md --out-dir packs/<book-slug>/split
python scripts/text_stats.py --text examples/generated-demo-text/ch01.md

# 一次校验全部示例（改动后自检）
python scripts/check_examples.py
```

如能提供章节表或让 `outline.json` 带 `source_map`，脚本还会检查锚点是否存在；没有这两者时，仍会检查 schema、锚点格式与账本一致性。脚本不能替代内容核对（说话场合、时间线、主题/意象是否误读仍需人工/Agent 复核）。

生成模式（`source_type=generated`）无需章节表：`source_map` 就是计划章节列表，脚本会同时检查 `generation` 元数据、`total_words=null` 与生成锚点自洽。

## 仓库结构

```
novel-structure-deconstructor/
├─ SKILL.md                         # skill 入口：模式路由、工作流、硬性规则
├─ README.md
├─ README.en.md                     # English overview
├─ INSTALL.md                       # 安装与快速使用
├─ CONTRIBUTING.md                  # 贡献、校验与版本规则
├─ CHANGELOG.md
├─ VERSION                          # 1.0.0
├─ .gitignore
├─ references/
│  ├─ deconstruct-outline.md        # 拆解精简核心（默认读）
│  ├─ deconstruct-outline-full.md   # 拆解完整版（按需局部查）
│  ├─ generate-outline.md           # 生成模式（一句话 → 大纲）方法
│  ├─ language-layer.md             # 语言构成层（按需）
│  ├─ texture-layer.md              # 人味纹理层（按需）
│  ├─ anti-ai-flavor.md             # 反 AI 味检查与改写清单
│  ├─ generate-text.md              # 按包生成正文协议（按需）
│  ├─ audit-text.md                 # 正文审计协议（按需）
│  ├─ blind-test.md                 # 盲测协议与评分表（维护者用）
│  └─ audit-outline.md              # 独立复核清单与提示词
├─ schemas/
│  ├─ outline.schema.json           # outline.json 输出契约
│  ├─ language.schema.json          # language.json 输出契约
│  └─ texture.schema.json           # texture.json 输出契约
├─ templates/
│  ├─ manifest.yaml                 # Novel Pack 清单模板
│  ├─ outline.json                  # outline.json 空白骨架
│  ├─ language.json                 # language.json 空白骨架
│  └─ texture.json                  # texture.json 空白骨架
├─ scripts/
│  ├─ validate_outline.py           # outline.json 校验
│  ├─ validate_language.py          # language.json 校验
│  ├─ validate_texture.py           # texture.json 校验
│  ├─ split_corpus.py               # 按 Markdown 标题切章 + chapters.json + 语料统计
│  ├─ text_stats.py                 # 正文/语料机械统计
│  └─ check_examples.py             # 全示例校验 + 工具 smoke test
├─ .github/workflows/validate.yml   # CI：编译脚本 + 校验全部示例
└─ examples/
   ├─ original-demo/                # 拆解示例：原文 + 大纲层产物
   ├─ generated-demo/               # 生成第一层示例：一句话设定 + 全书大纲
   ├─ generated-demo-volume/        # 生成第二层示例：由第一卷展开为卷内章纲
   ├─ generated-demo-chapter/       # 生成第三层示例：由第一章展开为单章场景
   ├─ generated-demo-text/          # 按包生成示例：第一章草稿 + 简报 + 审计报告
   ├─ sci-fi-demo/                  # 多类型示例：科幻悬疑
   └─ romance-demo/                 # 多类型示例：都市情感
```

## 路线图

| 版本 | 内容 |
|---|---|
| v0.1.0 | 全书大纲层：方法、schema、模板与原创示例 |
| v0.1.1 | 大纲层契约加固：锚点格式、`source_map`、信息账本按角色记录、节律模式结构化、推断纪律与示例修订 |
| v0.1.2 | 大纲层增强：`ending`/`themes`/`motifs`、人物 `null` 字段、解释性置信度、风险复核清单、自带校验脚本 |
| v0.1.3 | 精度加固：信息账本单命题/知情边界、结尾同位意象与 main resolution 一致、事件章节/主语核对、字数口径、校验脚本补充、独立复核指南 |
| v0.1.4 | 生成模式：`source_type=generated` + `generation` 元数据 + 计划章节 `source_map`；一句话 → 全书大纲层 |
| v0.1.5 | 第一层正式化：`generation.layer`/`granularity`，长篇按卷/部粒度，短篇按章节粒度；分层生成协议第一层 |
| v0.2.0 | 第二层：`layer=volume`，由全局大纲展开一卷为卷内章纲；新增 `parent`/`scope`；示例 `generated-demo-volume` |
| v0.3.0 | 第三层：`layer=chapter`，由卷内章纲展开一章为单章场景构成；示例 `generated-demo-chapter` |
| v0.3.1 | 省 token：SKILL 精简、默认不读 schema、不启用独立复核；拆解参考拆分精简版与完整版 |
| v0.4.0 | 语言构成层：`language.json`（拆解/生成）、`validate_language.py`、示例；按需加载 |
| v0.5.0 | 人味纹理层：`texture.json`（拆解/生成）、`validate_texture.py`、反 AI 味清单 |
| v0.6.0 | 按包生成正文协议 + 反 AI 味自查 + 独立文本审计方法；示例 `generated-demo-text` |
| v0.7.0 | 语料切分与统计脚本、示例校验套件、校验脚本增强、GitHub Actions |
| v0.7.1 | 多类型示例（科幻、都市情感）+ 盲测协议/评分表；实际盲测跑分待做 |
| v1.0.0 | 当前稳定版：schema 冻结在 1.0.0；`INSTALL.md`、`CONTRIBUTING.md`、`README.en.md` |

## 版本与 schema 冻结

v1.0.0 起，`outline`、`language`、`texture` 三个 schema 冻结在 **1.0.0**：不再改名或删除既有字段。兼容性的可选字段新增走次版本；破坏性改动需等 2.0.0。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可协议

本项目采用 MIT License，详见 [LICENSE](LICENSE)。

## 版权与数据

- 不要将受版权保护的小说全文、长段摘录或用户书稿提交到本仓库；仓库示例只使用原创文本或确认可用的公有领域/授权文本。`synopsis`/`notes` 输入的 `source_map` 也应只记录来源位置，不要在公开仓库附带受版权保护的完整摘要。
- `.gitignore` 默认忽略 `private/`、`manuscripts/` 与 `packs/`，避免把私人语料和拆解误提交。
- Novel Pack 应提炼可迁移的手法与约束，不应成为原书的替代品；生成新文本时不要搬运原书的人物、设定与情节。
