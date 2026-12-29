"""Check that the published learning path is explained, runnable, and output-free."""

import ast
import unittest
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]


class NotebookTests(unittest.TestCase):
    def test_all_four_notebooks_have_explained_valid_code_cells(self):
        paths = sorted(ROOT.glob('[0-9][0-9]_*.ipynb'))
        self.assertEqual(len(paths), 4)
        for path in paths:
            with self.subTest(notebook=path.name):
                notebook = nbformat.read(path, as_version=4)
                nbformat.validate(notebook)
                for index, cell in enumerate(notebook.cells):
                    if cell.cell_type != 'code':
                        continue
                    self.assertTrue(cell.source.strip())
                    self.assertGreater(index, 0)
                    explanation = notebook.cells[index - 1]
                    self.assertEqual(explanation.cell_type, 'markdown')
                    self.assertGreater(len(explanation.source), 400)
                    self.assertFalse(cell.outputs, 'Clear saved model output before committing')
                    self.assertIsNone(cell.execution_count)
                    self.assertNotIn('___', cell.source)
                    compile(cell.source, str(path), 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)


if __name__ == '__main__':
    unittest.main()
