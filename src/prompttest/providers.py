"""Model providers. Spec strings: echo | anthropic:<model> | openai:<model> | py:<module>:<func>."""
from __future__ import annotations

import importlib
import json
import os
import urllib.request
from typing import Callable


def _post(url: str, headers: dict, body: dict, timeout: int = 60) -> dict:
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), headers={"content-type": "application/json", **headers}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _anthropic(model: str) -> Callable[[str], str]:
    def call(prompt: str) -> str:
        key = os.environ["ANTHROPIC_API_KEY"]
        base = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
        out = _post(
            f"{base}/v1/messages",
            {"x-api-key": key, "anthropic-version": "2023-06-01"},
            {"model": model, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]},
        )
        return "".join(b.get("text", "") for b in out["content"])

    return call


def _openai(model: str) -> Callable[[str], str]:
    def call(prompt: str) -> str:
        key = os.environ["OPENAI_API_KEY"]
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        out = _post(
            f"{base}/chat/completions",
            {"authorization": f"Bearer {key}"},
            {"model": model, "messages": [{"role": "user", "content": prompt}]},
        )
        return out["choices"][0]["message"]["content"]

    return call


def get_provider(spec: str) -> Callable[[str], str]:
    kind, _, rest = spec.partition(":")
    if kind == "echo":
        return lambda prompt: prompt
    if kind == "anthropic":
        return _anthropic(rest)
    if kind == "openai":
        return _openai(rest)
    if kind == "py":  # py:package.module:function
        mod, _, fn = rest.rpartition(":")
        return getattr(importlib.import_module(mod), fn)
    raise ValueError(f"unknown provider: {spec!r}")
