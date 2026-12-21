# Installation & Quick Start

This repository is a **DeepSeek Harness (DSH) skill** named `novel-structure-deconstructor`. It works with any DSH session that can read a skill directory; the validators and helper scripts need only Python's standard library.

## Requirements

- DeepSeek Harness (or another Agent platform that loads `SKILL.md` skill directories)
- Git, for cloning and updating
- Python 3.9+ (optional, but recommended for validation and corpus tools)

No third-party Python packages are required.

## 1. Install the skill

### Option A — DSH user-level (recommended)

PowerShell:

```powershell
$skills = Join-Path $env:USERPROFILE ".dsh\skills"
$repo   = Join-Path $skills "novel-structure-deconstructor"
New-Item -ItemType Directory -Force -Path $skills | Out-Null
if (Test-Path $repo) {
    git -C $repo pull
} else {
    git clone https://github.com/Ll-666666/novel-structure-deconstructor.git $repo
}
```

macOS / Linux:

```bash
mkdir -p "$HOME/.dsh/skills"
git clone https://github.com/Ll-666666/novel-structure-deconstructor.git "$HOME/.dsh/skills/novel-structure-deconstructor"
```

### Option B — project-level skill

Copy or clone the folder as:

```text
<your-project>/.dsh/skills/novel-structure-deconstructor/
```

or

```text
<your-project>/.agents/skills/novel-structure-deconstructor/
```

Keep the directory name exactly `novel-structure-deconstructor`; `SKILL.md` must be directly inside it.

### Option C — local checkout

If you already have a checkout, point DSH at it or copy the whole folder to one of the locations above. Do not copy only `SKILL.md`: the references, templates, schemas, and scripts are all part of the skill.

## 2. Verify the installation

```powershell
cd "$env:USERPROFILE\.dsh\skills\novel-structure-deconstructor"   # or your checkout path
python -m compileall -q scripts
python scripts/check_examples.py
```

Expected: `All 12 checks passed`. The script validates every example and runs the corpus-tool smoke tests.

## 3. Reload DSH

Open a new DSH session (or reload the skill catalog). The skill should now be available as `novel-structure-deconstructor`.

## 4. Quick use

Ask in natural language; include the input and the mode you want.

### Deconstruct an existing text

```text
用 novel-structure-deconstructor 拆解这本小说的大纲，输出到 packs/my-book/。
源文件：C:\path\to\source.md
```

### One-sentence premise → whole-book outline

```text
用 novel-structure-deconstructor 的第一层（global）给这句话生成全书大纲：
“一个替亡者整理遗物的钟表匠，发现每只停摆的表都记着死者最后一次说谎的时间。”
约束：悬疑 + 轻奇幻；单男主；第一人称限知；三卷长篇；只要全书骨架；开放式结局。
```

For long forms use `granularity=volume`; for a short story use `granularity=chapter`.

### Optional layers

```text
用语言构成层产出 language.json。
用人味纹理层产出 texture.json，再用反 AI 味清单检查草稿。
用第二层（volume）展开第一卷 p01；用第三层（chapter）展开 ch01。
```

### Write prose from a pack

```text
用按包生成协议，以这份 pack 的 chapter 层 outline、language、texture 写第一章，
输出 drafts/ch01.md 和 generation-brief.md。
```

Then, if desired:

```text
用文本审计协议独立审查 drafts/ch01.md，写出 audit-report.md。
```

## 5. Validate your own pack

```powershell
python scripts\validate_outline.py --outline packs\<slug>\outline.json
python scripts\validate_language.py --language packs\<slug>\language.json --source <source.md>
python scripts\validate_texture.py --texture packs\<slug>\texture.json --source <source.md>
python scripts\text_stats.py --text packs\<slug>\drafts\ch01.md
```

- Full-text deconstruction: pass `--chapters <chapters.json>` if available.
- Source with Markdown headings but no chapter map: `python scripts\split_corpus.py --source <source.md> --out-dir <out-dir>`.
- Validation errors are actionable: fix schema/semantic errors and warnings before delivery.

## 6. Updating

```powershell
git -C "$env:USERPROFILE\.dsh\skills\novel-structure-deconstructor" pull
python scripts\check_examples.py
```

## Notes

- `packs/`, `private/`, and `manuscripts/` are ignored by Git. Keep private source texts and generated packs out of public commits.
- The `SKILL.md` is the runtime entry point. References are loaded on demand to save tokens; see README for the layer map.
- Schema versions are frozen for v1.0.0. See `CONTRIBUTING.md` for compatibility policy.
