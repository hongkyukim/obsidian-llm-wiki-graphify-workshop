import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from wiki_utils import build_graph, ensure_dirs, frontmatter_block, slugify


class GraphifyTests(unittest.TestCase):
    def test_slugify_normalizes_repo_names(self):
        self.assertEqual(slugify("NousResearch/hermes-agent"), "nousresearch-hermes-agent")
        self.assertEqual(slugify("karpathy/llm.c"), "karpathy-llm-c")

    def test_build_graph_finds_edges_and_broken_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            ensure_dirs(vault)
            (vault / "concepts" / "a.md").write_text(
                frontmatter_block(title="A", created="2026-01-01", updated="2026-01-01", type="concept", tags=["x"], sources=[], confidence="high")
                + "# A\n\nLinks to [[b]] and [[missing]].\n",
                encoding="utf-8",
            )
            (vault / "concepts" / "b.md").write_text(
                frontmatter_block(title="B", created="2026-01-01", updated="2026-01-01", type="concept", tags=["x"], sources=[], confidence="high")
                + "# B\n\nLinks to [[a]].\n",
                encoding="utf-8",
            )
            graph = build_graph(vault)
            self.assertIn(("a", "b"), graph.edges)
            self.assertIn(("b", "a"), graph.edges)
            self.assertIn(("a", "missing"), graph.broken)


if __name__ == "__main__":
    unittest.main()
