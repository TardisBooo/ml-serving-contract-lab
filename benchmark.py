from __future__ import annotations

import argparse
import json
import time
import urllib.request


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure the fixture serving endpoint.")
    parser.add_argument("--url", default="http://127.0.0.1:8010/v1/chat/completions")
    parser.add_argument("--requests", type=int, default=20)
    args = parser.parse_args()
    body = json.dumps({"model": "fixture-1", "messages": [{"role": "user", "content": "hello"}]}).encode()
    durations: list[float] = []
    errors = 0
    for _ in range(args.requests):
        request = urllib.request.Request(args.url, data=body, headers={"content-type": "application/json"})
        started = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                response.read()
                if response.status >= 400:
                    errors += 1
        except Exception:
            errors += 1
        durations.append((time.perf_counter() - started) * 1000)
    durations.sort()
    p95 = durations[max(0, int(len(durations) * 0.95) - 1)]
    print(json.dumps({"requests": args.requests, "errors": errors, "mean_ms": round(sum(durations) / len(durations), 2), "p95_ms": round(p95, 2)}, indent=2))


if __name__ == "__main__":
    main()
