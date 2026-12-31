"""The address holds the loan, so people send it to a partner or save it for later."""

import pytest
from playwright.sync_api import expect

from models.loan import Loan
from pages.repayment_calculator_page import RepaymentCalculatorPage


@pytest.mark.risk("R7")
@pytest.mark.parametrize(
    "loan",
    [
        pytest.param(Loan(amount=32_000, rate=4.5, years=7, compound="daily", payback="biweekly"), id="fixed_time"),
        pytest.param(Loan(amount=8_000, rate=7, installment=75, payback="weekly"), id="fixed_installment"),
    ],
)
def test_someone_else_sees_the_same_loan_and_answer(calculator, new_context, loan):
    calculator.calculate(loan)

    other_person = RepaymentCalculatorPage(new_context().new_page())
    other_person.open(calculator.page.url)

    assert other_person.inputs() == calculator.inputs()
    assert other_person.result() == calculator.result()


@pytest.mark.risk("R4", "R7")
def test_a_damaged_link_is_refused_like_the_form(calculator):
    calculator.calculate(Loan(rate=10))

    calculator.open(calculator.page.url.replace("cinterestrate=10", "cinterestrate=-10"))

    expect(calculator.messages).to_have_text(["Please provide a positive interest rate value."])
    expect(calculator.result_table).to_have_count(0)
