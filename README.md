# pytest-automation

Browser tests in Python with [Playwright](https://playwright.dev/python/) and [pytest](https://docs.pytest.org), for the [repayment calculator on calculator.net](https://www.calculator.net/repayment-calculator.html). It shows page objects, fixtures, test data in JSON, markers and an HTML report.

## What you need

- [Python 3.10 or newer](https://www.python.org/downloads/). On Windows, tick **Add python.exe to PATH** in the installer
- [Git](https://git-scm.com/downloads)
- Any editor, for example [Visual Studio Code](https://code.visualstudio.com) with the Python extension

## Quick start

Windows (PowerShell):

```powershell
git clone https://github.com/Malitthh/pytest-automation.git
cd pytest-automation
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium
.venv\Scripts\python -m pytest
```

macOS / Linux:

```bash
git clone https://github.com/Malitthh/pytest-automation.git
cd pytest-automation
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest
```

You should see `13 passed`. Then open `reports/report.html` in a browser.

## Project layout

```
conftest.py                              opens the calculator for each test
pytest.ini                               address, markers and report settings
src/pages/repayment_calculator_page.py   where things are on the page
src/test_data/repayment_calculator.json  inputs and expected results
src/utils/data_loader.py                 turns the JSON into test cases
src/utils/loan_math.py                   works out the payment without the site
e2e/test_repayment_calculator.py         the tests
```

The page object knows where the boxes and buttons are, and the tests decide what is correct. If the site changes a button, you fix one line.

## Other ways to run

Use the same `.venv` Python as above. On macOS and Linux write `.venv/bin/python`.

```powershell
# watch the browser, slowed down
.venv\Scripts\python -m pytest --headed --slowmo 500

# only one group: smoke, edge or negative
.venv\Scripts\python -m pytest -m smoke

# one case by name
.venv\Scripts\python -m pytest -k no_interest
```

When a test fails, a screenshot and a trace are saved in `test-results`. Open the trace to step through what happened:

```powershell
.venv\Scripts\python -m playwright show-trace test-results\<test-folder>\trace.zip
```

## Add your own test

Most new cases need no code. Add this to the `fixed_time` list in `src/test_data/repayment_calculator.json`, with a comma after the case before it:

```json
{
  "id": "my_first_case",
  "input": { "loan_amount": 6000, "interest_rate": 0, "years": 1 },
  "monthly": "$500.00",
  "total": "$6,000.00",
  "interest": "$0.00"
}
```

Run it with `-k my_first_case`.

## Practise

1. Add a case with a negative interest rate. Which message do you expect?
2. Change one expected amount to a wrong value, run the tests, and find the cause from the trace.
3. Test the **Clear** button.
4. Choose a different "Pay back" option, such as every week, and check the result.
5. Run the tests in Firefox: install it with `playwright install firefox`, then add `--browser firefox`.

## Problems

| What you see | What to do |
| --- | --- |
| `python` is not recognised | Reinstall Python with **Add python.exe to PATH** ticked, then open a new terminal. |
| `Executable doesn't exist` | The browser isn't installed yet. Run the `playwright install chromium` step. |
| Timeout on the first page | calculator.net was slow or blocked on your network. Open it in a normal browser, then run again. |

## Contributing

Fork the repo, make a branch, add a test, check that everything passes, and open a pull request. For questions, [open an issue](https://github.com/Malitthh/pytest-automation/issues).
