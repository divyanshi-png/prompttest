"""PromptTest — an AI prompt testing framework."""
from .config import load_suite, Suite, TestCase
from .runner import run_suite, Result, SuiteResult

__version__ = "0.1.0"
__all__ = ["load_suite", "run_suite", "Suite", "TestCase", "Result", "SuiteResult"]
