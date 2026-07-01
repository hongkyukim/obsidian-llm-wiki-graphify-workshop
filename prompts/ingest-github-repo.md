# Prompt: Ingest a GitHub Repo into the LLM Wiki

Orient yourself first by reading `vault/SCHEMA.md`, `vault/index.md`, and recent `vault/log.md`.
Then ingest `vault/raw/github/<repo>.md`:

- Identify the central entity and reusable concepts.
- Create or update pages only when they meet the page thresholds in `SCHEMA.md`.
- Preserve provenance with `sources:` frontmatter.
- Add Obsidian `[[wikilinks]]` to at least two relevant pages when meaningful.
- Update `vault/index.md` and append to `vault/log.md`.
- Run graphify and validation before reporting completion.
