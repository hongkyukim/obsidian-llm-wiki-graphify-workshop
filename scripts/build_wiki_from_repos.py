#!/usr/bin/env python3
"""Build first-pass LLM Wiki pages from raw GitHub captures."""

from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path
from wiki_utils import append_log, ensure_dirs, frontmatter_block, read_json, slugify, strip_frontmatter, titleize, today

META_RE = re.compile(r"^- ([a-z_]+):\s*(.*)$", re.MULTILINE)


def raw_meta(text: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for m in META_RE.finditer(text)}


def page_link(slug: str, label: str | None = None) -> str:
    return f"[[{slug}|{label}]]" if label and label != slug else f"[[{slug}]]"


def build_repo_page(vault: Path, spec: dict) -> tuple[str, Path]:
    owner, repo = spec["owner"], spec["repo"]
    slug = slugify(f"{owner}-{repo}")
    raw_path = vault / "raw" / "github" / f"{slug}.md"
    body = strip_frontmatter(raw_path.read_text(encoding="utf-8"))
    meta = raw_meta(body)
    concept_links = [page_link(slugify(c), titleize(slugify(c))) for c in spec.get("concepts", [])]
    content = frontmatter_block(
        title=f"{owner}/{repo}",
        created=today(),
        updated=today(),
        type="entity",
        tags=["github", "open-source", "project"],
        sources=[f"raw/github/{slug}.md"],
        confidence="medium",
    ) + f"""# {owner}/{repo}

## What it is

{meta.get('description') or spec.get('why', 'A GitHub repository in the workshop corpus.')}

## Why it matters in this workshop

{spec.get('why', 'It provides concrete source material for LLM Wiki ingestion and graphification.')}

## Repository facts

| Field | Value |
|---|---|
| Language | {meta.get('language', '')} |
| Stars | {meta.get('stars', '')} |
| Forks | {meta.get('forks', '')} |
| Default branch | {meta.get('default_branch', '')} |
| License | {meta.get('license', '')} |
| URL | {meta.get('html_url', '')} |

## Concepts

{chr(10).join(f'- {link}' for link in concept_links) if concept_links else '- [[github-repo-corpus]]'}

## Curation notes

This page is an automated first pass from `raw/github/{slug}.md`. A human or agent should refine
claims, add backlinks, and split detailed topics into concept pages when they become reusable.

## Related

- [[github-repo-corpus]]
- [[obsidian-llm-wiki-workflow]]
"""
    out = vault / "entities" / f"{slug}.md"
    out.write_text(content, encoding="utf-8")
    return slug, out


def build_concept_page(vault: Path, concept: str, repo_slugs: list[str]) -> Path:
    slug = slugify(concept)
    title = titleize(slug)
    repo_links = [f"[[{repo_slug}]]" for repo_slug in sorted(repo_slugs)]
    content = frontmatter_block(
        title=title,
        created=today(),
        updated=today(),
        type="concept",
        tags=["concept", "workflow", "github"],
        sources=[] ,
        confidence="medium",
    ) + f"""# {title}

## Definition

`{concept}` is a recurring concept detected from the workshop repository corpus. This first-pass
page exists so Obsidian and graph exports can show how repositories connect through shared ideas.

## Repositories

{chr(10).join(f'- {link}' for link in repo_links)}

## How to curate this page

- Replace this generated definition with a precise explanation after reading the raw sources.
- Add provenance markers when claims come from specific raw captures.
- Add links to adjacent concepts when the graph suggests useful relationships.

## Related

- [[github-repo-corpus]]
- [[obsidian-llm-wiki-workflow]]
"""
    out = vault / "concepts" / f"{slug}.md"
    out.write_text(content, encoding="utf-8")
    return out


def write_comparison(vault: Path, specs: list[dict], repo_slugs: list[str]) -> Path:
    rows = []
    for spec, repo_slug in zip(specs, repo_slugs, strict=True):
        rows.append(
            f"| [[{repo_slug}]] | {spec.get('why', '')} | {', '.join(page_link(slugify(c), titleize(slugify(c))) for c in spec.get('concepts', []))} |"
        )
    content = frontmatter_block(
        title="GitHub Repo Corpus",
        created=today(),
        updated=today(),
        type="comparison",
        tags=["comparison", "github", "research"],
        sources=[f"raw/github/{s}.md" for s in repo_slugs],
        confidence="medium",
    ) + f"""# GitHub Repo Corpus

This comparison page shows how the workshop turns repositories into an LLM Wiki graph.

| Repository | Workshop role | Concepts |
|---|---|---|
{chr(10).join(rows)}

## Synthesis

The corpus deliberately mixes LLM systems, Obsidian tooling, and agent workflows. That creates a
small but meaningful graph where repositories are source-backed entities and reusable ideas become
concept pages.

## Related

- [[obsidian-llm-wiki-workflow]]
- [[graphify-maintenance-loop]]
"""
    out = vault / "comparisons" / "github-repo-corpus.md"
    out.write_text(content, encoding="utf-8")
    return out


