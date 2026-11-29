import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tools.code_summarizer import code_summarizer_tool
from tools.diagram_generator import diagram_generator_tool
from tools.readme_composer import readme_composer_tool
from tools.deploy_trigger import deploy_trigger_tool

class TestTools(unittest.TestCase):

    def test_summarizer_returns_string(self):
        result = code_summarizer_tool("main.py", "print('Hello World')")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 5)

    def test_diagram_returns_mermaid(self):
        result = diagram_generator_tool([
            {"filename": "main.py", "language": "Python", "summary": "Entry point"},
            {"filename": "utils.py", "language": "Python", "summary": "Helpers"}
        ])
        self.assertIsInstance(result, str)
        self.assertIn("mermaid", result.lower())

    def test_readme_composer_returns_markdown(self):
        result = readme_composer_tool(
            {"name": "Test", "description": "Test", "language": "Python", "stars": 0, "forks": 0},
            [{"filename": "main.py", "language": "Python"}],
            "```mermaid\ngraph TD\nA --> B\n```"
        )
        self.assertIsInstance(result, str)
        self.assertIn("# Test", result)

    def test_deploy_trigger_simulation(self):
        result = deploy_trigger_tool("user", "repo")
        self.assertEqual(result["status"], "simulated")

if __name__ == "__main__":
    unittest.main()