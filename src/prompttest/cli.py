"""Command line interface: prompttest run suite.yaml"""
from __future__ import annotations

import argparse
import sys

from . import __version__, reporters
from .config import load_suite
from .runner import run_suite


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="prompttest", description="Test your LLM prompts.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="run a test suite")
    run.add_argument("suite", help="path to a YAML/JSON suite file")
    run.add_argument("--json", metavar="FILE", help="write a JSON report")
    run.add_argument("--junit", metavar="FILE", help="write a JUnit XML report")
    run.add_argument("--workers", type=int, default=1, help="parallel requests")
    args = ap.parse_args(argv)

    result = run_suite(load_suite(args.suite), workers=args.workers)
    print(reporters.console(result))
    if args.json:
        open(args.json, "w", encoding="utf-8").write(reporters.to_json(result))
    if args.junit:
        open(args.junit, "w", encoding="utf-8").write(reporters.to_junit(result))
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
