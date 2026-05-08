# expense-tracker-cli

A command-line tool to log, list, and summarise your personal expenses. Data is stored locally in a JSON file — no account or internet needed.

---

## Features

- Add expenses with a description, amount, and category
- List all expenses or filter by month
- View a spending summary with category breakdown
- Delete an expense by ID
- Export everything to CSV

---

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/expense-tracker-cli.git
cd expense-tracker-cli
pip install -r requirements.txt
```

No third-party packages are required for the core app — `requirements.txt` only lists `pytest` for running tests.

---

## Usage

### Add an expense

```bash
python tracker.py add "Coffee" 2.50 --category food
python tracker.py add "Bus ticket" 1.20 --category transport
python tracker.py add "Electricity bill" 45.00 --category utilities
```

### List expenses

```bash
# all expenses
python tracker.py list

# filter by month (YYYY-MM)
python tracker.py list --month 2025-05
```

### Summary

```bash
# full summary
python tracker.py summary

# monthly summary
python tracker.py summary --month 2025-05
```

### Delete an expense

```bash
python tracker.py delete 3
```

### Export to CSV

```bash
python tracker.py export
python tracker.py export --out may-2025.csv
```

---

## Data schema

Expenses are stored in `expenses.json` in the project root. Each expense is a JSON object:

```json
{
  "id": 1,
  "date": "2025-05-08",
  "description": "Coffee",
  "amount": 2.50,
  "category": "food"
}
```

| Field | Type | Description |
|---|---|---|
| `id` | integer | Auto-incrementing unique ID |
| `date` | string | ISO date of entry (YYYY-MM-DD) |
| `description` | string | Short label for the expense |
| `amount` | float | Positive number, rounded to 2 decimal places |
| `category` | string | Lowercase tag, e.g. `food`, `transport`, `utilities` |

---

## Running tests

```bash
python -m pytest tests/ -v
```

---

## Project structure

```
expense-tracker-cli/
├── tracker.py            # main application
├── expenses.json         # auto-created on first run
├── requirements.txt
├── README.md
├── .gitignore
├── tests/
│   └── test_tracker.py
└── docs/
    └── ISSUES_AND_PRS.md
```

---

## Contributing

1. Open or pick an Issue
2. Create a branch: `git checkout -b feat/your-feature`
3. Make your changes and write/update tests
4. Open a Pull Request — reference the issue with `Closes #N`
5. Request a review and address feedback

---

## License

MIT
