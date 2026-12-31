"""Repaying within a fixed time: is the payment right, and is the total cost right?"""

from decimal import Decimal

import pytest

from models.loan import Loan, Repayment
from utils.loan_math import fixed_time


@pytest.mark.smoke
@pytest.mark.risk("R1", "R2")
def test_an_ordinary_loan(calculator):
    calculator.calculate(Loan(amount=10_000, rate=10, years=5))

    assert calculator.result() == Repayment(Decimal("212.47"), 60, Decimal("12748.23"), Decimal("2748.23"))


@pytest.mark.risk("R1", "R2")
@pytest.mark.parametrize(
    ("compound", "payback"),
    [
        ("annually", "month"),
        ("semiannually", "year"),
        ("quarterly", "halfyear"),
        ("monthly", "weekly"),
        ("semimonthly", "biweekly"),
        ("biweekly", "halfmonth"),
        ("weekly", "month"),
        ("daily", "quarter"),
        ("continuously", "month"),
    ],
)
def test_compounding_and_payback_work_together(calculator, compound, payback):
    loan = Loan(compound=compound, payback=payback)

    calculator.calculate(loan)

    assert calculator.result() == fixed_time(loan)


@pytest.mark.risk("R1", "R2")
@pytest.mark.parametrize(
    "loan",
    [
        pytest.param(Loan(rate=0), id="no_interest"),
        pytest.param(Loan(rate=12, years=0, months=1), id="one_payment"),
        pytest.param(Loan(amount=1), id="one_dollar"),
        pytest.param(Loan(amount=50_000, rate=2.5, years=1, months=6), id="years_and_months"),
    ],
)
def test_loans_at_the_edge(calculator, loan):
    calculator.calculate(loan)

    assert calculator.result() == fixed_time(loan)


@pytest.mark.risk("R1")
def test_an_amount_can_be_typed_like_money(calculator):
    calculator.calculate(Loan(amount="$10,000"))

    assert calculator.result() == fixed_time(Loan(amount=10_000))


@pytest.mark.risk("R2")
def test_the_total_is_the_loan_plus_the_interest(calculator):
    calculator.calculate(Loan(amount=32_000, rate=6))

    shown = calculator.result()
    assert shown.total == 32_000 + shown.interest


@pytest.mark.risk("R1", "R2")
def test_a_longer_loan_costs_less_each_month_and_more_in_the_end(calculator):
    calculator.calculate(Loan(years=5))
    short = calculator.result()

    calculator.calculate(Loan(years=10))
    long = calculator.result()

    assert long.payment < short.payment
    assert long.total > short.total


@pytest.mark.risk("R1", "R2")
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-4: one payment is shown as twice the total")
def test_a_single_payment_is_the_whole_total(calculator):
    calculator.calculate(Loan(years=0, months=6, payback="year"))

    shown = calculator.result()
    assert shown.count == 1
    assert shown.payment == shown.total
