#!/bin/bash
# Create the tested environment and register its notebook kernel.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v uv >/dev/null 2>&1; then
  echo "Install uv first: https://docs.astral.sh/uv/getting-started/installation/"
  exit 1
fi
if [[ ! -x .venv-pyrit/bin/python ]]; then
  uv venv --python 3.12 .venv-pyrit
fi
.venv-pyrit/bin/python -c 'import sys; assert sys.version_info[:2] == (3, 12), "This lab expects Python 3.12; choose a fresh environment."'
uv pip install --python .venv-pyrit/bin/python -r requirements.lock
if ! .venv-pyrit/bin/python -c 'import pyodbc' 2>/dev/null; then
  echo "ODBC runtime missing. On macOS: brew install unixodbc"
  echo "On Debian/Ubuntu: sudo apt-get install unixodbc"
  exit 1
fi
.venv-pyrit/bin/python -m ipykernel install --user --name pyrit-local --display-name 'Python (PyRIT local)'
echo "Python setup complete. Next: ollama pull qwen2.5:7b"
echo "Then start the lab: ./scripts/start_lab.sh"
