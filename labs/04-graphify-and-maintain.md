# Lab 04: Graphify and Maintain

Goal: export and validate the Obsidian wikilink graph.

1. Run `make graph`.
2. Open `docs/graph/graph.md` and inspect adjacency.
3. Open `docs/graph/broken-links.md` and `docs/graph/orphans.md`.
4. Run `make validate`.
5. Create a deliberate broken link in one concept page, rerun validation, then fix it.

Extension: install Graphviz (`brew install graphviz`) and rerun `make graph` to generate SVG.
