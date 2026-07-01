#!/usr/bin/env python3
"""Shared helpers for the Obsidian LLM Wiki Graphify workshop."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

WIKI_DIRS = ("entities", "concepts", "comparisons", "queries")
WIKILINK_RE = re.compile(r"(?<!!)\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def today() -> str:
    return date.today().isoformat()


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = value.replace("/", "-").replace(".", "-")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "untitled"


def titleize(slug: str) -> str:
    return " ".join(part.upper() if part in {"llm", "ai", "api"} else part.capitalize() for part in slug.split("-"))


def ensure_dirs(vault: Path) -> None:
    for rel in [
        "raw/github",
        "raw/assets",
        "entities",
        "concepts",
        "comparisons",
        "queries",
        "graph",
        ".obsidian",
    ]:
        (vault / rel).mkdir(parents=True, exist_ok=True)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def frontmatter_block(**items: object) -> str:
    lines = ["---"]
    for key, value in items.items():
        if isinstance(value, list):
            rendered = "[" + ", ".join(str(v) for v in value) + "]"
        elif isinstance(value, bool):
            rendered = "true" if value else "false"
        else:
            rendered = str(value)
        lines.append(f"{key}: {rendered}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    result: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        if not raw_line.strip() or ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        result[key.strip()] = value.strip()
    return result


def strip_frontmatter(text: str) -> str:
    return FRONTMATTER_RE.sub("", text, count=1)


def wikilinks(text: str) -> list[str]:
    return [slugify(match.group(1)) for match in WIKILINK_RE.finditer(text)]


def wiki_pages(vault: Path) -> list[Path]:
    pages: list[Path] = []
    for dirname in WIKI_DIRS:
        folder = vault / dirname
        if folder.exists():
            pages.extend(sorted(folder.glob("*.md")))
    return pages


def page_slug(path: Path) -> str:
    return path.stem


def append_log(vault: Path, action: str, subject: str, bullets: Iterable[str]) -> None:
    log = vault / "log.md"
    existing = log.read_text(encoding="utf-8") if log.exists() else "# Wiki Log\n\n"
    block = f"\n## [{today()}] {action} | {subject}\n" + "\n".join(f"- {b}" for b in bullets) + "\n"
    log.write_text(existing.rstrip() + "\n" + block, encoding="utf-8")


def maybe_render_svg(dot_path: Path, svg_path: Path) -> bool:
    dot = shutil.which("dot")
    if not dot:
        return False
    subprocess.run([dot, "-Tsvg", str(dot_path), "-o", str(svg_path)], check=True)
    return True


@dataclass(frozen=True)
class Graph:
    nodes: set[str]
    edges: set[tuple[str, str]]
    broken: set[tuple[str, str]]
    orphans: set[str]


def build_graph(vault: Path) -> Graph:
    pages = wiki_pages(vault)
    nodes = {page_slug(p) for p in pages}
    edges: set[tuple[str, str]] = set()
    broken: set[tuple[str, str]] = set()
    inbound = {node: 0 for node in nodes}
    for page in pages:
        src = page_slug(page)
        for target in wikilinks(page.read_text(encoding="utf-8")):
            if target in nodes:
                edges.add((src, target))
                inbound[target] += 1
            else:
                broken.add((src, target))
    orphans = {node for node, count in inbound.items() if count == 0 and len(nodes) > 1}
    return Graph(nodes=nodes, edges=edges, broken=broken, orphans=orphans)
