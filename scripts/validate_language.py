#!/usr/bin/env python3
"""Validate a Novel Pack language.json (language layer) without network access.

Checks the language-layer contract: required fields, dimension/evidence shape,
anchor format/existence, quote presence in source, confidence policies.
Uses only the Python standard library.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ANCHOR_RE = re.compile(r"^(?:p\d{2,}|ch\d{2,}(?:-s\d{2,})?|src\d{2,})$")
SOURCE_TYPES = {"full-text", "partial-text", "synopsis", "notes", "generated"}
UNITS = {"book", "volume", "chapter", "scene", "sample"}
CONFIDENCE = {"medium", "low"}
SHARES = {"none", "low", "medium", "high", "unknown"}

TOP_KEYS = {
    "schema_version", "layer", "book", "scope", "coverage", "summary",
    "dimensions", "dialogue", "lexicon", "do_not_copy", "open_questions",
}
BOOK_KEYS = {"slug", "title", "author", "language", "source_type"}
SCOPE_KEYS = {"unit", "anchors", "note"}
COVERAGE_KEYS = {"units_total", "units_read", "unread_or_unverified", "limitations"}
DIM_REQUIRED = {"id", "name", "observation", "evidence", "apply", "avoid", "confidence"}
DIM_KEYS = DIM_REQUIRED | {"quote"}
DIALOGUE_KEYS = {"share", "observation", "evidence", "apply", "avoid", "confidence"}
LEXICON_KEYS = {"keywords", "patterns", "avoid", "evidence"}


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def add(errors, path, message):
    errors.append(f"{path}: {message}")


def check_string(errors, obj, key, path, min_len=1):
    v = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(v, str) or len(v.strip()) < min_len:
        add(errors, f"{path}.{key}", f"must be a string of length >= {min_len}")


def check_string_list(errors, v, path, min_items=0):
    if not isinstance(v, list):
        add(errors, path, "must be an array")
        return False
    if len(v) < min_items:
        add(errors, path, f"must contain at least {min_items} items")
    for i, item in enumerate(v):
        if not isinstance(item, str) or not item.strip():
            add(errors, f"{path}[{i}]", "must be a non-empty string")
    return True


def check_anchor(errors, value, path):
    if not isinstance(value, str) or not ANCHOR_RE.match(value):
        add(errors, path, f"invalid anchor {value!r}")
        return False
    return True


def collect_anchors(obj, errors):
    """Return [(path, anchor)] and record format errors."""
    found = []

    def add_anchor(value, path):
        if check_anchor(errors, value, path):
            found.append((path, value))

    scope = obj.get("scope")
    if isinstance(scope, dict):
        anchors = scope.get("anchors")
        if isinstance(anchors, list):
            for i, a in enumerate(anchors):
                add_anchor(a, f"scope.anchors[{i}]")
    coverage = obj.get("coverage")
    if isinstance(coverage, dict):
        anchors = coverage.get("units_read")
        if isinstance(anchors, list):
            for i, a in enumerate(anchors):
                add_anchor(a, f"coverage.units_read[{i}]")

    for i, dim in enumerate(obj.get("dimensions") or []):
        if isinstance(dim, dict) and isinstance(dim.get("evidence"), list):
            for j, a in enumerate(dim["evidence"]):
                add_anchor(a, f"dimensions[{i}].evidence[{j}]")
    dialogue = obj.get("dialogue")
    if isinstance(dialogue, dict) and isinstance(dialogue.get("evidence"), list):
        for j, a in enumerate(dialogue["evidence"]):
            add_anchor(a, f"dialogue.evidence[{j}]")
    lexicon = obj.get("lexicon")
    if isinstance(lexicon, dict) and isinstance(lexicon.get("evidence"), list):
        for j, a in enumerate(lexicon["evidence"]):
            add_anchor(a, f"lexicon.evidence[{j}]")
    return found


def collect_quotes(obj):
    quotes = []
    for i, dim in enumerate(obj.get("dimensions") or []):
        if isinstance(dim, dict) and isinstance(dim.get("quote"), str):
            quotes.append((f"dimensions[{i}].quote", dim["quote"]))
    return quotes


def validate(obj):
    errors = []
    if not isinstance(obj, dict):
        return ["$: top-level value must be an object"]

    for k in obj:
        if k not in TOP_KEYS:
            add(errors, f"$.{k}", "additional property is not allowed")

    if obj.get("schema_version") != "0.1.0":
        add(errors, "$.schema_version", "must be '0.1.0'")
    if obj.get("layer") != "language":
        add(errors, "$.layer", "must be 'language'")

    book = obj.get("book")
    if not isinstance(book, dict):
        add(errors, "$.book", "must be an object")
    else:
        for k in book:
            if k not in BOOK_KEYS:
                add(errors, f"$.book.{k}", "additional property is not allowed")
        for k in ("slug", "title", "language"):
            check_string(errors, book, k, "$.book")
        if book.get("source_type") not in SOURCE_TYPES:
            add(errors, "$.book.source_type", f"must be one of {sorted(SOURCE_TYPES)}")
        if "author" in book and book["author"] is not None and not isinstance(book["author"], str):
            add(errors, "$.book.author", "must be a string or null")

    scope = obj.get("scope")
    if not isinstance(scope, dict):
        add(errors, "$.scope", "must be an object")
    else:
        for k in scope:
            if k not in SCOPE_KEYS:
                add(errors, f"$.scope.{k}", "additional property is not allowed")
        if scope.get("unit") not in UNITS:
            add(errors, "$.scope.unit", f"must be one of {sorted(UNITS)}")
        if not isinstance(scope.get("anchors"), list) or not scope.get("anchors"):
            add(errors, "$.scope.anchors", "must be a non-empty array of anchors")
        if "note" in scope and not isinstance(scope["note"], str):
            add(errors, "$.scope.note", "must be a string")

    coverage = obj.get("coverage")
    if not isinstance(coverage, dict):
        add(errors, "$.coverage", "must be an object")
    else:
        for k in coverage:
            if k not in COVERAGE_KEYS:
                add(errors, f"$.coverage.{k}", "additional property is not allowed")
        ut = coverage.get("units_total")
        if not (ut is None or (is_int(ut) and ut >= 0)):
            add(errors, "$.coverage.units_total", "must be a non-negative integer or null")
        check_string_list(errors, coverage.get("units_read"), "$.coverage.units_read")
        check_string_list(errors, coverage.get("unread_or_unverified"), "$.coverage.unread_or_unverified")
        check_string_list(errors, coverage.get("limitations"), "$.coverage.limitations")

    check_string(errors, obj, "summary", "$", 20)

    dims = obj.get("dimensions")
    if not isinstance(dims, list):
        add(errors, "$.dimensions", "must be an array")
    else:
        if not 3 <= len(dims) <= 8:
            add(errors, "$.dimensions", "must contain 3 to 8 dimensions")
        seen_ids = set()
        for i, dim in enumerate(dims):
            p = f"$.dimensions[{i}]"
            if not isinstance(dim, dict):
                add(errors, p, "must be an object")
                continue
            for k in dim:
                if k not in DIM_KEYS:
                    add(errors, f"{p}.{k}", "additional property is not allowed")
            for k in DIM_REQUIRED:
                if k not in dim:
                    add(errors, f"{p}.{k}", "is required")
            if isinstance(dim.get("id"), str):
                if not re.match(r"^lang\d{2,}$", dim["id"]):
                    add(errors, f"{p}.id", "must match ^lang\\d{2,}$")
                elif dim["id"] in seen_ids:
                    add(errors, f"{p}.id", "duplicate id")
                else:
                    seen_ids.add(dim["id"])
            for k in ("name", "observation", "apply", "avoid"):
                if k in dim:
                    check_string(errors, dim, k, p)
            if "evidence" in dim:
                ev = dim.get("evidence")
                if not isinstance(ev, list) or not ev:
                    add(errors, f"{p}.evidence", "must be a non-empty array of anchors")
            if "confidence" in dim and dim.get("confidence") not in CONFIDENCE:
                add(errors, f"{p}.confidence", f"must be one of {sorted(CONFIDENCE)}")
            if "quote" in dim:
                q = dim.get("quote")
                if not isinstance(q, str) or not q.strip() or len(q) > 240:
                    add(errors, f"{p}.quote", "must be a non-empty string of length <= 240")

    dialogue = obj.get("dialogue")
    if "dialogue" in obj:
        if not isinstance(dialogue, dict):
            add(errors, "$.dialogue", "must be an object")
        else:
            for k in dialogue:
                if k not in DIALOGUE_KEYS:
                    add(errors, f"$.dialogue.{k}", "additional property is not allowed")
            for k in DIALOGUE_KEYS:
                if k not in dialogue:
                    add(errors, f"$.dialogue.{k}", "is required")
            if dialogue.get("share") not in SHARES:
                add(errors, "$.dialogue.share", f"must be one of {sorted(SHARES)}")
            for k in ("observation", "apply", "avoid"):
                if k in dialogue:
                    check_string(errors, dialogue, k, "$.dialogue")
            if not isinstance(dialogue.get("evidence"), list) or not dialogue.get("evidence"):
                add(errors, "$.dialogue.evidence", "must be a non-empty array of anchors")
            if dialogue.get("confidence") not in CONFIDENCE:
                add(errors, "$.dialogue.confidence", f"must be one of {sorted(CONFIDENCE)}")

    lexicon = obj.get("lexicon")
    if "lexicon" in obj:
        if not isinstance(lexicon, dict):
            add(errors, "$.lexicon", "must be an object")
        else:
            for k in lexicon:
                if k not in LEXICON_KEYS:
                    add(errors, f"$.lexicon.{k}", "additional property is not allowed")
            for k in ("keywords", "patterns", "avoid"):
                if k not in lexicon:
                    add(errors, f"$.lexicon.{k}", "is required")
                else:
                    check_string_list(errors, lexicon.get(k), f"$.lexicon.{k}")
            if not isinstance(lexicon.get("evidence"), list) or not lexicon.get("evidence"):
                add(errors, "$.lexicon.evidence", "must be a non-empty array of anchors")

    if not isinstance(obj.get("do_not_copy"), list) or not obj.get("do_not_copy"):
        add(errors, "$.do_not_copy", "must be a non-empty array of strings")
    else:
        for i, item in enumerate(obj["do_not_copy"]):
            if not isinstance(item, str) or len(item.strip()) < 4:
                add(errors, f"$.do_not_copy[{i}]", "must be a non-empty string of length >= 4")
    if not isinstance(obj.get("open_questions"), list):
        add(errors, "$.open_questions", "must be an array")
    else:
        for i, item in enumerate(obj["open_questions"]):
            if not isinstance(item, str):
                add(errors, f"$.open_questions[{i}]", "must be a string")

    return errors


def load_allowed(outline_path, chapters_path):
    allowed = set()
    if outline_path and Path(outline_path).exists():
        outline = json.loads(Path(outline_path).read_text(encoding="utf-8"))
        for item in outline.get("source_map") or []:
            if isinstance(item, dict) and isinstance(item.get("anchor"), str):
                allowed.add(item["anchor"])
        for a in (outline.get("coverage") or {}).get("units_read") or []:
            if isinstance(a, str):
                allowed.add(a)
    if chapters_path and Path(chapters_path).exists():
        chapters = json.loads(Path(chapters_path).read_text(encoding="utf-8"))
        if isinstance(chapters, dict):
            allowed.update(k for k in chapters if isinstance(k, str))
    return allowed


def main():
    parser = argparse.ArgumentParser(description="Validate language.json for a Novel Pack")
    parser.add_argument("--language", required=True, help="path to language.json")
    parser.add_argument("--outline", help="outline.json for allowed anchors (default: sibling outline.json)")
    parser.add_argument("--chapters", help="chapters.json (optional)")
    parser.add_argument("--source", help="source.md for quote presence checks (optional)")
    parser.add_argument("--json-out", help="write result JSON here")
    args = parser.parse_args()

    p = Path(args.language)
    errors = []
    semantic_errors = []
    semantic_warnings = []
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"language": str(p), "schema_valid": False, "schema_errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1

    errors = validate(obj)
    anchors = collect_anchors(obj, errors)

    outline_path = Path(args.outline) if args.outline else p.parent / "outline.json"
    allowed = load_allowed(outline_path, args.chapters)
    invalid = []
    if allowed:
        for path, anchor in anchors:
            if anchor not in allowed:
                invalid.append({"path": path, "anchor": anchor})
        for item in invalid:
            semantic_errors.append(f"{item['path']}: anchor {item['anchor']!r} does not exist in outline/source_map")
    else:
        semantic_warnings.append(
            "anchor existence was not checked (no outline/source_map or --chapters); "
            "format/schema checks still ran"
        )

    # Quote checks: only when a source is provided. Quotes are optional in outline/generated mode.
    source_text = None
    if args.source:
        source_text = Path(args.source).read_text(encoding="utf-8")
    quotes = collect_quotes(obj)
    if source_text is not None:
        for path, quote in quotes:
            if quote not in source_text:
                semantic_errors.append(f"{path}: quote not found verbatim in source")
    elif quotes:
        semantic_warnings.append("quotes were not source-checked (no --source)")

    result = {
        "language": str(p),
        "schema_valid": not errors,
        "schema_errors": errors,
        "semantic_valid": not semantic_errors and not invalid,
        "semantic_errors": semantic_errors,
        "semantic_warnings": semantic_warnings,
        "anchors_checked": len(anchors),
        "anchor_existence_checked": bool(allowed),
        "invalid_anchors": invalid,
        "allowed_anchors": sorted(allowed),
        "counts": {
            "dimensions": len(obj.get("dimensions") or []) if isinstance(obj, dict) else 0,
            "quotes": len(quotes),
            "do_not_copy": len(obj.get("do_not_copy") or []) if isinstance(obj, dict) else 0,
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if (not errors and not semantic_errors and not invalid) else 1


if __name__ == "__main__":
    sys.exit(main())
