"""Our own calculation judges the site, so it is tested first. Every number here can be checked by hand."""

from decimal import Decimal

import pytest

from models.loan import Loan
from utils.loan_math import fixed_installment, fixed_time


@pytest.mark.parametrize(
    ("loan", "payment", "total"),
    [
        pytest.param(Loan(amount=1200, rate=0, years=1), "100.00", "1200.00", id="1200 / 12"),
        pytest.param(Loan(amount=1000, rate=12, years=0, months=1), "1010.00", "1010.00", id="1000 x 1.01"),
        pytest.param(
            Loan(amount=1000, rate=10, years=2, compound="annually", payback="year"),
            "576.19",
            "1152.38",
            id="1000 x 1.21 / 2.1",
        ),
        pytest.param(
            Loan(amount=1000, rate=10, years=1, compound="semiannually", payback="year"),
            "1102.50",
            "1102.50",
            id="1000 x 1.05 x 1.05",
        ),
        pytest.param(
            Loan(amount=1000, rate=21, years=1, compound="annually", payback="halfyear"),
            "576.19",
            "1152.38",
            id="21 % a year is 10 % each half year",
        ),
        pytest.param(
            Loan(amount=1000, rate=100, years=1, compound="continuously", payback="year"),
            "2718.28",
            "2718.28",
            id="1000 x e",
        ),
    ],
)
def test_fixed_time(loan, payment, total):
    answer = fixed_time(loan)

    assert (answer.payment, answer.total) == (Decimal(payment), Decimal(total))
    assert answer.interest == answer.total - loan.amount


def test_fixed_installment_ends_with_a_smaller_payment():
    """1000 + 1 % - 500 = 510.00, then 510.00 + 1 % - 500 = 15.10, then 15.10 + 1 % = 15.25."""
    answer = fixed_installment(Loan(amount=1000, rate=12, installment=500))

    assert (answer.count, answer.total) == (3, Decimal("1015.25"))


def test_a_time_that_does_not_fit_the_payments_stops_with_a_reason():
    with pytest.raises(ValueError, match="whole number of payments"):
        fixed_time(Loan(years=0, months=6, payback="year"))


def test_an_installment_that_never_ends_stops_with_a_reason():
    with pytest.raises(ValueError, match="never ends"):
        fixed_installment(Loan(amount=1000, rate=12, installment=10))
