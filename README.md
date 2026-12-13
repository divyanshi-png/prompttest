# PromptTest

**Unit tests for your LLM prompts.** Define prompts and expectations in a YAML file, run them against any model, and fail your CI build when a prompt regresses.

```yaml
provider: anthropic:claude-sonnet-5-5

prompts:
  geo: "Answer briefly: what is the capital of {{country}}?"

tests:
  - name: capital of France
    prompt: geo
    vars: { country: France }
    assert:
      - { type: contains, value: Paris }
      - { type: max_words, value: 20 }
```

```bash
prompttest run suite.yaml
```

```
[PASS] capital of France  (anthropic:claude-sonnet-5-5, 0.84s)

1 passed, 0 failed, 1 total
```

## Install

```bash
pip install -e .
```

## Features

- Prompt templates with `{{variables}}`
- Run each test against **multiple providers** to compare models
- Providers: `echo` (offline), `anthropic:<model>`, `openai:<model>` (any OpenAI-compatible API via `OPENAI_BASE_URL`), `py:<module>:<function>` for your own
- Assertions: `contains`, `icontains`, `not_contains`, `equals`, `starts_with`, `regex`, `min_length`, `max_length`, `max_words`, `json_valid`, `json_field`, `llm_rubric` (LLM-as-judge), `python` (custom function)
- Reports: console, `--json`, `--junit` (for CI)
- `--workers N` for parallel requests; non-zero exit code on failure
- Zero dependencies besides PyYAML; API calls use the standard library

## Configuration

Set `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` in your environment.

| Key | Meaning |
| --- | --- |
| `provider` / `providers` | Default provider(s) for all tests |
| `judge` | Provider used by `llm_rubric` assertions |
| `prompts` | Named templates (tests can also use inline prompt text) |
| `tests[].providers` | Override providers for one test |
| `tests[].assert` | List of assertions, each `{type, value, ...}` |

Try the offline example:

```bash
PYTHONPATH=examples prompttest run examples/example.yaml
```

## Python API

```python
from prompttest import load_suite, run_suite

result = run_suite(load_suite("suite.yaml"), workers=4)
print(result.passed, result.failed)
```

## Development

```bash
pip install -e ".[dev]" && pytest
```

## License

MIT — see [LICENSE](LICENSE).
