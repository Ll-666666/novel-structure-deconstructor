# Contributing

Thanks for improving `novel-structure-deconstructor`. This project is a skill/pack for DSH and other Agent harnesses: clear contracts, runnable examples, and honest limits matter more than volume.

## Ways to contribute

- Add or refine a genre example (科幻、都市情感、武侠、悬疑、历史、言情、群像等).
- Improve validators or corpus tools (Python standard library only; no network).
- Fix documentation, English translation, or method clarity.
- Report a bug with a minimal JSON pack, the command you ran, and the full error output.
- Add blind-test results using the protocol in `references/blind-test.md`.

## Ground rules

- **No copyrighted source material** in commits. Examples must be original, public-domain, licensed, or user-provided with permission. Do not commit real manuscripts, private packs, or long excerpts.
- **No secrets.** Do not include GitHub tokens, cookies, or credentials in issues, examples, logs, or screenshots.
- **Evidence over adjectives.** A rule/reference should say what to do, when, and what to avoid. No “文笔细腻/语言优美” as method content.
- **Inference discipline.** In deconstruction mode, do not present guesses as facts. Mark confidence and add `open_questions`/`limitations` when needed.
- **Keep token cost intentional.** `SKILL.md` stays a short router; detailed material belongs in a reference loaded only when relevant. Do not add mandatory reads to the default path.
- Contributions are accepted under the repository's MIT License.

## Local development

1. Fork/clone and create a branch: `feat/…`, `fix/…`, or `docs/…`.
2. Use Python 3.9+.
3. Run the complete local suite:

```powershell
python -m compileall -q scripts
python scripts/check_examples.py
```

4. If you add an example recognized by `check_examples.py`, add it there and make sure its `manifest.yaml` says which layers are done.

## Validators

| Script | Purpose |
|---|---|
| `scripts/validate_outline.py` | outline.json: schema, anchors, ledgers, generation metadata |
| `scripts/validate_language.py` | language.json: dimensions, anchors, quote checks |
| `scripts/validate_texture.py` | texture.json: markers, anchors, quote checks |
| `scripts/check_examples.py` | all examples + tool smoke tests |
| `scripts/text_stats.py` | mechanical text stats (budget/dialogue/sentence lengths) |
| `scripts/split_corpus.py` | split Markdown sources by headings and write chapters/statistics |

New validator behavior must keep existing examples passing. Add a negative test or document the new check in the PR. Validators should stay standard-library-only and avoid network calls.

## Adding an example

A generated example usually contains:

```text
examples/<name>/
  prompt.md
  manifest.yaml
  outline.json          # and optionally language.json / texture.json / drafts/
```

Requirements:

- `prompt.md` names the premise and constraints; no copied source text unless original/public-domain.
- `manifest.yaml` has a consistent `pack_version` and `schema_versions`.
- `outline.json` uses the current `schema_version` and passes `validate_outline.py` with zero warnings.
- Optional language/texture files pass their validators; deconstruct examples should provide a source file for quote checking.
- Add the example to `scripts/check_examples.py` when it is part of the smoke suite.

## Style and language

- Chinese is the primary documentation language; `README.en.md` is the English overview. New English changes should be mirrored in Chinese where relevant.
- Use short paragraphs and concrete examples.
- In generated prose, prefer specific objects/actions, partial knowledge, and ordinary human noise over polished summary lines. Do not over-use rhetorical symmetry or explanation.
- Keep field names and schema versions exact; don't rename fields silently.

## Versioning and schema freeze

v1.0.0 freezes the `outline`, `language`, and `texture` schemas at `1.0.0`.

- **Patch** (`1.0.x`): docs, examples, bug fixes, wording that does not change accepted schema.
- **Minor** (`1.x.0`): backward-compatible additions (e.g. a new optional field) must be explicitly documented and reflected in validators.
- **Major** (`2.0.0`): breaking/removal/rename changes only.
- Update `CHANGELOG.md` for user-visible changes. Keep versions consistent across schemas, templates, examples, and README status.

## Pull request checklist

- [ ] `python -m compileall -q scripts` passes
- [ ] `python scripts/check_examples.py` passes (currently 12 checks; update the count if you add one)
- [ ] New/changed examples are original and contain no private/copyrighted text
- [ ] Validators catch the intended failure and do not break existing examples
- [ ] README/CHANGELOG/references updated where needed
- [ ] No secrets, tokens, personal data, or absolute local paths committed

## Blind tests

Follow `references/blind-test.md`: fixed prompts, two arms (skill and baseline), anonymized outputs, independent judge, 5-point rubric, and a record of model/settings/limitations. Do not present a single self-evaluation as a benchmark result.
