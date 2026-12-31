# pytest-automation

Tests for a loan repayment calculator, written in Python with [Playwright](https://playwright.dev/python/) and [pytest](https://docs.pytest.org).

The product is the [repayment calculator on calculator.net](https://www.calculator.net/repayment-calculator.html). People use it to decide if they can afford a loan. If a figure is wrong, nobody sees an error; they just sign the wrong loan. These tests work out the right answer themselves and compare it with the site. They have found five faults so far.

## What you need

- [Python 3.10 or newer](https://www.python.org/downloads/). Check it with `python --version`. On Windows, tick **Add python.exe to PATH** in the installer
- [Git](https://git-scm.com/downloads)
- An editor, for example [Visual Studio Code](https://code.visualstudio.com) with the Python extension

No account is needed.

## Quick start

Windows (PowerShell):

```powershell
git clone https://github.com/Malitthh/pytest-automation.git
cd pytest-automation
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium
.venv\Scripts\python -m pytest -n 3
```

macOS / Linux:

```bash
git clone https://github.com/Malitthh/pytest-automation.git
cd pytest-automation
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest -n 3
```

After about a minute you should see **`60 passed, 5 xfailed`**. "xfailed" means *expected to fail*: these five tests watch real faults in the site, and [the strategy](docs/TEST-STRATEGY.md#known-issues-in-the-calculator) lists them.

Then open `reports/report.html` in a browser.

## Use the calculator by hand first

You cannot test what you do not know. Spend ten minutes [on the page](https://www.calculator.net/repayment-calculator.html) before reading code.

1. Calculate 10,000 at 10 % for 5 years. You pay $212.47 every month and $12,748.23 in total. What did the loan cost?
2. Change 5 years to 10. The payment goes down. What happens to the total?
3. Change **Pay back** to every week. Is the yearly cost higher or lower than with months?
4. Choose **Repay with a fixed installment** and type 83. Read the message, then type exactly the amount it names.
5. Go back to a fixed time. Calculate a rate of -1. Does the message tell you what to correct?
6. Copy the address after a calculation and open it in a private window. Is it the same loan?
7. Do step 1 again without touching the mouse.

For each answer ask: *would I trust this with my own money?* That question is the job. The code only asks it faster.

## How it is laid out

```
src/models/loan.py                       the loan a person types in, and the answer
src/pages/repayment_calculator_page.py   how to use the page; it never judges
src/utils/loan_math.py                   works out the right answer without the site
src/utils/code_rules.py                  the comment rule, as code
e2e/test_payment.py                      repaying within a fixed time
e2e/test_installment.py                  repaying with a fixed installment
e2e/test_refusals.py                     wrong input
e2e/test_access.py                       keyboard, phone, screen reader
e2e/test_shared_link.py                  the address you can send to someone
checks/test_loan_math.py                 proves our own calculation; no internet
checks/test_repo_rules.py                the repo checks itself; no internet
conftest.py                              opens the calculator for each test, adds --risk
```

The page object knows *how* to ask. The tests know *what is right*. When a button changes, you fix one line and no test.

## Commands

These are for Windows. On macOS and Linux write `.venv/bin/python` instead of `.venv\Scripts\python`.

```powershell
# everything GitHub runs: tests, layout, and the writing rules. Use it before a pull request
.venv\Scripts\python -m pytest -n 3

# a quick check: does the main path work?
.venv\Scripts\python -m pytest -m smoke

# one risk from the strategy, for example the installment plan
.venv\Scripts\python -m pytest --risk R3

# only what needs no browser; takes seconds
.venv\Scripts\python -m pytest checks

# only the known faults, with the reason for each
.venv\Scripts\python -m pytest -m xfail -rx

# watch the browser, slowed down
.venv\Scripts\python -m pytest -k ordinary_loan --headed --slowmo 500

# let the tools correct the layout and simple mistakes
.venv\Scripts\python -m ruff check --fix .
.venv\Scripts\python -m ruff format .
```

`-n 3` runs three tests at a time. Please don't use more: the site is free and belongs to someone else.

When a test fails, a screenshot and a trace are saved in `test-results`. The trace replays every step:

```powershell
.venv\Scripts\python -m playwright show-trace test-results\<test-folder>\trace.zip
```

## Write your first test

Question: *does a lower rate cost less interest?* Add this at the end of `e2e/test_payment.py`:

```python
@pytest.mark.risk("R2")
def test_a_lower_rate_costs_less_interest(calculator):
    calculator.calculate(Loan(rate=10))
    high = calculator.result()

    calculator.calculate(Loan(rate=5))
    low = calculator.result()

    assert low.interest < high.interest
```

`Loan()` is 10,000 at 10 % for 5 years, so you only write what is different. Run it alone:

```powershell
.venv\Scripts\python -m pytest -k lower_rate
```

Then **make it fail on purpose**: turn `<` into `>` and run it again. A test you have never seen fail may be checking nothing.

## Practise, from easy to hard

| Task | It is good when |
| --- | --- |
| 1. Add a 30-year loan to `test_loans_at_the_edge` | You added one line, and the calculation gave you the expected answer |
| 2. Test the **Clear** button | You decided what should happen to the old result *before* you looked |
| 3. Type `1e5` as the amount | You found which loan is really calculated, and decided if the person should be warned |
| 4. Repay in 5 months, every quarter | You found the fault, and can say which known issue it belongs to |
| 5. In `fixed_time` in `loan_math.py`, change `(growth - 1)` to `growth` | You ran only `checks` and saw which hand-checked numbers catch it. Then you put it back |
| 6. Test **Pay back every day** | You wrote down where your expected value comes from. "The site shows it" is not an answer |

## Read next

- [Test strategy](docs/TEST-STRATEGY.md): the risks, the techniques, the faults we found, and what we leave out
- [Code guide](docs/CODE-GUIDE.md): the principles, weak and better code side by side, and the comment rule

## Problems

| What you see | What to do |
| --- | --- |
| `python` is not recognised | Reinstall Python with **Add python.exe to PATH** ticked, then open a new terminal. |
| `Executable doesn't exist` | The browser is not installed yet. Run the `playwright install chromium` step. |
| `Timeout` while opening the page | calculator.net was slow or is blocked on your network. Open it in a normal browser, then run again. |
| `XPASS(strict)` | Good news: a known fault looks fixed. Try it by hand, then remove the `xfail` line and the row in the strategy. |
| `test_ruff_would_not_change_the_layout` fails | Run the last two commands under [Commands](#commands). |

## Contributing

Fork the repo, make a branch, add a test, run everything, and open a pull request. For questions, [open an issue](https://github.com/Malitthh/pytest-automation/issues).
