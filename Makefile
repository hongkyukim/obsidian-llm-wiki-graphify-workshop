PYTHON ?= python3
VAULT ?= vault
GRAPH_OUT ?= docs/graph
REPOS ?= data/repos.json

.PHONY: init fetch build graph validate demo test clean

init:
	$(PYTHON) scripts/init_vault.py --vault $(VAULT)

fetch:
	$(PYTHON) scripts/fetch_github_repos.py --repos $(REPOS) --vault $(VAULT)

build:
	$(PYTHON) scripts/build_wiki_from_repos.py --repos $(REPOS) --vault $(VAULT)

graph:
	$(PYTHON) scripts/graphify_wiki.py --vault $(VAULT) --out $(GRAPH_OUT)

validate:
	$(PYTHON) scripts/validate_workshop.py --vault $(VAULT) --graph $(GRAPH_OUT)/graph.dot

demo: init fetch build graph validate

test:
	$(PYTHON) -m py_compile scripts/*.py
	$(PYTHON) -m unittest discover -s tests -v
	$(MAKE) clean
	$(MAKE) demo

clean:
	rm -rf $(VAULT) $(GRAPH_OUT)
