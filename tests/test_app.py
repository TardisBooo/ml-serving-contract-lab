from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def payload(stream: bool = False) -> dict[str, object]:
    return {"model": "fixture-1", "messages": [{"role": "user", "content": "Explain TTFT."}], "stream": stream}


def test_health_and_metrics_are_redacted() -> None:
    assert client.get("/healthz").json() == {"status": "ok", "engine": "deterministic-fixture"}
    assert "serving_requests_total" in client.get("/metrics").text
    assert "password" not in client.get("/metrics").text.lower()


def test_openai_shaped_non_stream_response() -> None:
    response = client.post("/v1/chat/completions", json=payload())
    assert response.status_code == 200
    body = response.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"]["role"] == "assistant"


def test_stream_response_ends_with_done_marker() -> None:
    response = client.post("/v1/chat/completions", json=payload(stream=True))
    assert response.status_code == 200
    assert "data: [DONE]" in response.text


def test_optional_authentication(monkeypatch) -> None:
    monkeypatch.setenv("SERVING_API_KEY", "test-key")
    assert client.post("/v1/chat/completions", json=payload()).status_code == 401
    assert client.post("/v1/chat/completions", json=payload(), headers={"Authorization": "Bearer test-key"}).status_code == 200
    monkeypatch.delenv("SERVING_API_KEY")
