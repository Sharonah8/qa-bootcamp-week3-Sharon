
# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest regression tests. |
| `experiments/` | Experimental tests and evaluation scripts. |

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

Run the regression tests in `tests/`:

```bash
pytest
```

Run the Day 14 chatbot evaluation experiments:

```bash
pytest experiments/
```

Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```

## Day 12: SQL Data Quality and Python Basics

### SQL Data Quality

`sql/data-quality.sql` contains SQL queries to identify data-quality issues in the shop database, including:

- Orders referencing non-existent customers.
- Duplicate customer email addresses.
- Order items with invalid quantities.
- Products with negative stock.
- Orders without associated order items.

It also includes a stretch query to identify orders whose recorded totals do not match the calculated sum of their items.

### Python Basics

The `python_basics/` folder contains practice scripts covering:

- `dictionaries.py`: Creating dictionaries, accessing values, and using dictionary methods.
- `functions.py`: Defining and calling functions.
- `conditionals.py`: Using `if`, `elif`, and `else` statements.

### Python Profile Validator

`src/profile_validator.py` recreates the Week 2 TypeScript profile validator in Python.

It uses dictionaries and the `.get()` method to safely retrieve notification settings. It handles users with missing settings or missing notification preferences by returning `False`.

To run the validator from the repository root:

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

### Running the Tests

Activate the virtual environment, install the project dependencies, and run the full test suite:

```bash
python -m pytest -v
```

To run individual test files:

```bash
python -m pytest tests/test_profile_validator.py -v
python -m pytest tests/test_api.py -v
python -m pytest tests/test_cart.py -v
python -m pytest tests/test_shop_data.py -v
```

### Test Coverage

| Test file | Coverage |
|---|---|
| `test_profile_validator.py` | Parametrized tests for notification settings, including missing and `None` settings. |
| `test_api.py` | Products API response status, product count, and product details. |
| `test_cart.py` | Adding products to a cart and rejecting requests with missing quantity. |
| `test_shop_data.py` | Database checks for orders referencing existing customers and duplicate customer emails. |
| `test_main.py` | Python testing tutorial exercises. |
| `test_setup.py` | Checks that the Python testing environment is ready. |

### Fixtures

`tests/conftest.py` contains reusable pytest fixtures:

- `cart`: Creates a shopping cart before a test and deletes it afterwards, including when a test fails.
- `db`: Opens `data/shop.db` in read-only mode and closes the connection after the test.

### Expected Data-Quality Findings

The two tests in `test_shop_data.py` may fail because the existing database contains data-quality violations:

- Three orders reference customer IDs that do not exist.
- Two customer email addresses are duplicated.

These failures are intentional findings from the validation rules. They indicate existing database data problems rather than incorrect test assertions.

## Day 14: Chatbot and AI Agent Evaluation

### Chatbot Evaluation

`experiments/test_chatbot_rules.py` contains rule-based and similarity-based checks for evaluating chatbot responses against the Toolshop returns policy. It also includes repeated testing to assess response reliability.

Some experiment tests intentionally fail because they expose limitations in the evaluation methods, such as rejecting valid paraphrases or accepting incorrect answers.

Run the experiments with:

```bash
pytest experiments/
```

### Support Agent Evaluation

`tests/test_agent.py` contains parametrized regression tests for the mock customer-support agent.

The tests check:

- Correct tool selection and tool-call sequence.
- Correct tool arguments, including refund amounts.
- Correct order statuses after each request.
- Compliance with maximum tool-call limits.

Some agent tests intentionally fail because they expose defects in the mock agent, including inappropriate refunds or cancellations and incorrect tool arguments. These failures are retained as evidence of the defects identified during testing.

Run the agent tests with:

```bash
python -m pytest tests/test_agent.py -v
```
