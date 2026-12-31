"""The two things this product is about: the loan a person types in, and the answer they get."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, kw_only=True)
class Loan:
    """What a person types in. The defaults are an ordinary loan, so a test names only what matters to it.

    Values can be text, because people type text. Set an installment to repay with a fixed installment.
    """

    amount: float | str = 10_000
    rate: float | str = 10
    years: float | str = 5
    months: float | str = 0
    compound: str = "monthly"
    payback: str = "month"
    installment: float | str | None = None


@dataclass(frozen=True)
class Repayment:
    """What a loan costs. The payment is None when the page does not show one."""

    payment: Decimal | None
    count: int
    total: Decimal
    interest: Decimal
