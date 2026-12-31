import json
from pathlib import Path

import pytest

TEST_DATA = Path(__file__).resolve().parents[1] / "test_data"


def cases(filename: str, group: str) -> list:
    """Turns a group of cases in a JSON file into pytest parameters, named after each case's id."""
    data = json.loads((TEST_DATA / filename).read_text(encoding="utf-8"))
    return [pytest.param(case, id=case["id"]) for case in data[group]]
