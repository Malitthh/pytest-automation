"""The repo checks itself: code style, comment length, and that every test serves a risk in the strategy."""

import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from utils.code_rules import long_comments

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [path for place in ("conftest.py", "src/**/*.py", "e2e/*.py", "checks/*.py") for path in ROOT.glob(place)]
STRATEGY = (ROOT / "docs" / "TEST-STRATEGY.md").read_text(encoding="utf-8")


def ruff(*arguments: str, code: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "ruff", *arguments], cwd=ROOT, input=code, capture_output=True, text=True, check=False
    )


def marks(name: str) -> dict[str, list[pytest.Mark]]:
    """The marks with this name on each test of the product."""
    return {
        f"{path.name}::{test}": [mark for mark in getattr(function, "pytestmark", []) if mark.name == name]
        for path in (ROOT / "e2e").glob("test_*.py")
        for test, function in runpy.run_path(str(path)).items()
        if test.startswith("test_")
    }


def test_ruff_finds_no_problems():
    result = ruff("check", ".")

    assert result.returncode == 0, f"{result.stdout}{result.stderr}\nMany of these are fixed by: ruff check --fix ."


def test_ruff_would_not_change_the_layout():
    result = ruff("format", "--check", ".")

    assert result.returncode == 0, f"{result.stdout}{result.stderr}\nFix it with: ruff format ."


@pytest.mark.parametrize(
    ("code", "rule"),
    [("# TODO: later\n", "FIX002"), ("# loan = Loan()\n", "ERA001"), (f"x = '{'long ' * 30}'\n", "E501")],
)
def test_ruff_catches_leftovers_and_long_lines(code, rule):
    assert rule in ruff("check", "--stdin-filename", "sample.py", "-", code=code).stdout


def test_comments_are_short():
    problems = [
        problem
        for path in SOURCES
        for problem in long_comments(str(path.relative_to(ROOT)), path.read_text(encoding="utf-8"))
    ]

    assert problems == []


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        pytest.param("x = 1\n# a\n# b\n# c\n", "sample.py:2 has a comment of 3 lines, the limit is 2", id="comment"),
        pytest.param("# a\n" * 6, "sample.py:1 has a comment of 6 lines, the limit is 5", id="file_header"),
        pytest.param(
            'class A:\n    """a\n    b\n    c\n    d\n    e\n    f"""\n',
            "sample.py:2 has a comment of 6 lines, the limit is 5",
            id="class_docstring",
        ),
        pytest.param(
            'def a():\n    """a\n    b\n    c"""\n',
            "sample.py:2 has a comment of 3 lines, the limit is 2",
            id="function_docstring",
        ),
    ],
)
def test_the_comment_rule_catches_long_comments(code, expected):
    assert long_comments("sample.py", code) == [expected]


def test_the_comment_rule_accepts_short_comments():
    assert long_comments("sample.py", "# a\n# b\n# c\nx = 1  # d\n\n# e\n# f\ny = 2\n") == []


def test_every_test_has_a_risk():
    assert [test for test, risks in marks("risk").items() if not risks] == []


def test_the_risks_in_the_strategy_are_the_risks_we_test():
    tested = {risk for risks in marks("risk").values() for mark in risks for risk in mark.args}

    assert tested == set(re.findall(r"^\| (R\d+) \|", STRATEGY, re.MULTILINE))


def test_every_known_issue_is_in_the_strategy():
    marked = {mark.kwargs["reason"].split(":")[0] for issues in marks("xfail").values() for mark in issues}

    assert marked == set(re.findall(r"^\| (CALC-\d+) \|", STRATEGY, re.MULTILINE))
