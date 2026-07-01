# Wiki Schema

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
- ai
- llm
- agent
- memory
- note-taking
- software-engineering
- architecture
- tool
- project
- research
- paper
- company
- person
- open-source
- benchmark
- workflow
- comparison
- tutorial
- decision
- question
- github
- obsidian
- graph
- provenance

## Page Thresholds
- Create an entity page for each repository in the workshop corpus.
- Create concept pages only for recurring concepts or concepts explicitly listed in `data/repos.json`.
- Create comparison pages for cross-repo synthesis.
- Do not create pages for incidental mentions in READMEs.

## Update Policy
When a new source changes a claim, preserve provenance, update `updated`, and add a log entry.
