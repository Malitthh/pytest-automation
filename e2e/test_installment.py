"""Repaying with a fixed installment: how many payments are left, and what do they cost?"""

from decimal import Decimal

import pytest

from models.loan import Loan
from utils.loan_math import fixed_installment

# The site counts the last, smaller payment a little too low. That is CALC-3, and it has its own test below.
FEW_CENTS = Decimal("0.10")


@pytest.mark.risk("R3")
@pytest.mark.parametrize(
    "loan",
    [
        pytest.param(Loan(installment=200), id="every_month"),
        pytest.param(Loan(installment=50, payback="weekly"), id="every_week"),
        pytest.param(Loan(amount=1200, rate=0, installment=100), id="no_interest"),
    ],
)
def test_the_plan_ends_when_the_loan_is_paid(calculator, loan):
    calculator.calculate(loan)

    shown, expected = calculator.result(), fixed_installment(loan)
    assert shown.count == expected.count
    assert shown.total == pytest.approx(expected.total, abs=FEW_CENTS)
    assert shown.total == loan.amount + shown.interest


@pytest.mark.risk("R3")
def test_a_higher_installment_ends_sooner_and_costs_less(calculator):
    calculator.calculate(Loan(installment=200))
    low = calculator.result()

    calculator.calculate(Loan(installment=500))
    high = calculator.result()

    assert high.count < low.count
    assert high.interest < low.interest


@pytest.mark.risk("R3", "R5")
def test_the_first_cent_above_the_interest_is_enough(calculator):
    loan = Loan(installment=83.34)

    calculator.calculate(loan)

    assert calculator.result().count == fixed_installment(loan).count


@pytest.mark.risk("R5")
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-1: the message names a refused installment")
def test_the_installment_named_in_the_message_is_accepted(calculator):
    calculator.calculate(Loan(installment=83.33))

    assert calculator.messages.all_inner_texts() == []


@pytest.mark.risk("R3")
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-3: the last payment misses part of its interest")
def test_paying_everything_after_a_month_costs_a_month_of_interest(calculator):
    loan = Loan(installment=20_000)

    calculator.calculate(loan)

    assert calculator.result().total == fixed_installment(loan).total
