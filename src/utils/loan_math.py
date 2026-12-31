"""What a loan should cost, worked out without the site. Tests compare the site with this.

`checks/test_loan_math.py` proves it with numbers you can check by hand.
"""

import math
from decimal import Decimal

from models.loan import Loan, Repayment

COMPOUNDS_PER_YEAR = {
    "annually": 1,
    "semiannually": 2,
    "quarterly": 4,
    "monthly": 12,
    "semimonthly": 24,
    "biweekly": 26,
    "weekly": 52,
    "daily": 365,
}
PAYMENTS_PER_YEAR = {"weekly": 52, "biweekly": 26, "halfmonth": 24, "month": 12, "quarter": 4, "halfyear": 2, "year": 1}


def fixed_time(loan: Loan) -> Repayment:
    """Equal payments until the agreed time is over."""
    payments = (loan.years + loan.months / 12) * PAYMENTS_PER_YEAR[loan.payback]
    count = round(payments)
    if not math.isclose(payments, count):
        raise ValueError(f"{payments:.2f} payments: the time must hold a whole number of payments")

    growth = _growth_per_payment(loan)
    payment = loan.amount / count if growth == 1 else loan.amount * (growth - 1) / (1 - growth**-count)
    # The total uses the exact payment. Rounding the payment first would move the total by several cents.
    return _repayment(loan, payment, count, payment * count)


def fixed_installment(loan: Loan) -> Repayment:
    """The same installment every time. The last one is only what is left."""
    growth = _growth_per_payment(loan)
    if loan.installment <= loan.amount * (growth - 1):
        raise ValueError(f"An installment of {loan.installment} only covers the interest, so the loan never ends")

    left, paid, count = loan.amount, 0.0, 0
    while left > 0:
        owed = left * growth
        payment = min(loan.installment, owed)
        left, paid, count = owed - payment, paid + payment, count + 1
    return _repayment(loan, loan.installment, count, paid)


def _growth_per_payment(loan: Loan) -> float:
    """How much a debt of 1 becomes between two payments."""
    rate, payments = loan.rate / 100, PAYMENTS_PER_YEAR[loan.payback]
    if loan.compound == "continuously":
        return math.exp(rate / payments)
    compounds = COMPOUNDS_PER_YEAR[loan.compound]
    return (1 + rate / compounds) ** (compounds / payments)


def _repayment(loan: Loan, payment: float, count: int, total: float) -> Repayment:
    return Repayment(_cents(payment), count, _cents(total), _cents(total - loan.amount))


def _cents(value: float) -> Decimal:
    return Decimal(f"{value:.2f}")
