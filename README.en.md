# Novel Structure Deconstructor

A DeepSeek Harness (DSH) skill that turns a novel into reusable structure, language, and human-texture constraints — or turns a one-sentence premise into a **Novel Pack** that another AI can write from.

> **Status: v1.0.0 (stable)** — schemas frozen at `1.0.0`. The core path is: deconstruct or generate an outline → language layer → human-texture layer → pack-based text generation → text audit. See [CHANGELOG.md](CHANGELOG.md) for history.

中文说明见 [README.md](README.md)。安装步骤见 [INSTALL.md](INSTALL.md)，参与贡献见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## What it does

A normal “book breakdown” returns a plot summary and adjectives like “delicate prose”. Those do not survive a new story or a new model. This skill instead writes constraints that are:

- **Anchored** — claims point back to a chapter, scene, or source unit;
- **Actionable** — `apply` says what to do; `avoid` says what to avoid;
- **Calibrated** — facts, inferences, values, and unknowns are separated; interpretive fields use `medium`/`low` confidence;
- **Layered and token-aware** — the short `SKILL.md` routes to one compact reference for the current mode; schema files are opened only when a validator reports a problem.

## Capabilities (v1.0.0)

### Structure layers

- **Deconstruction mode**: from full text, chapter files, a synopsis, or author notes → a whole-book outline (`outline.json`). Synopses and notes must declare `source_type` and source mapping; they never claim to have read the full text.
- **Generation mode** — start from a one-sentence premise:
  - `layer=global`: whole-book skeleton; long-form projects use `granularity=volume`, short works may use `chapter`;
  - `layer=volume`: expand one volume into a chapter outline;
  - `layer=chapter`: expand one chapter into a scene-based plan.
- `generation` records `premise`, `constraints`, `assumptions`, `layer`, `granularity`, `parent`, and `scope`, so user requirements and AI defaults remain distinguishable.
- Outline contents: premise, structure/parts/turning points, character arcs, themes, motifs, ending, setups and information ledgers, rhythm samples, coverage, transferable rules, and open questions.

### Language and texture layers (loaded only when needed)

- `language.json` — 3–8 executable dimensions: sentence rhythm, narrative distance, dialogue, lexicon, imagery, openings/closings. Each has an observation, evidence anchors, `apply`, `avoid`, and confidence. Supports both deconstruction and generated style design.
- `texture.json` — 3–8 human-texture markers: lived-in procedure, irrelevant actions, self-deception, procedural euphemism, collective silence, unglamorous bodily details. Each is written as an executable mechanism, not a vague compliment.
- `references/anti-ai-flavor.md` — a 16-item checklist for writing and revision: symmetry, paragraph-ending aphorisms, over-explanation, tidy dialogue, omniscient characters, no cost of living, and more.

### Pack-based prose and audit

- `references/generate-text.md` — use a `chapter`-level outline plus `language.json` and `texture.json` to write a chapter/scene into `drafts/*.md`. It produces `generation-brief.md` for target anchors, budget, pack files, and any deliberate deviations.
- `references/audit-text.md` — an independent reviewer checks scene goals, POV/knowledge boundaries, user constraints, language/texture execution, anti-AI patterns, and readability; severity is high/medium/low and the verdict is `PASS`, `PASS_WITH_NOTES`, or `FAIL`.
- Example: `examples/generated-demo-text/` includes a draft (`ch01.md`), generation brief, audit report, and README.

### Corpus and validation tools

- `scripts/validate_outline.py` — outline schema, anchors, setup/paid, known_by/characters_learn_at consistency, fact atomicity warnings.
- `scripts/validate_language.py` / `validate_texture.py` — layer schema, anchors, quote-verbatim checks, confidence rules.
- `scripts/check_examples.py` — validates every example and smoke-tests the corpus tools (`All 12 checks passed`).
- `scripts/split_corpus.py` — splits Markdown headings into `chapters.json`, `chapters/*.md`, and `corpus_stats.json`.
- `scripts/text_stats.py` — Han/character counts, paragraphs, dialogue-paragraph ratio, sentence-length distribution, punctuation counts.
- `.github/workflows/validate.yml` — compiles scripts and runs the full example suite on push and pull request.

## Token-saving by design

- `SKILL.md` stays a compact router. Read only the reference and small template for your current mode.
- Do not preload the full schemas, all examples, or validator source. Use `templates/outline.json` to write; open the schema only when a validator complains.
- Independent review is off by default: run the validators and the short self-check first. Use `references/audit-outline.md` only when the user asks, or for a high-risk/long project.
- Language, texture, and text-audit references never enter the default outline path.

## Install

