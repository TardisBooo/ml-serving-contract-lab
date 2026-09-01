# ML Serving Contract Lab

A small, reproducible serving lab for reasoning about inference APIs before
connecting a real model. It provides an OpenAI-shaped endpoint, streaming,
request limits, optional bearer authentication, redacted metrics, and a
benchmark harness.

The default engine is deterministic. It is deliberately **not** a claim about
model quality or GPU throughput. A real vLLM/TensorRT-LLM adapter can implement
the same contract later.

## Course home

Start with the [course homepage](docs/index.html) for the learning path,
serving boundary, and local run loop.

## Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app:app --reload --port 8010
```

```bash
curl http://127.0.0.1:8010/healthz
curl -X POST http://127.0.0.1:8010/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{"model":"fixture-1","messages":[{"role":"user","content":"Explain TTFT."}]}'
```

Streaming is enabled with `"stream": true`. Set `SERVING_API_KEY` to require
`Authorization: Bearer <key>`; no key is needed in the default local mode.

## What to measure

`benchmark.py` reports request latency, errors, and throughput. Run several
times and record the environment before comparing changes. TTFT, TPOT, GPU
utilization, and model quality are separate questions and should not be mixed
into one headline number.

## License

MIT. This lab is for engineering education and reproducible API experiments,
not a hosted inference service or investment/medical/legal advice.
