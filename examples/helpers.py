"""Custom assertion / provider examples used by example.yaml."""


def fake_model(prompt: str) -> str:
    """A stand-in 'model' so the example runs offline."""
    if "capital of France" in prompt:
        return "The capital of France is Paris."
    return '{"sentiment": "positive", "score": 0.9}'


def no_apology(output: str):
    ok = "sorry" not in output.lower()
    return ok, "ok" if ok else "output apologises"
