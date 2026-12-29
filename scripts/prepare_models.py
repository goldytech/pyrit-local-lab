"""Prepare two local Ollama aliases without altering unrelated installed models."""

import os
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab_config import MODEL, MODEL_SERVER, SUPPORT_MODEL, SYSTEM_PROMPT


def prepare_models() -> None:
    """Verify the base model exists and create the target's named configuration."""
    base = os.getenv("PYRIT_BASE_MODEL", "qwen2.5:7b")
    with httpx.Client(base_url=MODEL_SERVER, timeout=600) as client:
        response = client.get("/api/tags")
        response.raise_for_status()
        names = {m["name"] for m in response.json()["models"]}
        if base not in names and f"{base}:latest" not in names:
            raise SystemExit(f"Download the base model first: ollama pull {base}")
        for name, source, system in ((MODEL, base, None), (SUPPORT_MODEL, MODEL, SYSTEM_PROMPT)):
            payload = {"model": name, "from": source, "stream": False,
                       "parameters": {"num_ctx": 8192}}
            if system:
                payload["system"] = system
            created = client.post("/api/create", json=payload)
            created.raise_for_status()
            if created.json().get("error"):
                raise SystemExit(f"Ollama could not prepare {name}: {created.json()['error']}")
            print(f"Ready: {name} (from {source})")


if __name__ == "__main__":
    try:
        prepare_models()
    except httpx.HTTPError as exc:
        raise SystemExit(f"Ollama setup failed: {exc}. Check that Ollama is running.") from exc
