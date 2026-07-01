# Obsidian LLM Wiki Graphify Workshop

A local-first, GitHub-ready workshop for learning the workflow from the session
"Obsidian LLM Wiki Graphify Workflow" (`20260630_132925_38d278`): use Obsidian
as the human note-taking surface, an LLM Wiki as the durable markdown knowledge
architecture, and graphification scripts to export and validate the wikilink graph.

The default path needs only Python 3.11+ and public GitHub access. Graphviz is
optional; without it the workshop still writes DOT and Markdown graph artifacts.

## What attendees build

By the end, attendees have a real Obsidian-compatible vault that contains:

- `SCHEMA.md`, `index.md`, and `log.md` for LLM Wiki discipline.
- Immutable raw GitHub repo captures under `vault/raw/github/`.
- Curated entity, concept, and comparison pages with Obsidian `[[wikilinks]]`.
- Reproducible graph artifacts under `docs/graph/`.
- Validation checks for frontmatter, index coverage, broken links, and graph output.

## Quick start

```bash
python3 --version
make demo
```

Then open the generated vault in Obsidian:

```bash
open -a Obsidian vault
```

Useful workshop commands:

```bash
make init       # create an empty Obsidian/LLM Wiki vault
make fetch      # capture GitHub repository metadata + READMEs as raw sources
make build      # generate first-pass wiki pages from raw captures
make graph      # export Obsidian wikilinks to DOT/Markdown/SVG-if-available
make validate   # check wiki health and graph artifacts
make test       # py_compile + unit tests + full demo
make clean      # remove generated vault and graph artifacts
```

Optional: use a GitHub token for higher rate limits while keeping credentials out
of the repo:

```bash
GITHUB_TOKEN=ghp_xxx make demo
```

## Workshop timing

### 60-minute version

1. 0-10 min: LLM Wiki vs RAG mental model.
2. 10-20 min: initialize a vault and inspect `SCHEMA.md`, `index.md`, `log.md`.
3. 20-35 min: fetch GitHub repositories as immutable raw sources.
4. 35-45 min: build curated pages and inspect backlinks in Obsidian.
5. 45-55 min: graphify the vault and fix one missing relationship.
6. 55-60 min: maintenance loop and prompts for future ingestion.

### Half-day version

Add deeper exercises on provenance, confidence fields, human curation, graph
maintenance, CI validation, and publishing a team-readable wiki.

## Repository map

```text
.
├── data/repos.json                 # default GitHub corpus
├── docs/graph/                     # generated graph artifacts
├── labs/                           # instructor/attendee labs
├── prompts/                        # prompts for agent-assisted curation
├── scripts/                        # workshop automation
├── tests/                          # stdlib unit tests for core graph behavior
└── vault/                          # generated Obsidian-compatible LLM Wiki
```

## Learning objectives

- Understand why an LLM Wiki compiles knowledge once instead of rediscovering it per query.
- Treat GitHub repositories as source material with provenance and immutable raw captures.
- Generate first-pass pages that still require human/agent curation rather than pretending to be final truth.
- Use Obsidian wikilinks as the source of a portable knowledge graph.
- Validate wiki hygiene so note-taking compounds instead of decaying into disconnected files.

## No-secret policy

Do not commit `.env`, GitHub tokens, private vault notes, API keys, or credentialed
exports. The workshop works unauthenticated against public repositories by default.
