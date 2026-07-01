---
title: Graphify Maintenance Loop
created: 2026-06-30
updated: 2026-06-30
type: concept
tags: [graph, workflow, note-taking]
sources: []
confidence: high
---

# Graphify Maintenance Loop

Graphify means parsing Obsidian-style double-bracket links into portable graph artifacts and reports.

The maintenance loop is:

1. Run `make graph`.
2. Inspect `docs/graph/graph.md`.
3. Fix broken links and orphan pages.
4. Run `make validate` before committing wiki changes.

## Related

- [[obsidian-llm-wiki-workflow]]
- [[github-repo-corpus]]
