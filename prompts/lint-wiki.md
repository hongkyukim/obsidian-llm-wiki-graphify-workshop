# Prompt: Lint the Wiki

Audit this LLM Wiki for:

- broken wikilinks
- orphan pages
- pages missing required frontmatter
- tags not defined in `SCHEMA.md`
- curated pages missing from `index.md`
- pages with single-source claims and no confidence field
- pages over 200 lines that should be split

Fix safe mechanical issues, then rerun `make graph validate`.
