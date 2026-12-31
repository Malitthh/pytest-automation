# Code guide

How we write code here, and why. Each idea points to a place where you can see it.

## The principles

| Principle | In plain words | Where to look |
| --- | --- | --- |
| Single responsibility | One file has one reason to change | The page object uses the page, `loan_math` calculates, tests judge |
| Don't repeat yourself | A fact lives in one place | Every address and locator is in `RepaymentCalculatorPage` |
| Dependency injection | A test is given what it needs | The `calculator` fixture in `conftest.py` |
| Immutable data | Data does not change after it is made | `Loan` and `Repayment` are frozen dataclasses |
| Meaningful defaults | A test names only what matters to it | `Loan(rate=-1)` |
| Independent tests | Any test can run alone, in any order | Each test gets its own clean browser context |
| Arrange, act, assert | Prepare, do one thing, check | The blank lines inside the tests |
| Fail fast | Stop early with a clear message | `result()` says what the page shows when there is no result |
| Keep it simple | No layer without a job | There is no base page and no base test, because nothing would go in them |

## Weak and better

The weak examples are from the first version of this repo.

### 1. Read what is there, don't search for what you hope for

```python
# weak: looks for the expected value anywhere on the page
_TOTAL_CELL = "//td[normalize-space()='{value}']"
expect(repayment_page.total_interest_cell(expected)).to_be_visible()
```

```python
# better: reads the whole answer and compares it
assert calculator.result() == fixed_time(loan)
```

The weak check passes when the total and the interest change places, because both values are still somewhere. When it
fails, it only says "not found". The better one shows each figure next to the one you expected.

### 2. Don't copy the answer from the site

```json
{ "loan_amount": 32000, "annual_interest_rate": 6, "years": 5, "expected_monthly": "$618.65" }
```

```python
# better: works it out without the site
payment = loan.amount / count if growth == 1 else loan.amount * (growth - 1) / (1 - growth**-count)
```

Nobody can see where `$618.65` came from. If it was copied from a wrong page, the test protects the mistake. A
calculation of our own found CALC-3, which looks normal until you work it out.

### 3. Never hide an error

```python
# weak
try:
    return self.monthly_pay_row.first.inner_text().strip()
except Exception:
    return "(could not read monthly value)"
```

```python
# better
if not self.result_table.count():
    raise LookupError(f"The page shows no result, only these messages: {self.messages.all_inner_texts()}")
```

The weak code catches everything, a typing mistake too, and the reader starts guessing.

### 4. Check the whole message

```python
# weak: a part of the text is enough, and extra messages are not noticed
return all(self.page.get_by_text(msg, exact=False).first.is_visible() for msg in messages)
```

```python
# better: exactly these messages, and no result
expect(calculator.messages).to_have_text(messages)
expect(calculator.result_table).to_have_count(0)
```

The word "postivie" in CALC-5 was found because one test compared the full sentence.

### 5. Use a fixture, not a parent class

```python
# weak: every test class must inherit this
class BaseTest:
    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        self.page = page
        yield
        page.context.clear_cookies()
```

```python
# better: a test asks for what it needs
def test_an_ordinary_loan(calculator):
```

Playwright already gives each test a new context, so there are no cookies to clear. The class was work without a job.

### 6. Wait for the thing you need

```python
# weak: the form opens with a result on it, so this can read the old answer
self.calculate_button.click()
```

```python
# better: waits until the next page is there
with self.new_answer():
    self.calculate_button.click()
```

A fixed `sleep` would also hide this problem. It is slow on good days and too short on bad ones.

## Known faults

```python
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="CALC-1: the message names a refused installment")
```

- The test asserts what *should* happen. It never accepts the fault as right.
- `strict=True` turns the test red when the fault is fixed, so nobody forgets to clean up.
- `raises=AssertionError` means only the check may fail. A timeout or a missing button is still a real failure.

## Comments

- At most **2 lines**, or **5** at the top of a file or in the text under a class name.
- At most **120 characters** in any line, code too.
- Write **why**: a limit, a trap, an odd answer. The code already says what it does.
- No history, no `TODO`, no switched-off code. Git remembers the old version.

```python
# weak: says what the next line already says
# locators

# better: you could not know this from the code
# The site gives these fields no label (CALC-2), so an id is the only steady way to find them.
```

## What checks these rules

| Rule | Checked by |
| --- | --- |
| Line length, `TODO`, switched-off code, likely bugs | Ruff, with the rules in `ruff.toml` |
| Layout | `ruff format` |
| Comment length | `src/utils/code_rules.py` |
| Every test has a risk, every risk has a test | `checks/test_repo_rules.py` |
| Every expected failure is in the strategy | `checks/test_repo_rules.py` |

They are all part of the test run, so one command is enough. To run only these, without a browser:

```
python -m pytest checks
```

GitHub runs them for every pull request. A rule that only lives in a document is soon forgotten.
