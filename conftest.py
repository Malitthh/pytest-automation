import pytest
from playwright.sync_api import Page

from pages.repayment_calculator_page import RepaymentCalculatorPage


@pytest.fixture
def calculator(page: Page) -> RepaymentCalculatorPage:
    """The repayment calculator, already open. Playwright gives every test its own clean browser context."""
    calculator = RepaymentCalculatorPage(page)
    calculator.open()
    return calculator
