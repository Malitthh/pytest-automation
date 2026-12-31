# Test strategy

What we test in the repayment calculator, why, and what we leave out.

## Who depends on it

- **A borrower** compares loans before signing one. They need the payment and the total to be right.
- **Someone with a debt** asks how long it takes to pay it off with the money they have each month.
- **A partner or an adviser** opens the link they were sent. They need to see the same loan and the same answer.

Nobody gets an error when a figure is wrong. They sign the wrong loan. That is why most tests here compare figures.

## Risks

We start from what could hurt these people, then choose tests. High risks get more tests.

| Risk | What could go wrong | How bad | Tests |
| --- | --- | --- | --- |
| R1 | The payment is wrong, so the loan does not fit the budget | High | `test_payment.py` |
| R2 | The total or the interest is wrong, so the wrong loan looks cheaper | High | `test_payment.py` |
| R3 | The installment plan is wrong: number of payments or their cost | High | `test_installment.py` |
| R4 | Nonsense is accepted and gets an answer that looks real | High | `test_refusals.py`, `test_shared_link.py` |
| R5 | A message is missing, unclear or wrong, so the person cannot correct the form | Medium | `test_refusals.py`, `test_installment.py` |
| R6 | People with a keyboard, a phone or a screen reader cannot use it | Medium | `test_access.py` |
| R7 | A shared link shows another loan or another answer | Medium | `test_shared_link.py` |

Every test in `e2e` carries its risks as a marker, so you can run one risk: `python -m pytest --risk R3`.
`checks/test_repo_rules.py` fails if a test has no risk, or if this table and the tests name different risks.

## How we know what is right

A test that copies its expected value from the site only proves that the site has not changed. So:

1. `src/utils/loan_math.py` works out each loan without the site.
2. `checks/test_loan_math.py` proves that calculation with numbers you can check by hand. It needs no internet.
3. The tests in `e2e` compare the site with it.

One ordinary loan has its figures written out in `test_an_ordinary_loan`. If the calculation and the site ever broke in
the same way, that test would still notice.

## Levels

| Level | Folder | Needs | Answers |
| --- | --- | --- | --- |
| Checks | `checks` | Nothing, takes seconds | Is our own calculation right? Does the code follow the rules? |
| Product | `e2e` | Browser and internet | Is the calculator right for the people who use it? |

## Techniques, each with one example

| Technique | Plain meaning | Example here |
| --- | --- | --- |
| Equivalence classes | Test one value from each group that behaves the same | Amount: empty, zero, negative |
| Boundary values | Test at the edge, because that is where bugs sit | One payment, no interest, an installment one cent above the interest |
| Decision table | Test combinations of conditions | Compounding × payback |
| Relations | Something that must always hold, whatever the figures are | A longer loan costs less each month and more in the end |
| Error guessing | Try what usually goes wrong | `$10,000` typed as money, a link with a changed rate |

There are 9 ways to compound and 8 ways to pay back, so 72 combinations. We run 9 of them. Every way to compound
appears once, always with a *different* rhythm of paying back, because the bugs sit in the conversion between the two.

## Known issues in the calculator

These are real faults, written the way you would report them. Each has a test that says what *should* happen, marked
`xfail(strict=True)`: it counts as expected while the fault is there, and turns red when the fault is fixed.

| Id | What we did | What happened | What should happen |
| --- | --- | --- | --- |
| CALC-1 | Loan of $10,000 at 10 %, installment $83.33 | Refused: "You need to pay at least $83.33 every month." | $83.33 is accepted, or the message says $83.34 |
| CALC-2 | Read the form with a screen reader | Amount, rate, both lists, years, months and installment have no name | Each field has a label (WCAG 1.3.1 and 4.1.2) |
| CALC-3 | Loan of $10,000 at 10 %, installment $20,000 | 1 payment, total $10,062.59 | $10,083.33, a full month of interest. The site shows this itself for a fixed time of 1 month |
| CALC-4 | Loan of $10,000 at 10 % for 6 months, pay back every year | 1 payment of $21,557.66, total $10,778.83 | One payment is the same as the total, or the input is refused |
| CALC-5 | Fixed installment, left empty | "Please provide a postivie payback amount." | "positive" |

CALC-4 is the one to fix first: it asks for twice the money. CALC-3 also makes every installment plan a few cents too
low, because the last payment is counted as part of a month. The plan tests therefore allow ten cents on the total.

## What we do not test, and why

- **Pay back every day.** The site counts 1,827 payments in 5 years, but its total fits 1,826.25. We found no rule that says
  which is right, so any expected value would be a guess.
- **Load and security.** The site belongs to someone else. Both need the owner's permission.
- **The other calculators, the menu, the adverts and the chart.** They do not change the answer.
- **How it looks.** We check that a phone needs no sideways scrolling. Colours and spacing need a person.
- **Other browsers.** The answer is worked out on the server, so another browser would seldom show another figure.

## When is it good enough?

- `python -m pytest -n 3` has no failures, and every expected failure has a row in the table above.
- A failure is explained before anyone runs the tests again. Running until it is green hides bugs.
