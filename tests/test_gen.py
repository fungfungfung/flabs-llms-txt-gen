import tempfile, unittest
from pathlib import Path
from flabs_llms_txt_gen import generate_from_docs_dir

class TestLlmsGenCli(unittest.TestCase):
    def test_docs_dir(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "getting-started.md").write_text("# Getting Started\nHello docs", encoding="utf-8")
            (p / "api.md").write_text("# API Reference\nEndpoints", encoding="utf-8")
            out = generate_from_docs_dir(td, "https://docs.demo.io", title="Demo Docs")
            self.assertIn("# Demo Docs", out)
            self.assertIn("[Getting Started](https://docs.demo.io/getting-started)", out)
            self.assertIn("[API Reference](https://docs.demo.io/api)", out)

if __name__ == "__main__":
    unittest.main()
