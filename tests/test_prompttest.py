import json

import pytest

from prompttest import load_suite, run_suite
from prompttest.assertions import check
from prompttest.config import parse_suite, render
from prompttest.reporters import to_junit, to_json
from prompttest.cli import main


def test_render_and_missing_var():
    assert render("Hi {{ name }}", {"name": "Bo"}) == "Hi Bo"
    with pytest.raises(KeyError):
        render("Hi {{name}}", {})


@pytest.mark.parametrize(
    "a,out,ok",
    [
        ({"type": "contains", "value": "x"}, "axb", True),
        ({"type": "not_contains", "value": "x"}, "axb", False),
        ({"type": "icontains", "value": "X"}, "axb", True),
        ({"type": "regex", "value": r"\d{3}"}, "ab123", True),
        ({"type": "max_words", "value": 2}, "a b c", False),
        ({"type": "json_valid"}, '{"a": 1}', True),
        ({"type": "json_valid"}, "nope", False),
        ({"type": "json_field", "path": "a.0", "value": 5}, '{"a": [5]}', True),
        ({"type": "bogus"}, "x", False),
    ],
)
def test_assertions(a, out, ok):
    assert check(out, a, {})[0] is ok


def test_llm_rubric_uses_judge():
    ctx = {"judge": lambda p: "PASS\nlooks good"}
    assert check("hi", {"type": "llm_rubric", "value": "friendly"}, ctx)[0]
    ctx = {"judge": lambda p: "FAIL\nrude"}
    assert not check("hi", {"type": "llm_rubric", "value": "friendly"}, ctx)[0]
    assert not check("hi", {"type": "llm_rubric", "value": "friendly"}, {})[0]


def _suite(asserts):
    return parse_suite(
        {
            "provider": "echo",
            "prompts": {"p": "Say {{w}}"},
            "tests": [{"name": "t", "prompt": "p", "vars": {"w": "hello"}, "assert": asserts}],
        }
    )


def test_run_pass_and_fail():
    assert run_suite(_suite([{"type": "contains", "value": "hello"}])).ok
    res = run_suite(_suite([{"type": "contains", "value": "nope"}]))
    assert not res.ok and res.failed == 1


def test_provider_error_is_reported():
    s = _suite([])
    s.providers = ["unknown:thing"]
    res = run_suite(s)
    assert not res.ok and "unknown provider" in res.results[0].error


def test_reporters():
    res = run_suite(_suite([{"type": "contains", "value": "nope"}]))
    assert json.loads(to_json(res))["failed"] == 1
    assert "<failure" in to_junit(res)


def test_cli_exit_codes(tmp_path):
    f = tmp_path / "s.yaml"
    f.write_text("provider: echo\ntests:\n  - prompt: hello\n    assert:\n      - {type: contains, value: hello}\n")
    assert main(["run", str(f)]) == 0
    f.write_text("provider: echo\ntests:\n  - prompt: hello\n    assert:\n      - {type: contains, value: zzz}\n")
    assert main(["run", str(f), "--json", str(tmp_path / "r.json")]) == 1
    assert (tmp_path / "r.json").exists()


def test_example_suite_runs(monkeypatch):
    monkeypatch.syspath_prepend("examples")
    assert run_suite(load_suite("examples/example.yaml")).ok
