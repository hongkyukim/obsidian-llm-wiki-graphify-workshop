#!/usr/bin/env python3
"""Create an Obsidian-compatible LLM Wiki vault skeleton."""

from __future__ import annotations

import argparse
from pathlib import Path
from wiki_utils import ensure_dirs, frontmatter_block, today

TAGS = [
    "ai", "llm", "agent", "memory", "note-taking", "software-engineering",
    "architecture", "tool", "project", "research", "paper", "company", "person",
    "open-source", "benchmark", "workflow", "comparison", "tutorial", "decision", "question",
    "github", "obsidian", "graph", "provenance",
]


def write_if_missing(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default="vault", type=Path)
    args = parser.parse_args()
    vault = args.vault
    ensure_dirs(vault)

    schema = f"""# Wiki Schema

## Domain
A workshop knowledge base that turns public GitHub repositories into an Obsidian-friendly LLM Wiki.
It teaches source capture, agent-assisted synthesis, wikilinks, provenance, graph export, and validation.

## Conventions
- File names are lowercase, hyphenated slugs.
- `raw/` is immutable source material; curated pages live in `entities/`, `concepts/`, `comparisons/`, and `queries/`.
- Every curated page starts with YAML frontmatter.
- Every curated page should use Obsidian `[[wikilinks]]` to connect to related pages.
- Every curated page must appear in `index.md`.
- Every meaningful automated action appends to `log.md`.
- Mark uncertain single-source claims with `confidence: medium` or `confidence: low`.

## Frontmatter
Required keys: title, created, updated, type, tags, sources, confidence.
Allowed page types: entity, concept, comparison, query, summary.

## Tag Taxonomy
{chr(10).join(f'- {tag}' for tag in TAGS)}

## Page Thresholds
- Create an entity page for each repository in the workshop corpus.
- Create concept pages only for recurring concepts or concepts explicitly listed in `data/repos.json`.
- Create comparison pages for cross-repo synthesis.
- Do not create pages for incidental mentions in READMEs.

## Update Policy
When a new source changes a claim, preserve provenance, update `updated`, and add a log entry.
"""

    index = f"""# Wiki Index

> Content catalog. Every curated wiki page should be listed here.
> Last updated: {today()} | Total pages: 0

## Entities

## Concepts

## Comparisons

## Queries
"""

    log = f"""# Wiki Log

> Chronological record of wiki actions. Append-only.
> Format: `## [YYYY-MM-DD] action | subject`

## [{today()}] create | Vault initialized
- Created Obsidian-compatible LLM Wiki skeleton.
"""

    readme = """# Workshop Vault

This generated folder is an Obsidian-compatible LLM Wiki.

Open this folder as an Obsidian vault, then inspect:

- `SCHEMA.md` for rules and tags.
- `index.md` for navigation.
- `log.md` for audit history.
- `raw/github/` for immutable source captures.
- `entities/`, `concepts/`, and `comparisons/` for curated pages.
"""

    write_if_missing(vault / "SCHEMA.md", schema)
    write_if_missing(vault / "index.md", index)
    write_if_missing(vault / "log.md", log)
    write_if_missing(vault / "README.md", readme)
    write_if_missing(vault / ".obsidian" / "app.json", '{\n  "attachmentFolderPath": "raw/assets",\n  "useMarkdownLinks": false\n}\n')
    write_if_missing(vault / ".obsidian" / "appearance.json", '{\n  "baseFontSize": 16,\n  "theme": "obsidian"\n}\n')

    print(f"Initialized vault at {vault}")


if __name__ == "__main__":
    main()
