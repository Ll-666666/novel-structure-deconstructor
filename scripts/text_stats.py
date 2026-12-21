#!/usr/bin/env python3
"""Mechanical text statistics for a draft or source file (stdlib only).

Not a quality judge. Use after writing to check budget, dialogue share and
sentence-length distribution; semantic quality still needs audit-text.md.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HAN_RANGES = (
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF),
    (0x20000, 0x2FA1F),
    (0x30000, 0x323AF),
)


def is_han(ch):
    cp = ord(ch)
    return any(lo <= cp <= hi for lo, hi in HAN_RANGES)


def count_han(text):
    return sum(1 for ch in text if is_han(ch))


def body_text(text):
    """Drop markdown ATX headings; keep blockquote/prose lines."""
    lines = [ln for ln in text.splitlines() if not re.match(r"^\s{0,3}#{1,6}\s", ln)]
    return "\n".join(lines)


def paragraphs_of(text):
    return [p.strip() for p in re.split(r"\n\s*\n", body_text(text)) if p.strip()]


def sentences_of(text):
    # Split on sentence-ending punctuation and ellipsis runs. Keep short segments.
    out = []
    for para in paragraphs_of(text):
        for part in re.split(r"[。！？!?…]+", para):
            part = part.strip()
            if part and count_han(part) > 0:
                out.append(part)
    return out


def compute_stats(text, label=""):
    body = body_text(text)
    paras = paragraphs_of(text)
    sents = sentences_of(text)
    dialogue = sum(1 for p in paras if any(q in p for q in ("“", "”", "「", "」", '"')))
    lengths = [count_han(s) for s in sents]
    buckets = {"<=10": 0, "11-20": 0, "21-40": 0, "41+": 0}
    for n in lengths:
        if n <= 10:
            buckets["<=10"] += 1
        elif n <= 20:
            buckets["11-20"] += 1
        elif n <= 40:
            buckets["21-40"] += 1
        else:
            buckets["41+"] += 1
    return {
        "file": label,
        "characters_total": len(body),
        "han_characters": count_han(body),
        "paragraphs": len(paras),
        "dialogue_paragraphs": dialogue,
        "dialogue_paragraph_ratio": round(dialogue / len(paras), 3) if paras else 0.0,
        "sentences": len(sents),
        "avg_sentence_han": round(sum(lengths) / len(lengths), 1) if lengths else 0.0,
        "sentence_length_han": buckets,
        "question_marks": body.count("？") + body.count("?"),
        "exclamation_marks": body.count("！") + body.count("!"),
        "ellipsis_chars": body.count("…"),
        "em_dash_chars": body.count("—"),
    }


def main():
    parser = argparse.ArgumentParser(description="Mechanical text statistics for a draft/source file")
    parser.add_argument("--text", required=True, help="path to a UTF-8 text/markdown file")
    parser.add_argument("--json-out", help="write stats JSON here")
    args = parser.parse_args()
    text = Path(args.text).read_text(encoding="utf-8")
    stats = compute_stats(text, args.text)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
