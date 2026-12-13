"""Execute a suite against its providers."""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import List

from .assertions import check
from .config import Suite, TestCase
from .providers import get_provider


@dataclass
class Result:
    test: str
    provider: str
    passed: bool
    output: str = ""
    failures: List[str] = field(default_factory=list)
    error: str = ""
    seconds: float = 0.0


@dataclass
class SuiteResult:
    results: List[Result]

    @property
    def passed(self) -> int:
        return sum(r.passed for r in self.results)

    @property
    def failed(self) -> int:
        return len(self.results) - self.passed

    @property
    def ok(self) -> bool:
        return self.failed == 0


def _run_one(test: TestCase, spec: str, ctx: dict) -> Result:
    start = time.time()
    try:
        output = get_provider(spec)(test.prompt)
    except Exception as e:  # noqa: BLE001
        return Result(test.name, spec, False, error=str(e), seconds=time.time() - start)
    failures = []
    for a in test.assertions:
        ok, msg = check(output, a, ctx)
        if not ok:
            failures.append(f"{a.get('type')}: {msg}")
    return Result(test.name, spec, not failures, output, failures, seconds=time.time() - start)


def run_suite(suite: Suite, workers: int = 1) -> SuiteResult:
    ctx = {"judge": get_provider(suite.judge) if suite.judge else None}
    jobs = [(t, p) for t in suite.tests for p in (t.providers or suite.providers)]
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        results = list(pool.map(lambda j: _run_one(j[0], j[1], ctx), jobs))
    return SuiteResult(results)
