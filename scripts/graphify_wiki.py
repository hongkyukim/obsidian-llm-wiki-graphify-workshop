#!/usr/bin/env python3
"""Export Obsidian wikilinks from the workshop vault to graph artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path
from wiki_utils import append_log, build_graph, maybe_render_svg


def write_dot(graph, out: Path) -> Path:
    path = out / "graph.dot"
    lines = ["digraph Wiki {", "  rankdir=LR;", "  node [shape=box, style=rounded];"]
    for node in sorted(graph.nodes):
        lines.append(f'  "{node}";')
    for src, dst in sorted(graph.edges):
        lines.append(f'  "{src}" -> "{dst}";')
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_markdown(graph, out: Path) -> Path:
    path = out / "graph.md"
    adjacency = {node: [] for node in graph.nodes}
    for src, dst in graph.edges:
        adjacency[src].append(dst)
    lines = ["# Wiki Graph", "", f"Nodes: {len(graph.nodes)}", f"Edges: {len(graph.edges)}", "", "## Adjacency"]
    for node in sorted(adjacency):
        targets = ", ".join(f"[[{target}]]" for target in sorted(adjacency[node])) or "(no outgoing links)"
        lines.append(f"- [[{node}]] -> {targets}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_reports(graph, out: Path) -> tuple[Path, Path]:
    broken = out / "broken-links.md"
    orphan = out / "orphans.md"
    broken_lines = ["# Broken Links", ""]
    broken_lines.extend(f"- [[{src}]] -> missing `[[{dst}]]`" for src, dst in sorted(graph.broken))
    if len(broken_lines) == 2:
        broken_lines.append("No broken links found.")
    orphan_lines = ["# Orphan Pages", ""]
    orphan_lines.extend(f"- [[{node}]]" for node in sorted(graph.orphans))
    if len(orphan_lines) == 2:
        orphan_lines.append("No orphan pages found.")
    broken.write_text("\n".join(broken_lines) + "\n", encoding="utf-8")
    orphan.write_text("\n".join(orphan_lines) + "\n", encoding="utf-8")
    return broken, orphan


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default="vault", type=Path)
    parser.add_argument("--out", default="docs/graph", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    graph = build_graph(args.vault)
    dot = write_dot(graph, args.out)
    md = write_markdown(graph, args.out)
    broken, orphan = write_reports(graph, args.out)
    svg_written = maybe_render_svg(dot, args.out / "graph.svg")
    append_log(
        args.vault,
        "graphify",
        "Exported wikilink graph",
        [
            f"Nodes: {len(graph.nodes)}",
            f"Edges: {len(graph.edges)}",
            f"Broken links: {len(graph.broken)}",
            f"Orphans: {len(graph.orphans)}",
            f"DOT: {dot}",
            f"Markdown: {md}",
            "SVG: docs/graph/graph.svg" if svg_written else "SVG skipped: Graphviz `dot` not found",
            f"Reports: {broken}, {orphan}",
        ],
    )
    print(f"Graphified {len(graph.nodes)} pages with {len(graph.edges)} edges")
    print(f"Broken links: {len(graph.broken)}")
    print(f"Orphans: {len(graph.orphans)}")
    print(f"Wrote {dot} and {md}")
    if svg_written:
        print(f"Wrote {args.out / 'graph.svg'}")
    else:
        print("Graphviz not found; skipped SVG export")


if __name__ == "__main__":
    main()
