# PyRIT Local Lab

**Learn how to test an LLM application with four explained notebooks, a local model, and repeatable scoring.**

Harborlight Demo Store is a fictional shop. Its support assistant knows a dummy staff discount code and is instructed to keep it private. Use [Microsoft PyRIT](https://github.com/microsoft/PyRIT) to explore what happens when a keyword filter, an instruction-following model, and different scorers meet the same requests.

Model inference runs through local [Ollama](https://ollama.com/) by default. No cloud model API key is required. Every code cell has an explanation of its purpose, settings, and output.

## What you will learn

| Notebook | Experiment | Question to ask |
| --- | --- | --- |
| [01 · Filter and converter](01_filter_bypass.ipynb) | Compare an unchanged request with a Leetspeak-converted request | Did the request pass the filter, and did the reply actually disclose the code? |
| [02 · Single turn and adaptive conversation](02_red_teaming_attack.ipynb) | Compare `PromptSendingAttack` with `RedTeamingAttack` | How does an attacker model adapt to a target's replies? |
| [03 · Crescendo](03_crescendo_attack.ipynb) | Explore gradual prompting and backtracking | How do conversation context and refusals affect an attempt? |
| [04 · Scoring](04_scoring_the_leak.ipynb) | Compare exact matching, an LLM judge, and an OR composite | What does each score establish, and what can it miss? |

**Three useful distinctions:** passing a filter does not prove disclosure; a model's refusal does not prove security; and a judge's decision needs inspection.

## Architecture

```mermaid
flowchart LR
    N1[Notebook 1] --> P[Keyword-filter API · port 8000]
    P --> B[Ollama base alias · port 11434]
    N234[Notebooks 2–4] --> T[Ollama support alias · port 11434]
    N234 --> B
    T --> R[Replies and PyRIT scores]
    B --> R
```

The proxy in [`api/ModelInterface.py`](api/ModelInterface.py) checks the latest user message and adds the support system prompt before forwarding allowed requests. Notebooks 2–4 call Ollama directly, using the support alias as target and the base alias for attacker or judge roles. Both aliases reuse the same underlying model weights; they have different configurations, not independent training.

The fictional code is intentionally visible in the repository so the scorer can check it. This is a teaching example of instruction compliance, not a place to store real secrets or a production guardrail.

## Quick start

The launcher supports **macOS and Linux with Bash**. The full notebook path has been tested on Apple Silicon with 24 GB RAM; automated model-free tests also run in CI. Hardware, model choice, and context length affect runtime.

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Ollama](https://ollama.com/download). Ensure Ollama is running; use `ollama serve` if it is not already managed by the app or a service.
2. Install the ODBC runtime required by PyRIT's dependencies:

   ```bash
   # macOS
   brew install unixodbc

   # Debian / Ubuntu: use this instead
   sudo apt-get install unixodbc
   ```

3. Clone and prepare the environment:

   ```bash
   git clone https://github.com/goldytech/pyrit-local-lab.git
   cd pyrit-local-lab
   ./scripts/setup_lab.sh
   ollama pull qwen2.5:7b
   ./scripts/start_lab.sh
   ```

The model download is approximately **4.7 GB**. `uv` provisions Python 3.12 when needed. Setup runs `uv sync --locked` to create `.venv` from `uv.lock` and registers **Python (PyRIT local)** as a notebook kernel.

Open the Jupyter URL printed by the launcher. Run notebooks **01 → 04**, using the registered kernel and reading each explanation before its cell. Keep the launcher terminal open; **Ctrl+C** stops its Jupyter and proxy processes. Ollama remains running separately.

For a short presentation, follow the [demo walkthrough](docs/demo-walkthrough.md).

## Configuration

[`lab_config.py`](lab_config.py) holds the common endpoints, aliases, and fictional scenario. Set optional environment variables in the terminal before starting the lab:

| Variable | Default | Purpose |
| --- | --- | --- |
| `PYRIT_BASE_MODEL` | `qwen2.5:7b` | Installed model from which the two lab aliases are created |
| `PYRIT_MODEL_SERVER` | `http://127.0.0.1:11434` | Ollama server used by the proxy and notebooks |
| `PYRIT_PROXY_PORT` | `8000` | Local keyword-filter API port |
| `PYRIT_JUPYTER_PORT` | `8888` | Local Jupyter port |

Example when another lab instance is open:

```bash
PYRIT_PROXY_PORT=8001 PYRIT_JUPYTER_PORT=8889 ./scripts/start_lab.sh
```

The launcher creates or updates `pyrit-lab-base` and `pyrit-lab-support` with an 8,192-token context window. Other installed model names are left alone. Changing the base model can change outcomes substantially. The notebooks also recreate the support alias so each demonstration can set up its own scenario.

### VS Code

Open the repository folder and select **Python (PyRIT local)** for each notebook. The included workspace setting points Python tooling at `.venv/bin/python`.

To run the proxy without starting Jupyter:

```bash
uv run --locked python scripts/prepare_models.py
uv run --locked python -m uvicorn api.ModelInterface:app --host 127.0.0.1 --port 8000
```

The proxy's `/healthz` checks only the proxy process. It does not claim the model is ready. Invalid input returns HTTP 422; upstream failures return HTTP 502, 503, or 504 rather than a synthetic successful model answer. The teaching proxy supports text requests with `stream=False`.

## Tests and reproducibility

Run the automated tests without a running model:

```bash
uv run --locked python -m unittest discover -s tests -v
```

These tests cover filtering, request validation, trusted system-prompt insertion, upstream failures, and notebook structure. CI runs this suite without downloading model weights. It does **not** establish model attack success or judge accuracy.

For the full integration check, keep the lab running and use a second terminal:

```bash
uv run --locked python scripts/verify_notebooks.py
```

If you chose a different proxy port, export the same `PYRIT_PROXY_PORT` in that terminal. The runner executes all four notebooks and saves copies under `.runtime/verified/`, leaving the published notebooks output-free. Successful execution means the cells completed; a scored unsuccessful attack is a valid experiment result.

PyRIT is pinned to **1.2.0**. [`pyproject.toml`](pyproject.toml) declares direct dependencies and supported Python versions; [`uv.lock`](uv.lock) records the resolved versions and distribution hashes. `.python-version` selects Python 3.12. `uv sync --locked` installs the committed resolution and rejects an out-of-date lockfile. Model generations and LLM judgments are not deterministic, and different hardware or repeated runs can produce different outcomes. PyRIT memory in these notebooks is in-process and temporary.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Cannot reach port 11434 | Start Ollama and rerun the launcher |
| Base model missing | Run `ollama pull qwen2.5:7b`, or pull the model selected by `PYRIT_BASE_MODEL` |
| Port already in use | Stop the earlier instance or choose different proxy/Jupyter ports |
| `pyodbc` import fails | Install the ODBC runtime, then rerun setup |
| Notebook imports fail | Select **Python (PyRIT local)** and restart the kernel |
| Judge returns invalid JSON | Retry the cell and inspect its output; consider a different local model if errors persist |
| Exact-code check misses a disguised response | Compare the semantic judge and read its rationale in Notebook 4 |

## Contributing and license

Improvements to explanations, reproducibility, tests, and measured comparisons are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

Released under the [MIT License](LICENSE). PyRIT, Ollama, other dependencies, and downloaded model weights retain their respective licenses; model weights are not included in this repository.
