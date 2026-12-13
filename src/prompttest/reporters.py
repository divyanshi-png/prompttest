"""Output formats: console, JSON, JUnit XML."""
from __future__ import annotations

import json
from xml.sax.saxutils import escape, quoteattr

from .runner import SuiteResult


def console(res: SuiteResult) -> str:
    lines = []
    for r in res.results:
        mark = "PASS" if r.passed else "FAIL"
        lines.append(f"[{mark}] {r.test}  ({r.provider}, {r.seconds:.2f}s)")
        if r.error:
            lines.append(f"       error: {r.error}")
        lines += [f"       - {f}" for f in r.failures]
    lines.append(f"\n{res.passed} passed, {res.failed} failed, {len(res.results)} total")
    return "\n".join(lines)


def to_json(res: SuiteResult) -> str:
    return json.dumps(
        {"passed": res.passed, "failed": res.failed, "results": [r.__dict__ for r in res.results]},
        indent=2,
    )


def to_junit(res: SuiteResult) -> str:
    out = [f'<testsuite name="prompttest" tests="{len(res.results)}" failures="{res.failed}">']
    for r in res.results:
        out.append(f'  <testcase name={quoteattr(r.test)} classname={quoteattr(r.provider)} time="{r.seconds:.3f}">')
        if not r.passed:
            msg = r.error or "; ".join(r.failures)
            out.append(f"    <failure message={quoteattr(msg)}>{escape(msg)}</failure>")
        out.append("  </testcase>")
    out.append("</testsuite>")
    return "\n".join(out)
