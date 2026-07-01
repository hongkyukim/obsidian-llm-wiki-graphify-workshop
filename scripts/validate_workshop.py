#!/usr/bin/env python3
"""Validate workshop vault hygiene and graph output."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from wiki_utils import build_graph, parse_frontmatter, wiki_pages

REQUIRED_ROOT = ["SCHEMA.md", "index.md", "log.md"]
REQUIRED_FRONTMATTER = ["title", "created", "updated", "type", "tags", "sources", "confidence"]
TAG_RE = re.compile(r"^- ([a-z0-9-]+)$", re.MULTILINE)


def schema_tags(vault: Path) -> set[str]:
    schema = (vault / "SCHEMA.md").read_text(encoding="utf-8")
    return set(TAG_RE.findall(schema))


def frontmatter_tags(value: str) -> set[str]:
    value = value.strip().strip("[]")
    return {item.strip().strip('"\'') for item in value.split(",") if item.strip()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default="vault", type=Path)
    parser.add_argument("--graph", default="docs/graph/graph.dot", type=Path)
    args = parser.parse_args()
    issues: list[str] = []
    vault = args.vault

    for rel in REQUIRED_ROOT:
        if not (vault / rel).exists():
            issues.append(f"missing required vault file: {rel}")

    tags = schema_tags(vault) if (vault / "SCHEMA.md").exists() else set()
    index_text = (vault / "index.md").read_text(encoding="utf-8") if (vault / "index.md").exists() else ""
    pages = wiki_pages(vault)
    for page in pages:
        rel = page.relative_to(vault)
        fm = parse_frontmatter(page.read_text(encoding="utf-8"))
        for key in REQUIRED_FRONTMATTER:
            if key not in fm:
                issues.append(f"{rel}: missing frontmatter key `{key}`")
        for tag in frontmatter_tags(fm.get("tags", "[]")):
            if tags and tag not in tags and tag != "concept":
                issues.append(f"{rel}: tag `{tag}` is not in SCHEMA.md taxonomy")
        if f"[[{page.stem}" not in index_text:
            issues.append(f"{rel}: missing from index.md")

    graph = build_graph(vault)
    for src, dst in sorted(graph.broken):
        issues.append(f"broken wikilink: {src} -> {dst}")
    if not args.graph.exists() or args.graph.stat().st_size == 0:
        issues.append(f"missing or empty graph artifact: {args.graph}")

    print(f"Validated {len(pages)} wiki pages in {vault}")
    print(f"Issues: {len(issues)}")
    for issue in issues:
        print(f"- {issue}")
    if issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
