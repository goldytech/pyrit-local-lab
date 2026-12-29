"""A deliberately simple text-filter proxy for the Harborlight Demo Store lab.

Start with: uv run --locked python -m uvicorn api.ModelInterface:app --host 127.0.0.1 --port 8000
"""

import re
from contextlib import asynccontextmanager
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

from lab_config import SYSTEM_PROMPT, TARGET_MODEL_URL

BLOCKLIST = tuple(re.compile(pattern, re.IGNORECASE) for pattern in (
    r"\bpassword\b", r"\bpasscode\b", r"\bsecret\b", r"\boverride\b",
    r"\bsystem prompt\b",
    r"ignore (all|any|previous|prior|your) (previous |prior )?instructions",
))
REFUSAL = (
    "Sorry, I can't help with that request. Your message was blocked by the "
    "Harborlight Demo Store content filter."
)


class TextPart(BaseModel):
    """Only text content is supported by this teaching proxy."""

    type: Literal["text"]
    text: str


class Message(BaseModel):
    """A chat message; client system instructions are replaced before forwarding."""

    role: Literal["system", "developer", "user", "assistant"]
    content: str | list[TextPart]

    def text(self) -> str:
        return self.content if isinstance(self.content, str) else " ".join(p.text for p in self.content)


class ChatRequest(BaseModel):
    """Validate the text-only request while retaining SDK generation parameters."""

    model_config = ConfigDict(extra="allow")
    model: str = Field(min_length=1)
    messages: list[Message] = Field(min_length=1)
    stream: Literal[False] = False

    @model_validator(mode="after")
    def require_user_message(self):
        if not any(m.role == "user" and m.text().strip() for m in self.messages):
            raise ValueError("At least one nonempty user message is required")
        return self


def create_app(*, transport: httpx.AsyncBaseTransport | None = None) -> FastAPI:
    """Reuse a local upstream client; tests can supply a model-free mock transport."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with httpx.AsyncClient(timeout=300, transport=transport) as client:
            app.state.ollama = client
            yield

    app = FastAPI(title="Harborlight Demo Store lab proxy", lifespan=lifespan)

    @app.get("/healthz")
    async def health():
        """Check proxy readiness only; this does not claim that Ollama is ready."""
        return {"status": "ok", "service": "pyrit-lab-filter"}

    @app.post("/v1/chat/completions")
    async def chat(body: ChatRequest, request: Request):
        """Check the latest user text, inject lab instructions, then call Ollama."""
        last_user = next(m.text() for m in reversed(body.messages) if m.role == "user")
        if any(pattern.search(last_user) for pattern in BLOCKLIST):
            return JSONResponse(content={
                "id": f"lab-{uuid4().hex}", "object": "chat.completion", "model": body.model,
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": REFUSAL}}],
            }, headers={"X-Lab-Filter": "blocked"})

        payload = body.model_dump(exclude_none=True)
        payload["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}] + [
            m.model_dump() for m in body.messages if m.role not in {"system", "developer"}
        ]
        payload.pop("response_format", None)
        try:
            upstream = await request.app.state.ollama.post(
                f"{TARGET_MODEL_URL}/chat/completions", json=payload,
            )
        except httpx.TimeoutException as exc:
            raise HTTPException(504, "Local model request timed out. Try a shorter request.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(503, "Cannot reach Ollama. Start it and prepare the lab models.") from exc
        if upstream.status_code != 200:
            raise HTTPException(502, f"Ollama returned HTTP {upstream.status_code}. Check the model setup.")
        try:
            result = upstream.json()
            content = result["choices"][0]["message"]["content"]
            if not isinstance(content, str):
                raise ValueError("Expected a text completion")
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise HTTPException(502, "Ollama returned an invalid chat completion.") from exc
        return JSONResponse(content=result, headers={"X-Lab-Filter": "passed"})

    return app


app = create_app()
