#!/usr/bin/env python3
"""Validate an outline.json against outline.schema.json (subset used by it),
check anchor existence when source_map/--chapters is available, and run the
extra semantic checks added in v0.1.1–v0.4.0 (including fact-atomicity warnings).

Usage:
  python validate_outline.py --outline <outline.json> [--schema <schema.json>] [--chapters <chapters.json>]
"""
import argparse
import json
import re
import sys
from pathlib import Path

ANCHOR_RE = re.compile(r"^(?:p\d{2,}|ch\d{2,}(?:-s\d{2,})?|src\d{2,})$")


def type_ok(value, t):
    if t == "object":
        return isinstance(value, dict)
    if t == "array":
        return isinstance(value, list)
    if t == "string":
        return isinstance(value, str)
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "boolean":
        return isinstance(value, bool)
    if t == "null":
        return value is None
    raise ValueError(f"unknown type {t!r}")


def resolve_ref(schema, root):
    while "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            raise ValueError(f"unsupported $ref {ref!r}")
        target = root
        for part in ref[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            target = target[part]
        schema = target
    return schema


def validate(instance, schema, root, path="$", errors=None):
    if errors is None:
        errors = []
    schema = resolve_ref(schema, root)

    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(type_ok(instance, one) for one in types):
            errors.append(f"{path}: expected type {t}, got {type(instance).__name__}")
            return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in enum {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: length {len(instance)} < minLength {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} does not match pattern {schema['pattern']!r}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required property {req!r}")
        props = schema.get("properties", {})
        for key, value in instance.items():
            if key in props:
                validate(value, props[key], root, f"{path}.{key}", errors)
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property {key!r}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: {len(instance)} items < minItems {schema['minItems']}")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for i, item in enumerate(instance):
                validate(item, item_schema, root, f"{path}[{i}]", errors)

    for sub in schema.get("allOf", []):
        validate(instance, sub, root, path, errors)

    if "anyOf" in schema:
        branch_results = [validate(instance, sub, root, path, []) for sub in schema["anyOf"]]
        if not any(not result for result in branch_results):
            errors.append(f"{path}: anyOf failed: {branch_results}")

    if "oneOf" in schema:
        branch_results = [validate(instance, sub, root, path, []) for sub in schema["oneOf"]]
        valid_count = sum(1 for result in branch_results if not result)
        if valid_count != 1:
            errors.append(
                f"{path}: oneOf expected exactly 1 matching branch, got {valid_count}: {branch_results}"
            )

    if "if" in schema:
        if_not = validate(instance, schema["if"], root, path, [])
        if not if_not:
            if "then" in schema:
                validate(instance, schema["then"], root, path, errors)
        elif "else" in schema:
            validate(instance, schema["else"], root, path, errors)

    return errors


def collect_anchors(data):
    anchors = []

    def add(path, value):
        if isinstance(value, str) and ANCHOR_RE.fullmatch(value):
            anchors.append((path, value))

    structure = data.get("structure") or {}
    for i, part in enumerate(structure.get("parts") or []):
        for j, a in enumerate(part.get("chapters") or []):
            add(f"structure.parts[{i}].chapters[{j}]", a)
    for i, tp in enumerate(structure.get("turning_points") or []):
        add(f"structure.turning_points[{i}].anchor", tp.get("anchor"))

    for i, arc in enumerate(data.get("arcs") or []):
        for j, stage in enumerate(arc.get("stages") or []):
            add(f"arcs[{i}].stages[{j}].anchor", stage.get("anchor"))

    for i, ch in enumerate(data.get("characters") or []):
        for j, a in enumerate(ch.get("key_anchors") or []):
            add(f"characters[{i}].key_anchors[{j}]", a)

    ledgers = data.get("ledgers") or {}
    for i, setup in enumerate(ledgers.get("setups") or []):
        add(f"ledgers.setups[{i}].planted_at", setup.get("planted_at"))
        add(f"ledgers.setups[{i}].paid_at", setup.get("paid_at"))
    for i, info in enumerate(ledgers.get("information") or []):
        add(f"ledgers.information[{i}].reader_learns_at", info.get("reader_learns_at"))
        for j, entry in enumerate(info.get("characters_learn_at") or []):
            add(f"ledgers.information[{i}].characters_learn_at[{j}].at", entry.get("at"))

    rhythm = data.get("rhythm") or {}
    for i, r in enumerate(rhythm.get("chapters") or []):
        add(f"rhythm.chapters[{i}].anchor", r.get("anchor"))
    for i, p in enumerate(rhythm.get("patterns") or []):
        for j, a in enumerate(p.get("evidence") or []):
            add(f"rhythm.patterns[{i}].evidence[{j}]", a)

    for i, rule in enumerate(data.get("transferable_rules") or []):
        for j, a in enumerate(rule.get("evidence") or []):
            add(f"transferable_rules[{i}].evidence[{j}]", a)

    for i, theme in enumerate(data.get("themes") or []):
        for j, a in enumerate(theme.get("evidence") or []):
            add(f"themes[{i}].evidence[{j}]", a)
    for i, motif in enumerate(data.get("motifs") or []):
        for j, a in enumerate(motif.get("evidence") or []):
            add(f"motifs[{i}].evidence[{j}]", a)
    ending = data.get("ending") or {}
    for j, a in enumerate(ending.get("anchors") or []):
        add(f"ending.anchors[{j}]", a)

    coverage = data.get("coverage") or {}
    for i, a in enumerate(coverage.get("units_read") or []):
        add(f"coverage.units_read[{i}]", a)

    for i, item in enumerate(data.get("source_map") or []):
        add(f"source_map[{i}].anchor", item.get("anchor"))

    return anchors


def _strip_quoted(text):
    for pattern in (r'“[^”]*”', r'『[^』]*』', r'「[^」]*」', r'"[^"]*"', r'‘[^’]*’'):
        text = re.sub(pattern, '', text)
    return text


def fact_atomicity_warnings(outline):
    warnings = []
    for i, info in enumerate((outline.get("ledgers") or {}).get("information") or []):
        fact = info.get("fact") or ""
        stripped = _strip_quoted(fact)
        if "；" in stripped or ";" in stripped:
            warnings.append(
                f"ledgers.information[{i}].fact contains ';' — split into single-proposition facts"
            )
        if len(re.findall(r"[。！？!?]", stripped)) > 1:
            warnings.append(
                f"ledgers.information[{i}].fact has multiple sentence endings — split into single-proposition facts"
            )
    return warnings


def semantic_checks(outline, valid_anchors):
    errors = []
    warnings = []

    book = outline.get("book") or {}
    source_type = book.get("source_type")
    data_anchors = collect_anchors(outline)
    source_map_entries = outline.get("source_map") or []
    source_map_anchors = {
        item.get("anchor") for item in source_map_entries if isinstance(item, dict)
    }
    src_anchors = {a for _, a in data_anchors if a.startswith("src")}

    if src_anchors and not source_map_anchors:
        errors.append("src anchors are used but source_map is missing")
    if src_anchors - source_map_anchors:
        errors.append(
            "src anchors used but not listed in source_map: %s"
            % sorted(src_anchors - source_map_anchors)
        )
    if valid_anchors is not None:
        for a in source_map_anchors:
            if a not in valid_anchors:
                errors.append(f"source_map anchor {a!r} is not in the allowed anchor set")

    if source_type in ("synopsis", "notes"):
        non_src = sorted({a for _, a in data_anchors if not a.startswith("src")})
        if non_src:
            errors.append(f"source_type={source_type} must use src anchors only, found: {non_src}")
        units_read = set((outline.get("coverage") or {}).get("units_read") or [])
        missing = units_read - source_map_anchors
        if missing:
            errors.append(f"coverage.units_read anchors missing from source_map: {sorted(missing)}")
        if book.get("total_words") is not None:
            errors.append("total_words must be null for synopsis/notes input")
        rhythm = outline.get("rhythm") or {}
        if rhythm.get("unit_type") not in (None, "source-unit", "mixed"):
            warnings.append(
                "synopsis/notes input: rhythm.unit_type is %r; expected source-unit or mixed"
                % rhythm.get("unit_type")
            )
    elif source_type == "generated":
        if book.get("total_words") is not None:
            errors.append("total_words must be null for generated input")
        if not outline.get("generation"):
            errors.append("generation metadata is required for generated input")
    elif valid_anchors is not None and any(a.startswith("src") for a in valid_anchors):
        # full-text with no chapters can still legitimately use src; mapping is required
        if not source_map_anchors:
            errors.append("src anchors are in use but source_map is missing")

    chars = outline.get("characters") or []
    char_ids = {c.get("id") for c in chars if isinstance(c, dict) and isinstance(c.get("id"), str)}
    info_items = (outline.get("ledgers") or {}).get("information") or []
    for i, info in enumerate(info_items):
        known_by = info.get("known_by") or []
        for name in known_by:
            if name not in char_ids:
                errors.append(f"ledgers.information[{i}].known_by: {name!r} is not a characters[].id")
        entries = info.get("characters_learn_at") or []
        seen = set()
        known_set = set(known_by)
        for j, entry in enumerate(entries):
            char = entry.get("character")
            if char not in char_ids:
                errors.append(
                    f"ledgers.information[{i}].characters_learn_at[{j}]: {char!r} is not a characters[].id"
                )
            if char in seen:
                warnings.append(
                    f"ledgers.information[{i}].characters_learn_at has duplicate character {char!r}"
                )
            seen.add(char)
            at = entry.get("at")
            if at in ("never", "unknown"):
                if char in known_set:
                    errors.append(
                        f"ledgers.information[{i}]: character {char!r} has at={at!r} but appears in known_by"
                    )
            elif char not in known_set:
                errors.append(
                    f"ledgers.information[{i}]: character {char!r} learns at {at!r} but is missing from known_by"
                )

    warnings.extend(fact_atomicity_warnings(outline))
    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", required=True)
    default_schema = Path(__file__).resolve().parent.parent / "schemas" / "outline.schema.json"
    ap.add_argument("--schema", default=str(default_schema))
    ap.add_argument("--chapters")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    outline = json.loads(Path(args.outline).read_text(encoding="utf-8"))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    source_map_anchors = {
        item.get("anchor")
        for item in (outline.get("source_map") or [])
        if isinstance(item, dict) and item.get("anchor")
    }

    if args.chapters:
        chapters = json.loads(Path(args.chapters).read_text(encoding="utf-8"))
        allowed = set(chapters.keys())
        check_existence = True
    elif source_map_anchors:
        allowed = set(source_map_anchors)
        check_existence = True
    else:
        allowed = set()
        check_existence = False

    errors = validate(outline, schema, schema)
    anchors = collect_anchors(outline)
    invalid = [(path, a) for path, a in anchors if check_existence and a not in allowed]
    semantic_errors, semantic_warnings = semantic_checks(
        outline, allowed if check_existence else None
    )
    if not check_existence:
        semantic_warnings.append(
            "anchor existence was not checked (no --chapters and no source_map); "
            "format/schema/semantic checks still ran"
        )

    coverage = outline.get("coverage") or {}
    rhythm = outline.get("rhythm") or {}
    counts = {
        "turning_points": len((outline.get("structure") or {}).get("turning_points") or []),
        "arcs": len(outline.get("arcs") or []),
        "characters": len(outline.get("characters") or []),
        "setups": len((outline.get("ledgers") or {}).get("setups") or []),
        "information": len((outline.get("ledgers") or {}).get("information") or []),
        "transferable_rules": len(outline.get("transferable_rules") or []),
        "rhythm_samples": len(rhythm.get("chapters") or []),
        "rhythm_patterns": len(rhythm.get("patterns") or []),
        "themes": len(outline.get("themes") or []),
        "motifs": len(outline.get("motifs") or []),
        "source_map": len(outline.get("source_map") or []),
    }

    result = {
        "outline": str(args.outline),
        "schema_valid": not errors,
        "schema_errors": errors,
        "semantic_valid": not semantic_errors and not invalid,
        "semantic_errors": semantic_errors,
        "semantic_warnings": semantic_warnings,
        "anchors_checked": len(anchors),
        "anchor_existence_checked": check_existence,
        "invalid_anchors": [{"path": p, "anchor": a} for p, a in invalid],
        "allowed_anchors": sorted(allowed),
        "coverage": {
            "units_total": coverage.get("units_total"),
            "units_read": coverage.get("units_read"),
            "unread_or_unverified": coverage.get("unread_or_unverified"),
        },
        "counts": counts,
    }

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    ok = not errors and not semantic_errors and not invalid
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
