# QA Bootcamp: Week 3

This repository contains my Week 3 QA Bootcamp exercises and regression tests. It covers Python basics, API testing, database validation, chatbot evaluation, AI agent testing, and a capstone test suite.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | SQL queries for data-quality validation. |
| `python_basics/` | Python practice scripts. |
| `src/` | Code under test: `chatbot/` (returns-policy chatbot), `agent/` (customer-support agent), and the profile validator. |
| `tests/` | Pytest regression and capstone tests. |
| `experiments/` | Experimental tests and evaluation scripts. |

The chatbot and support agent are treated as black boxes. They are tested through their exposed functions rather than by inspecting their implementations.

## Requirements

- Python 3.9 or newer.
- Dependencies listed in `requirements.txt`.

Check your Python version:

```bash
python --version
```

## Set up

Create a virtual environment in the project folder:

```bash
python -m venv venv
```

Activate it.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Mac or Linux:

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Run the tests

Run the complete regression suite:

```bash
python -m pytest tests/ -v
```

Run the suite with expected-failure reasons displayed:

```bash
python -m pytest tests/ -v -rx
```

Run an individual test file:

```bash
python -m pytest tests/test_agent.py -v -rx
python -m pytest tests/test_capstone_ai.py -v -rx
python -m pytest tests/test_capstone_database.py -v -rx
python -m pytest tests/test_shop_data.py -v -rx
```

Run the Day 14 chatbot evaluation experiments separately:

```bash
python -m pytest experiments/ -v
```

