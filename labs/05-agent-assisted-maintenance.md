# Lab 05: Agent-Assisted Maintenance

Goal: use prompts to keep the wiki from decaying.

1. Choose one generated page that feels shallow.
2. Use `prompts/ingest-github-repo.md` to ask an agent for a better first pass.
3. Use `prompts/query-wiki.md` to synthesize across two pages.
4. Use `prompts/lint-wiki.md` before committing changes.
5. Commit only after `make validate` passes.

Discussion: where should the agent be strict, and where should the human curate judgment?
