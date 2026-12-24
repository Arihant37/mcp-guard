"""Small client for an OpenAI-compatible endpoint that respects a low rate limit."""
import os
import time

import httpx2

BASE_URL = os.environ.get("LLM_BASE_URL", "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1")
MODEL = os.environ.get("LLM_MODEL", "Qwen3.6-27B")
GUARD_MODEL = os.environ.get("GUARD_MODEL", "Qwen3Guard-Gen-8B")
INTERVAL = float(os.environ.get("LLM_MIN_INTERVAL", "31"))  # 2 requests/minute/model
MAX_WAIT = 120  # a longer retry-after means the quota is used up: stop, do not work around it

_last: dict[str, float] = {}


class QuotaExhausted(RuntimeError):
    pass


def chat(model: str, messages: list, tools: list | None = None, max_tokens: int = 700) -> dict:
    body = {"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens}
    if tools:
        body["tools"] = tools
    key = os.environ.get("LLM_API_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    for _ in range(4):
        time.sleep(max(0.0, _last.get(model, 0) + INTERVAL - time.monotonic()))
        _last[model] = time.monotonic()
        r = httpx2.post(f"{BASE_URL}/chat/completions", json=body, headers=headers, timeout=180)
        if r.status_code != 429:
            r.raise_for_status()
            return r.json()["choices"][0]["message"]
        wait = float(r.headers.get("retry-after", 60))
        limits = {k: v for k, v in r.headers.items() if "limit" in k or "retry" in k}
        print(f"429 from {model}: {limits}", flush=True)
        if wait > MAX_WAIT:
            raise QuotaExhausted(f"{model}: retry-after {wait:.0f}s")
        time.sleep(wait + 1)
    raise QuotaExhausted(f"{model}: still rate limited after 4 tries")
