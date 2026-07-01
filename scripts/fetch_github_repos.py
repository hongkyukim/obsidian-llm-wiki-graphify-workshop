#!/usr/bin/env python3
"""Capture GitHub repository metadata and READMEs as immutable raw wiki sources."""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from wiki_utils import append_log, ensure_dirs, frontmatter_block, read_json, sha256_text, slugify, today

API = "https://api.github.com"


def request_json(url: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "obsidian-llm-wiki-graphify-workshop",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        # Some macOS python.org builds do not have their certificate bundle installed.
        # Keep the workshop dependency-free by falling back to the system `curl`, which
        # uses the OS trust store. CI and most Linux installs continue down urllib.
        if "CERTIFICATE_VERIFY_FAILED" not in str(exc):
            raise
        curl_cmd = ["curl", "--fail", "--silent", "--show-error", "--location"]
        for key, value in headers.items():
            curl_cmd.extend(["-H", f"{key}: {value}"])
        curl_cmd.append(url)
        completed = subprocess.run(curl_cmd, check=True, text=True, capture_output=True)
        return json.loads(completed.stdout)


def fetch_readme(owner: str, repo: str) -> str:
    try:
        data = request_json(f"{API}/repos/{owner}/{repo}/readme")
    except urllib.error.HTTPError as exc:
        return f"README unavailable from GitHub API: HTTP {exc.code}\n"
    content = data.get("content", "")
    encoding = data.get("encoding")
    if encoding == "base64":
        return base64.b64decode(content).decode("utf-8", errors="replace")
    return content


def capture_repo(spec: dict, vault: Path) -> Path:
    owner, repo = spec["owner"], spec["repo"]
    meta = request_json(f"{API}/repos/{owner}/{repo}")
    readme = fetch_readme(owner, repo)
    slug = slugify(f"{owner}-{repo}")
    source_url = meta.get("html_url", f"https://github.com/{owner}/{repo}")
    body = f"""# {owner}/{repo}

## Workshop rationale
{spec.get('why', 'Source repository for workshop ingestion.')}

## GitHub metadata
- full_name: {meta.get('full_name')}
- description: {meta.get('description') or ''}
- default_branch: {meta.get('default_branch')}
- language: {meta.get('language') or ''}
- stars: {meta.get('stargazers_count')}
- forks: {meta.get('forks_count')}
- open_issues: {meta.get('open_issues_count')}
- license: {(meta.get('license') or {}).get('spdx_id', '')}
- pushed_at: {meta.get('pushed_at')}
- html_url: {source_url}
- topics: {', '.join(meta.get('topics') or [])}
- workshop_concepts: {', '.join(spec.get('concepts', []))}

## README

{readme}
"""
    fm = frontmatter_block(
        source_url=source_url,
        ingested=today(),
        sha256=sha256_text(body),
        repo=f"{owner}/{repo}",
        kind="github-repo-capture",
    )
    out = vault / "raw" / "github" / f"{slug}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(fm + body, encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repos", default="data/repos.json", type=Path)
    parser.add_argument("--vault", default="vault", type=Path)
    args = parser.parse_args()
    ensure_dirs(args.vault)
    specs = read_json(args.repos)
    written = []
    for spec in specs:
        try:
            path = capture_repo(spec, args.vault)
            written.append(path)
            print(f"Captured {spec['owner']}/{spec['repo']} -> {path}")
        except Exception as exc:  # keep workshop progress explicit
            print(f"ERROR capturing {spec.get('owner')}/{spec.get('repo')}: {exc}", file=sys.stderr)
            raise
    append_log(args.vault, "ingest", "GitHub repository corpus", [f"Captured {p}" for p in written])
    print(f"Captured {len(written)} GitHub repositories")


if __name__ == "__main__":
    main()
