"""Load test suites from YAML or JSON files."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import yaml

_VAR = re.compile(r"\{\{\s*([\w.-]+)\s*\}\}")


def render(template: str, variables: Dict[str, Any]) -> str:
    """Replace {{var}} placeholders. Missing variables raise KeyError."""

    def sub(m: "re.Match[str]") -> str:
        key = m.group(1)
        if key not in variables:
            raise KeyError(f"missing template variable: {key}")
        return str(variables[key])

    return _VAR.sub(sub, template)


@dataclass
class TestCase:
    __test__ = False  # keep pytest from collecting this class

    name: str
    prompt: str  # rendered prompt text
    assertions: List[Dict[str, Any]] = field(default_factory=list)
    vars: Dict[str, Any] = field(default_factory=dict)
    providers: List[str] = field(default_factory=list)


@dataclass
class Suite:
    providers: List[str]
    tests: List[TestCase]
    judge: str = ""


def load_suite(path: str) -> Suite:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    data = json.loads(text) if p.suffix == ".json" else yaml.safe_load(text)
    return parse_suite(data or {})


def parse_suite(data: Dict[str, Any]) -> Suite:
    prompts: Dict[str, str] = data.get("prompts", {})
    providers = data.get("providers") or [data.get("provider", "echo")]
    tests: List[TestCase] = []
    for i, raw in enumerate(data.get("tests", [])):
        name = raw.get("name", f"test {i + 1}")
        variables = raw.get("vars", {})
        if "prompt" in raw and raw["prompt"] in prompts:
            template = prompts[raw["prompt"]]
        elif "prompt" in raw:
            template = raw["prompt"]  # inline prompt text
        else:
            raise ValueError(f"{name}: missing 'prompt'")
        tests.append(
            TestCase(
                name=name,
                prompt=render(template, variables),
                assertions=raw.get("assert", []),
                vars=variables,
                providers=raw.get("providers", []),
            )
        )
    return Suite(providers=providers, tests=tests, judge=data.get("judge", ""))
