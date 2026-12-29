# Contributing

Start with the README setup, then run:

```bash
uv run --locked python -m unittest discover -s tests -v
```

For changes affecting model calls, run the four notebooks with `scripts/verify_notebooks.py` as well. Describe the model, environment, and observed outcomes in the pull request. Model-free CI cannot validate generated behavior.

Keep explanations immediately before code cells. Use the fictional Harborlight Demo Store scenario and dummy code for examples. Strip notebook outputs and execution counts before committing; leave runtime reports, local environments, model weights, and credentials out of Git.

Prefer focused pull requests that explain the problem, the change, and how it was verified. Manage dependencies with `uv add <package>` and `uv remove <package>`. Commit both `pyproject.toml` and `uv.lock` after changes. Use `uv lock --upgrade-package <package>` for a deliberate dependency update, rerun the tests, and review the lockfile diff.
