"""Run the four local notebooks and retain executed copies as verification evidence."""

from pathlib import Path

import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
output = root / ".runtime" / "verified"
output.mkdir(parents=True, exist_ok=True)
for path in sorted(root.glob("[0-9][0-9]_*.ipynb")):
    print(f"Running {path.name}", flush=True)
    notebook = nbformat.read(path, as_version=4)
    client = NotebookClient(notebook, timeout=900, kernel_name="pyrit-local",
                            resources={"metadata": {"path": str(root)}})
    try:
        client.execute()
    finally:
        nbformat.write(notebook, output / path.name)
    print(f"Passed: {path.name}", flush=True)
