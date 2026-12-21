#!/usr/bin/env python3
"""Split a Markdown/text corpus into chapter files and a chapters.json map.

Usage:
  python scripts/split_corpus.py --source source.md --out-dir split/

Uses markdown headings (default level 2: "## 第一章 ...") as chapter dividers.
Writes:
  out-dir/chapters.json   ({chNN: {title, headings}})
  out-dir/chapters/chNN.md
  out-dir/corpus_stats.json (per-chapter + total mechanical stats)
"""
import argparse
import json
import re
import sys
from pathlib import Path

import text_stats


def main():
    parser = argparse.ArgumentParser(description="Split a source text by Markdown headings")
    parser.add_argument("--source", required=True, help="UTF-8 Markdown/text source")
    parser.add_argument("--out-dir", required=True, help="output directory")
    parser.add_argument("--heading-level", type=int, default=2, choices=range(1, 7), help="heading level for chapters (default 2)")
    parser.add_argument("--prefix", default="ch", help="anchor prefix (default ch)")
    args = parser.parse_args()

    source_path = Path(args.source)
    text = source_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    pat = re.compile(r"^(#{1,%d})\s+(.+?)\s*#*\s*$" % args.heading_level)
    starts = []
    for i, ln in enumerate(lines):
        m = re.match(r"^(#{1,%d})\s+(.+?)\s*#*\s*$" % args.heading_level, ln)
        if m and len(m.group(1)) == args.heading_level:
            starts.append((i, m.group(2).strip(), ln.strip()))
    if not starts:
        print(
            "No headings at level %d found. Try --heading-level with another level; "
            "only Markdown headings are supported." % args.heading_level,
            file=sys.stderr,
        )
        return 2

    out_dir = Path(args.out_dir)
    chapters_dir = out_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    chapters = {}
    per_stats = {}
    for n, (start, title, heading) in enumerate(starts, 1):
        end = starts[n][0] if n < len(starts) else len(lines)
        body = "\n".join(lines[start + 1 : end]).strip()
        anchor = "%s%02d" % (args.prefix, n)
        chapter_text = heading + "\n\n" + body + ("\n" if body else "")
        (chapters_dir / (anchor + ".md")).write_text(chapter_text, encoding="utf-8", newline="\n")
        chapters[anchor] = {"title": title, "headings": heading}
        per_stats[anchor] = text_stats.compute_stats(chapter_text, f"chapters/{anchor}.md")

    (out_dir / "chapters.json").write_text(
        json.dumps(chapters, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    corpus = {
        "source": str(source_path),
        "heading_level": args.heading_level,
        "chapters": per_stats,
        "total": text_stats.compute_stats(text, str(source_path)),
    }
    (out_dir / "corpus_stats.json").write_text(
        json.dumps(corpus, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote %d chapters to %s" % (len(chapters), out_dir))
    print("chapters.json, chapters/*.md, corpus_stats.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
