import re

import pytest
from playwright.sync_api import expect

from utils.data_loader import cases
from utils.loan_math import monthly_payment

DATA = "repayment_calculator.json"


@pytest.mark.smoke
@pytest.mark.parametrize("case", cases(DATA, "fixed_time"))
def test_fixed_time_loan(calculator, case):
    calculator.repay_within_fixed_time(**case["input"])

    expect(calculator.result("every month")).to_have_text(case["monthly"])
    expect(calculator.result("loan payments")).to_have_text(case["total"])
    expect(calculator.result("Interest")).to_have_text(case["interest"])


@pytest.mark.smoke
@pytest.mark.parametrize("case", cases(DATA, "fixed_installment"))
def test_fixed_installment_loan(calculator, case):
    calculator.repay_with_fixed_installment(**case["input"])

    expect(calculator.result(case["payments"])).to_have_text(case["total"])
    expect(calculator.result("Interest")).to_have_text(case["interest"])


@pytest.mark.edge
@pytest.mark.parametrize("case", cases(DATA, "unusual_terms"))
def test_unusual_terms(calculator, case):
    calculator.repay_within_fixed_time(**case["input"])

    expect(calculator.result("every month")).to_have_text(case["monthly"])
    expect(calculator.result("loan payments")).to_have_text(case["total"])
    expect(calculator.result("Interest")).to_have_text(case["interest"])


@pytest.mark.edge
@pytest.mark.parametrize("amount, rate, months", [(7500, 4.25, 24), (250000, 3.1, 300)])
def test_monthly_payment_matches_the_loan_formula(calculator, amount, rate, months):
    calculator.repay_within_fixed_time(amount, rate, months=months)

    expect(calculator.result("every month")).to_have_text(monthly_payment(amount, rate, months))


@pytest.mark.negative
@pytest.mark.parametrize("case", cases(DATA, "refused_fixed_time"))
def test_wrong_input_is_refused(calculator, case):
    calculator.repay_within_fixed_time(**case["input"])

    expect_refused(calculator, case["errors"])


@pytest.mark.negative
@pytest.mark.parametrize("case", cases(DATA, "refused_fixed_installment"))
def test_empty_installment_form_is_refused(calculator, case):
    calculator.repay_with_fixed_installment(**case["input"])

    expect_refused(calculator, case["errors"])


def expect_refused(calculator, errors):
    expect(calculator.errors).to_have_text([re.compile(error) for error in errors])
    expect(calculator.result_heading).to_have_count(0)
