import pytest
from playwright.sync_api import Page

from pages.repayment_calculator_page import RepaymentCalculatorPage


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--risk", help="run only the tests for one risk in docs/TEST-STRATEGY.md, for example R1")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    risk = config.getoption("--risk")
    if not risk:
        return
    chosen = [item for item in items if any(risk in mark.args for mark in item.iter_markers("risk"))]
    if not chosen:
        raise pytest.UsageError(f"No test has the risk {risk}. The risks are listed in docs/TEST-STRATEGY.md")
    config.hook.pytest_deselected(items=[item for item in items if item not in chosen])
    items[:] = chosen


@pytest.fixture
def calculator(page: Page) -> RepaymentCalculatorPage:
    """The calculator, already open. Playwright gives every test its own clean browser context."""
    calculator = RepaymentCalculatorPage(page)
    calculator.open()
    return calculator