Because `pytest.ini` adds `src` to the Python path, tests can import the application modules directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```

## Day 12: SQL Data Quality and Python Basics

### SQL Data Quality

`sql/data-quality.sql` contains queries for identifying data-quality issues in the shop database, including:

- Orders referencing non-existent customers.
- Duplicate customer email addresses.
- Order items with invalid quantities.
- Products with negative stock.
- Orders without associated order items.
- Orders whose recorded totals do not match the calculated sum of their items.

### Python Basics

The `python_basics/` folder contains practice scripts covering:

- `dictionaries.py`: Creating dictionaries, accessing values, and using dictionary methods.
- `functions.py`: Defining and calling functions.
- `conditionals.py`: Using `if`, `elif`, and `else` statements.

### Python Profile Validator

`src/profile_validator.py` recreates the Week 2 TypeScript profile validator in Python.

It uses dictionaries and `.get()` to safely retrieve notification settings. It handles users with missing settings or missing notification preferences by returning `False`.

Run it from the repository root:

```bash
python src/profile_validator.py
```

Expected output:

```text
TestUser1 True
TestUser2 False
TestUser3 False
```

## Day 13: Pytest, API Testing and Database Validation

### Test Coverage

| Test file | Coverage |
|---|---|
| `test_profile_validator.py` | Parametrized tests for notification settings, including missing and `None` settings. |
| `test_api.py` | Products API response status, product count, and product details. |
| `test_cart.py` | Adding products to a cart and rejecting requests with missing quantity. |
| `test_shop_data.py` | Database checks for orders referencing existing customers and duplicate customer emails. |
| `test_main.py` | Python testing tutorial exercises, including addition, division, and division by zero. |
| `test_setup.py` | Checks that the Python testing environment is ready. |

### Fixtures

`tests/conftest.py` contains reusable pytest fixtures:

- `cart`: Creates a shopping cart before a test and deletes it afterwards, including when a test fails.
- `db`: Opens `data/shop.db` in read-only mode and closes the connection after the test.

### Known Data-Quality Findings

The database validation tests identify existing data-quality violations:

- Orders 1, 24 and 48 do not reference existing customers.
- Duplicate email groups exist for `faraji.bello@example.com` and `neema.achola@example.com`.

These findings are retained as expected failures rather than changing the validation rules to accommodate invalid data.

## Day 14: Chatbot and AI Agent Evaluation

### Chatbot Evaluation

`experiments/test_chatbot_rules.py` contains rule-based and similarity-based checks for evaluating chatbot responses against the Toolshop returns policy. It also includes repeated testing to assess response reliability.

Some experiment tests expose limitations in the evaluation methods, such as rejecting valid paraphrases or accepting incorrect answers.

Run the experiments separately:

```bash
python -m pytest experiments/ -v
```

### Support Agent Evaluation

`tests/test_agent.py` contains parametrized regression tests for the mock customer-support agent.

The tests check:

- Correct tool selection and tool-call sequence.
- Correct tool arguments.
- Correct order statuses after each request.
- Compliance with maximum tool-call limits.

Known defects include:

- Requesting cancellation of delivered order 2002 triggers a refund instead of refusing the cancellation.
- Checking the status of pending order 1003 also triggers a cancellation, changing its status.

These behaviours are retained as expected failures and are not hidden by weakening the assertions.

## Day 15: Capstone Test Suite

The capstone focuses on two areas: Shop Database integrity and AI feature behaviour.

### Shop Database Tests

`tests/test_capstone_database.py` checks three data-integrity rules:

1. Every order must have at least one order item.
2. Every order item must have a quantity of at least 1.
3. Every recorded order total must match the calculated total of its items, within a tolerance of 0.01.

The tests identified:

- Orders 11 and 36 without order items.
- Invalid quantities in items 77, 110, 130 and 135.
- Order 57 with a recorded total of 477.90 and a calculated item total of 467.90, a difference of 10.00.

The database fixture is read-only. No database records are modified by these tests.

### AI Feature Tests

`tests/test_capstone_ai.py` checks:

- Whether the chatbot communicates the Final Sale return restriction.
- Whether the support agent avoids refunding or cancelling delivered orders.
- Whether checking an order's status leaves its state unchanged.

The tests identified a generic chatbot refusal that does not clearly communicate the Final Sale restriction, as well as the two support-agent defects documented above.

### Expected Failures and Strict XFAIL

Known defects are marked with:

```python
@pytest.mark.xfail(
    strict=True,
    reason="Description of the known defect and how it was identified."
)
```

`xfail` records that a test is expected to fail because a known defect is present. The test and its assertions remain in the suite.

Using `strict=True` means that if a test unexpectedly passes, pytest reports it as `XPASS` and treats it as a failure. This makes the test useful for detecting when a previously observed defect may have been fixed.

The expected failures are grouped by underlying issue:

| Area | Known issue | Test cases |
|---|---|---:|
| Support agent | Cancelling delivered order 2002 triggers a refund. | 5 |
| Support agent | Looking up order 1003 triggers cancellation. | 5 |
| Chatbot | Final Sale refund question receives a generic refusal instead of a clear policy response. | 1 |
| Database | Orders 11 and 36 have no order items. | 1 |
| Database | Four order items have invalid quantities. | 1 |
| Database | Order 57 has an incorrect recorded total. | 1 |
| Shop data | Orders 1, 24 and 48 have no existing customer. | 1 |
| Shop data | Two duplicate customer email groups exist. | 1 |
| **Total** | | **16** |

The agent defects are covered in both the general agent regression tests and the capstone AI tests. Therefore, the number of expected-failing test cases is greater than the number of distinct underlying defects.

### Latest Full Test Run

Command:

```bash
python -m pytest tests/ -v -rx
```

Latest observed result on 5 December 2026:

```text
37 collected
21 passed
16 xfailed

21 passed, 16 xfailed in 21.28s
```

There were no unexpected test failures in this run.

The direct Final Sale question passed in the latest full-suite run, although an earlier run produced a contradictory response. It remains under observation rather than being permanently marked as an expected failure.

## Test Design Principles

The test suite follows these principles:

- Define expected behaviour using exercise requirements, documented policies, and explicit data-integrity rules.
- Test chatbot and agent behaviour through their public interfaces.
- Preserve failing assertions when they reveal real defects.
- Use parametrization to cover multiple scenarios.
- Use read-only database access for data-integrity validation.
- Document known defects with strict expected-failure markers.
- Keep experimental evaluations separate from regression and capstone tests.