def write_workflow_pages(vault: Path) -> list[Path]:
    workflow = frontmatter_block(
        title="Obsidian LLM Wiki Workflow",
        created=today(),
        updated=today(),
        type="concept",
        tags=["obsidian", "llm", "note-taking", "workflow"],
        sources=[] ,
        confidence="high",
    ) + """# Obsidian LLM Wiki Workflow

The workflow has three layers:

1. Capture immutable sources in `raw/`.
2. Synthesize durable pages in `entities/`, `concepts/`, `comparisons/`, and `queries/`.
3. Export and validate the graph so the vault remains navigable.

Obsidian is the human reading and editing surface. The LLM Wiki conventions are the operating
system for compounding knowledge. Graphify scripts are the maintenance loop.

## Related

- [[github-repo-corpus]]
- [[graphify-maintenance-loop]]
"""
    graph_loop = frontmatter_block(
        title="Graphify Maintenance Loop",
        created=today(),
        updated=today(),
        type="concept",
        tags=["graph", "workflow", "note-taking"],
        sources=[] ,
        confidence="high",
    ) + """# Graphify Maintenance Loop

Graphify means parsing Obsidian-style double-bracket links into portable graph artifacts and reports.

The maintenance loop is:

1. Run `make graph`.
2. Inspect `docs/graph/graph.md`.
3. Fix broken links and orphan pages.
4. Run `make validate` before committing wiki changes.

## Related

- [[obsidian-llm-wiki-workflow]]
- [[github-repo-corpus]]
"""
    paths = [vault / "concepts" / "obsidian-llm-wiki-workflow.md", vault / "concepts" / "graphify-maintenance-loop.md"]
    paths[0].write_text(workflow, encoding="utf-8")
    paths[1].write_text(graph_loop, encoding="utf-8")
    return paths


def write_index(vault: Path, entity_slugs: list[str], concept_slugs: list[str]) -> None:
    total = len(entity_slugs) + len(concept_slugs) + 1
    index = f"""# Wiki Index

> Content catalog. Every curated wiki page should be listed here.
> Last updated: {today()} | Total pages: {total}

## Entities
{chr(10).join(f'- [[{slug}]] — GitHub repository entity page.' for slug in sorted(entity_slugs))}

## Concepts
{chr(10).join(f'- [[{slug}]] — Workshop concept page.' for slug in sorted(concept_slugs))}

## Comparisons
- [[github-repo-corpus]] — Side-by-side view of the source repository corpus.

## Queries
"""
    (vault / "index.md").write_text(index, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repos", default="data/repos.json", type=Path)
    parser.add_argument("--vault", default="vault", type=Path)
    args = parser.parse_args()
    ensure_dirs(args.vault)
    specs = read_json(args.repos)

    concept_to_repos: dict[str, list[str]] = defaultdict(list)
    repo_slugs: list[str] = []
    written: list[Path] = []
    for spec in specs:
        slug, path = build_repo_page(args.vault, spec)
        repo_slugs.append(slug)
        written.append(path)
        for concept in spec.get("concepts", []):
            concept_to_repos[concept].append(slug)

    concept_slugs = [slugify(c) for c in concept_to_repos]
    for concept, slugs in sorted(concept_to_repos.items()):
        written.append(build_concept_page(args.vault, concept, slugs))
    written.append(write_comparison(args.vault, specs, repo_slugs))
    workflow_paths = write_workflow_pages(args.vault)
    written.extend(workflow_paths)
    concept_slugs.extend(["obsidian-llm-wiki-workflow", "graphify-maintenance-loop"])
    write_index(args.vault, repo_slugs, concept_slugs)
    append_log(args.vault, "update", "Built wiki pages from GitHub captures", [f"Wrote {p}" for p in written])
    print(f"Built {len(written)} curated wiki pages")


if __name__ == "__main__":
    main()
