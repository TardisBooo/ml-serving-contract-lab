from __future__ import annotations

import json
import os
import time
from collections.abc import Iterator
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field


class Message(BaseModel):
    role: str = Field(pattern=r"^(system|user|assistant|tool)$")
    content: str = Field(min_length=1, max_length=8_000)


class ChatRequest(BaseModel):
    model: str = Field(default="fixture-1", min_length=1, max_length=80)
    messages: list[Message] = Field(min_length=1, max_length=32)
    stream: bool = False
    max_tokens: int = Field(default=128, ge=1, le=512)


app = FastAPI(title="ML Serving Contract Lab", version="0.1.0")
request_count = 0
error_count = 0


def check_auth(authorization: str | None) -> None:
    expected = os.getenv("SERVING_API_KEY", "").strip()
    if expected and authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="invalid bearer token")


def response_text(request: ChatRequest) -> str:
    prompt = request.messages[-1].content.strip().replace("\n", " ")
    return f"[fixture] Received: {prompt[:240]}"


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "engine": "deterministic-fixture"}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics() -> str:
    return f"serving_requests_total {request_count}\nserving_errors_total {error_count}\n"


@app.post("/v1/chat/completions")
def chat_completions(
    request: ChatRequest,
    authorization: str | None = Header(default=None),
) -> Any:
    global request_count, error_count
    try:
        check_auth(authorization)
        request_count += 1
        text = response_text(request)
    except HTTPException:
        error_count += 1
        raise

    if request.stream:
        def chunks() -> Iterator[str]:
            for token in text.split(" "):
                body = {
                    "id": "chatcmpl_fixture",
                    "object": "chat.completion.chunk",
                    "model": request.model,
                    "choices": [{"index": 0, "delta": {"content": token + " "}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(body)}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(chunks(), media_type="text/event-stream")

    return {
        "id": "chatcmpl_fixture",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": request.model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": len(request.messages), "completion_tokens": len(text.split()), "total_tokens": len(text.split()) + len(request.messages)},
    }