```powershell
$skills = Join-Path $env:USERPROFILE ".dsh\skills"
$repo   = Join-Path $skills "novel-structure-deconstructor"
New-Item -ItemType Directory -Force -Path $skills | Out-Null
if (Test-Path $repo) { git -C $repo pull } else {
  git clone https://github.com/Ll-666666/novel-structure-deconstructor.git $repo
}
```

Requires Python 3.9+ only for the optional scripts; no third-party packages. See [INSTALL.md](INSTALL.md) for project-level paths, macOS/Linux, updating, and verification.

## Quick use

### Deconstruct an existing work

```text
用 novel-structure-deconstructor 拆解这本小说的大纲，输出到 packs/my-book/。
源文件：C:\path\to\source.md
```

### One-sentence premise → outline

```text
用 novel-structure-deconstructor 的第一层（global）给这句话生成全书大纲：
“一个替亡者整理遗物的钟表匠，发现每只停摆的表都记着死者最后一次说谎的时间。”
约束：悬疑 + 轻奇幻；单男主；第一人称限知；三卷长篇；只要全书骨架；开放式结局。
```

Then expand layers as needed: `layer=volume` for one volume → chapter outline; `layer=chapter` for one chapter → scenes. For a short story, the first layer may use `granularity=chapter` directly.

### Add optional layers

```text
用 novel-structure-deconstructor 的语言构成层，产出 language.json。
用 novel-structure-deconstructor 的人味纹理层，产出 texture.json，并读反 AI 味清单检查草稿。
```

### Write prose from the pack

```text
用 novel-structure-deconstructor 的按包生成协议，以这个 pack 的 chapter 层 outline、language、texture
写第一章，输出 drafts/ch01.md 和 generation-brief.md。
```

Then ask for `文本审计协议` for an independent `audit-report.md`.

## Validate

```powershell
python scripts/validate_outline.py --outline packs/<slug>/outline.json
python scripts/validate_language.py --language packs/<slug>/language.json --source <source.md>
python scripts/validate_texture.py --texture packs/<slug>/texture.json --source <source.md>
python scripts/text_stats.py --text packs/<slug>/drafts/ch01.md
python scripts/check_examples.py
```

Validators check mechanical consistency; they cannot replace reading for scene attribution, timeline, theme, or tone.

## Repository layout

```text
novel-structure-deconstructor/
├─ SKILL.md                      # runtime entry: mode routing, minimal workflows, hard rules
├─ README.md / README.en.md      # Chinese / English overview
├─ INSTALL.md / CONTRIBUTING.md
├─ CHANGELOG.md
├─ references/
│  ├─ deconstruct-outline.md     # compact default deconstruction core
│  ├─ deconstruct-outline-full.md# full version, for selective lookup
│  ├─ generate-outline.md        # one-sentence premise → outline (3 layers)
│  ├─ language-layer.md
│  ├─ texture-layer.md
│  ├─ anti-ai-flavor.md
│  ├─ generate-text.md
│  ├─ audit-text.md
│  ├─ audit-outline.md
│  └─ blind-test.md
├─ schemas/
│  ├─ outline.schema.json
│  ├─ language.schema.json
│  └─ texture.schema.json
├─ templates/
│  ├─ manifest.yaml
│  ├─ outline.json
│  ├─ language.json
│  └─ texture.json
├─ scripts/
│  ├─ validate_outline.py / validate_language.py / validate_texture.py
│  ├─ split_corpus.py / text_stats.py / check_examples.py
├─ .github/workflows/validate.yml
└─ examples/
   ├─ original-demo/             # deconstruction short story
   ├─ generated-demo/            # generated whole-book outline
   ├─ generated-demo-volume/     # volume → chapter outline
   ├─ generated-demo-chapter/    # chapter → scenes
   ├─ generated-demo-text/       # pack-based draft + brief + audit
   ├─ sci-fi-demo/               # multi-genre outline example
   └─ romance-demo/              # multi-genre outline example
```

## Versioning and schema freeze

- **v1.0.0**: `outline`, `language`, and `texture` schemas are frozen at `1.0.0`.
- Additive/backward-compatible changes are documented and released as a minor version; breaking changes require `2.0.0`.
- See [CHANGELOG.md](CHANGELOG.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## Known limits and next work

- No standalone automatic prose CLI: prose generation is a protocol executed by the Agent using the pack, not a deterministic built-in generator.
- Blind-test protocols and a scoring rubric exist (`references/blind-test.md`), but no full multi-type blind score has been published yet.
- Extending examples/genres, more English documentation, and optional tooling remain welcome contributions.

## License and data policy

MIT License — see [LICENSE](LICENSE). Do not commit copyrighted full texts, long excerpts, private manuscripts, or tokens. `private/`, `packs/`, and `manuscripts/` are ignored by Git. A Novel Pack should preserve transferable method, not replace the source work.
