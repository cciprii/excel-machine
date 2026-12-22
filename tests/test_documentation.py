"""Keep function documentation complete as the computer grows."""

import ast
from pathlib import Path
import unittest


class DocumentationTest(unittest.TestCase):
    def test_function_docstrings(self):
        """Check production code, command-line tools, nested functions and tests."""
        root = Path(__file__).resolve().parents[1]
        sources = [*root.glob("*.py"), *root.glob("machine/**/*.py"), *root.glob("tests/**/*.py")]
        missing = []
        for source in sources:
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not ast.get_docstring(node):
                    missing.append(f"{source.relative_to(root)}:{node.lineno} {node.name}")
        self.assertEqual(missing, [])
