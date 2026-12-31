"""People who use a keyboard, a phone or a screen reader get the same answer."""

import re

import pytest
from playwright.sync_api import expect

from models.loan import Loan
from utils.loan_math import fixed_time

PHONE = {"width": 390, "height": 844}


@pytest.mark.risk("R6")
def test_a_loan_can_be_calculated_with_the_keyboard_only(calculator):
    keyboard = calculator.page.keyboard

    calculator.amount.press("ControlOrMeta+a")
    keyboard.type("20000")
    keyboard.press("Tab")
    keyboard.type("6")
    for _ in ("compound", "payback", "repay within", "years"):
        keyboard.press("Tab")
    keyboard.type("3")
    with calculator.new_answer():
        keyboard.press("Enter")

    assert calculator.result() == fixed_time(Loan(amount=20_000, rate=6, years=3))


@pytest.mark.risk("R6")
def test_the_way_to_repay_can_be_changed_with_the_arrow_keys(calculator):
    calculator.page.get_by_role("radio", name="Repay within a fixed time").press("ArrowDown")

    expect(calculator.installment).to_be_visible()
    expect(calculator.years).to_be_hidden()


@pytest.mark.risk("R6")
def test_a_phone_shows_the_answer_without_sideways_scrolling(calculator):
    calculator.page.set_viewport_size(PHONE)

    calculator.calculate(Loan())

    expect(calculator.result_table).to_be_in_viewport()
    assert calculator.page.evaluate("document.documentElement.scrollWidth") <= PHONE["width"]


@pytest.mark.risk("R6")
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-2: the fields have no name for a screen reader")
def test_a_screen_reader_can_name_every_field(calculator):
    any_word = re.compile(r"\w")

    for name in ("amount", "rate", "compound", "payback", "years", "months"):
        expect(getattr(calculator, name)).to_have_accessible_name(any_word)
    calculator.fixed_installment.click()
    expect(calculator.installment).to_have_accessible_name(any_word)
