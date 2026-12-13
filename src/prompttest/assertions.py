"""Built-in assertions. Each returns (passed, message)."""
from __future__ import annotations

import importlib
import json
import re
from typing import Any, Callable, Dict, Tuple

Check = Tuple[bool, str]


def _path(obj: Any, path: str) -> Any:
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def _json_field(out: str, a: dict, ctx: dict) -> Check:
    try:
        val = _path(json.loads(out), a["path"])
    except Exception as e:  # noqa: BLE001
        return False, f"could not read {a['path']}: {e}"
    if "value" in a and val != a["value"]:
        return False, f"{a['path']} is {val!r}, expected {a['value']!r}"
    return True, "ok"


def _json_valid(out: str, a: dict, ctx: dict) -> Check:
    try:
        json.loads(out)
        return True, "ok"
    except ValueError as e:
        return False, f"invalid JSON: {e}"


def _llm_rubric(out: str, a: dict, ctx: dict) -> Check:
    judge = ctx.get("judge")
    if judge is None:
        return False, "llm_rubric needs a 'judge' provider in the suite"
    verdict = judge(
        "You are grading an AI response against a rubric. "
        "Reply with exactly PASS or FAIL on the first line, then a short reason.\n\n"
        f"Rubric: {a['value']}\n\nResponse:\n{out}"
    )
    first = verdict.strip().splitlines()[0].upper() if verdict.strip() else ""
    return first.startswith("PASS"), verdict.strip()[:200]


def _python(out: str, a: dict, ctx: dict) -> Check:
    mod, _, fn = a["value"].rpartition(":")
    res = getattr(importlib.import_module(mod), fn)(out)
    if isinstance(res, tuple):
        return bool(res[0]), str(res[1])
    return bool(res), "python check returned %r" % (res,)


def _simple(test: Callable[[str, Any], bool], fail: str) -> Callable[[str, dict, dict], Check]:
    def run(out: str, a: dict, ctx: dict) -> Check:
        ok = test(out, a["value"])
        return ok, "ok" if ok else fail.format(v=a["value"])

    return run


ASSERTIONS: Dict[str, Callable[[str, dict, dict], Check]] = {
    "contains": _simple(lambda o, v: v in o, "output does not contain {v!r}"),
    "icontains": _simple(lambda o, v: v.lower() in o.lower(), "output does not contain {v!r} (case-insensitive)"),
    "not_contains": _simple(lambda o, v: v not in o, "output contains forbidden {v!r}"),
    "equals": _simple(lambda o, v: o.strip() == str(v).strip(), "output does not equal {v!r}"),
    "starts_with": _simple(lambda o, v: o.startswith(v), "output does not start with {v!r}"),
    "regex": _simple(lambda o, v: re.search(v, o) is not None, "output does not match /{v}/"),
    "max_length": _simple(lambda o, v: len(o) <= v, "output longer than {v} chars"),
    "min_length": _simple(lambda o, v: len(o) >= v, "output shorter than {v} chars"),
    "max_words": _simple(lambda o, v: len(o.split()) <= v, "output has more than {v} words"),
    "json_valid": _json_valid,
    "json_field": _json_field,
    "llm_rubric": _llm_rubric,
    "python": _python,
}


def check(output: str, assertion: Dict[str, Any], ctx: Dict[str, Any]) -> Check:
    kind = assertion.get("type")
    if kind not in ASSERTIONS:
        return False, f"unknown assertion type: {kind!r}"
    try:
        return ASSERTIONS[kind](output, assertion, ctx)
    except Exception as e:  # noqa: BLE001
        return False, f"assertion error: {e}"
