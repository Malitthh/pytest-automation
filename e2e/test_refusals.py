"""Wrong input: it is refused, and the message says what to correct."""

import re

import pytest
from playwright.sync_api import expect

from models.loan import Loan

AMOUNT = "Please provide a positive loan balance amount."
RATE = "Please provide a positive interest rate value."
TIME = "Please provide a positive payback time value."
# Only part of the text, because the site misspells the rest. That is CALC-5, and it has its own test below.
INSTALLMENT = re.compile("payback amount")


@pytest.mark.risk("R4", "R5")
@pytest.mark.parametrize(
    ("loan", "messages"),
    [
        pytest.param(Loan(amount=""), [AMOUNT], id="empty_amount"),
        pytest.param(Loan(amount=0), [AMOUNT], id="zero_amount"),
        pytest.param(Loan(amount=-1000), [AMOUNT], id="negative_amount"),
        pytest.param(Loan(rate=-1), [RATE], id="negative_rate"),
        pytest.param(Loan(years=0), [TIME], id="no_time"),
        pytest.param(Loan(years=1, months=-12), [TIME], id="months_cancel_the_years"),
        pytest.param(Loan(amount="", rate="", installment=""), [AMOUNT, RATE, INSTALLMENT], id="all_empty"),
        pytest.param(Loan(installment=50), ["You need to pay at least $83.33 every month."], id="low_installment"),
    ],
)
def test_wrong_input_is_refused_with_a_reason(calculator, loan, messages):
    calculator.calculate(loan)

    expect(calculator.messages).to_have_text(messages)
    expect(calculator.result_table).to_have_count(0)


@pytest.mark.risk("R5")
def test_a_refusal_keeps_what_was_typed(calculator):
    calculator.calculate(Loan(amount=32_000, rate=-1, years=7))

    typed = calculator.inputs()
    assert (typed["amount"], typed["rate"], typed["years"]) == ("32,000", "-1", "7")


@pytest.mark.risk("R5")
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-5: the message has a spelling mistake")
def test_the_message_for_an_empty_installment_is_spelled_right(calculator):
    calculator.calculate(Loan(installment=""))

    assert calculator.messages.all_inner_texts() == ["Please provide a positive payback amount."]
