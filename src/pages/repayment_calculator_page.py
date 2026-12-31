from playwright.sync_api import Locator, Page


class RepaymentCalculatorPage:
    """https://www.calculator.net/repayment-calculator.html"""

    PATH = "/repayment-calculator.html"

    def __init__(self, page: Page):
        self.page = page
        self.loan_amount = page.locator("#cloanamount")
        self.interest_rate = page.locator("#cinterestrate")
        self.years = page.locator("#cyears")
        self.months = page.locator("#cmonths")
        self.fixed_time = page.get_by_text("Repay within a fixed time")
        self.fixed_installment = page.get_by_text("Repay with a fixed installment")
        self.installment = page.locator("#cpaybackwayamt")
        self.calculate = page.get_by_role("button", name="Calculate")
        self.result_heading = page.locator("h2.h2result")
        self.errors = page.locator("font[color=red]")

    def open(self) -> None:
        self.page.goto(self.PATH, wait_until="domcontentloaded")

    def repay_within_fixed_time(self, loan_amount, interest_rate, years=0, months=0) -> None:
        self.fixed_time.click()
        self.loan_amount.fill(str(loan_amount))
        self.interest_rate.fill(str(interest_rate))
        self.years.fill(str(years))
        self.months.fill(str(months))
        self.calculate.click()

    def repay_with_fixed_installment(self, loan_amount, interest_rate, installment) -> None:
        self.fixed_installment.click()
        self.loan_amount.fill(str(loan_amount))
        self.interest_rate.fill(str(interest_rate))
        self.installment.fill(str(installment))
        self.calculate.click()

    def result(self, label: str) -> Locator:
        """The value next to a label in the results table, for example result("Interest")."""
        table = self.page.locator("h2.h2result ~ table").first
        return table.locator("tr").filter(has_text=label).locator("td").last
