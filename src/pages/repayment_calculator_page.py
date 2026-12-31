import re
from contextlib import AbstractContextManager
from decimal import Decimal

from playwright.sync_api import Page

from models.loan import Loan, Repayment

RESULT = re.compile(
    r"(Pay back .+?\s+\$(?P<payment>\S+)\s+)?"
    r"Total of (?P<count>\d+) loan payments\s+\$(?P<total>\S+)\s+"
    r"Interest\s+\$(?P<interest>\S+)"
)


class RepaymentCalculatorPage:
    """How to use https://www.calculator.net/repayment-calculator.html. It never decides what is right."""

    PATH = "/repayment-calculator.html"

    def __init__(self, page: Page):
        self.page = page
        # The site gives these fields no label (CALC-2), so an id is the only steady way to find them.
        self.amount = page.locator("#cloanamount")
        self.rate = page.locator("#cinterestrate")
        self.compound = page.locator("#ccompound")
        self.payback = page.locator("#cpayback")
        self.years = page.locator("#cyears")
        self.months = page.locator("#cmonths")
        self.installment = page.locator("#cpaybackwayamt")
        self.fixed_time = page.get_by_text("Repay within a fixed time")
        self.fixed_installment = page.get_by_text("Repay with a fixed installment")
        self.calculate_button = page.get_by_role("button", name="Calculate")
        self.result_table = page.locator("h2.h2result ~ table").first
        self.messages = page.locator("font[color=red]")

    def open(self, address: str = PATH) -> None:
        self.page.goto(address, wait_until="domcontentloaded")

    def calculate(self, loan: Loan) -> None:
        self.amount.fill(str(loan.amount))
        self.rate.fill(str(loan.rate))
        self.compound.select_option(loan.compound)
        self.payback.select_option(loan.payback)
        if loan.installment is None:
            self.fixed_time.click()
            self.years.fill(str(loan.years))
            self.months.fill(str(loan.months))
        else:
            self.fixed_installment.click()
            self.installment.fill(str(loan.installment))
        with self.new_answer():
            self.calculate_button.click()

    def new_answer(self) -> AbstractContextManager:
        """Waits for the next page. The form opens with a result on it, so without this a test may read the old one."""
        return self.page.expect_event("domcontentloaded")

    def result(self) -> Repayment:
        if not self.result_table.count():
            raise LookupError(f"The page shows no result, only these messages: {self.messages.all_inner_texts()}")
        text = self.result_table.inner_text()
        shown = RESULT.search(text)
        if not shown:
            raise LookupError(f"The result table looks different now: {text!r}")
        payment = shown["payment"]
        return Repayment(
            payment=_number(payment) if payment else None,
            count=int(shown["count"]),
            total=_number(shown["total"]),
            interest=_number(shown["interest"]),
        )

    def inputs(self) -> dict[str, str]:
        """What the form holds now, as the person sees it."""
        fields = ("amount", "rate", "compound", "payback", "years", "months", "installment")
        return {name: getattr(self, name).input_value() for name in fields}


def _number(money: str) -> Decimal:
    return Decimal(money.replace(",", ""))
