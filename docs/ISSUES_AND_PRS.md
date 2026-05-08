# Issues, Pull Requests & Reviews — step-by-step guide

This document walks through every issue and PR for this project exactly as you should create them on GitHub. Copy-paste the content directly.

---

## Labels to create first

Go to your repo → Issues → Labels → New label, and create these:

| Label name   | Color   | Description                    |
|--------------|---------|--------------------------------|
| `setup`      | #0075ca | Repo initialisation tasks      |
| `feature`    | #0e8a16 | New functionality               |
| `bug`        | #d73a4a | Something is broken            |
| `enhancement`| #e4e669 | Improvement to existing code   |
| `design`     | #7057ff | Architecture / schema decision |
| `tests`      | #008672 | Test coverage                  |

---

## PHASE 1 — Setup

---

### Issue #1 — Initialise repo with README and project structure

**Labels:** `setup`
**Assignee:** yourself

**Title:**
```
Initialise repo with README and project structure
```

**Body:**
```markdown
## Goal
Set up the foundational files so the project is ready to develop.

## Tasks
- [ ] Create `README.md` with project description and usage examples
- [ ] Create `tracker.py` (empty, with a module docstring)
- [ ] Create `expenses.json` with an empty array `[]`
- [ ] Create `requirements.txt` listing `pytest`
- [ ] Create `.gitignore` (Python template)
- [ ] Create `tests/` folder with empty `__init__.py`

## Definition of done
Running `python tracker.py --help` should not error (argparse setup exists).
```

---

### Issue #2 — Design the JSON data schema

**Labels:** `design`
**Assignee:** yourself

**Title:**
```
Design the JSON data schema for expenses
```

**Body:**
```markdown
## Goal
Agree on the shape of each expense object before writing any storage code. Getting this right early avoids painful migrations later.

## Proposed schema
```json
{
  "id": 1,
  "date": "2025-05-08",
  "description": "Coffee",
  "amount": 2.50,
  "category": "food"
}
```

## Questions to resolve
- Should `date` be entry date (auto) or user-supplied? → **auto (today)**
- Should `amount` be stored as float or string? → **float, rounded to 2dp**
- Should `category` be an enum or free text? → **free text, lowercased**

## Tasks
- [ ] Document the schema in `README.md` (the Data schema section)
- [ ] Close this issue once schema is merged
```

---

## PHASE 2 — Core features

---

### Issue #3 — Implement `add` command

**Labels:** `feature`
**Assignee:** yourself

**Title:**
```
Implement `add` command
```

**Body:**
```markdown
## Goal
Allow users to record a new expense from the terminal.

## Acceptance criteria
- [ ] `python tracker.py add "Coffee" 2.50 --category food` adds an entry to `expenses.json`
- [ ] `id` is auto-incremented (max existing id + 1)
- [ ] `date` is set to today automatically
- [ ] `category` defaults to `"general"` if `--category` is not provided
- [ ] A confirmation line is printed: `Added expense #1: Coffee — $2.50 [food]`
- [ ] Negative amounts and non-numeric values are rejected with a helpful message (not a Python traceback)

## Example output
```
$ python tracker.py add "Coffee" 2.50 --category food
Added expense #1: Coffee — $2.50 [food]
```

## Notes
Use `argparse` subcommand. Amount validation goes in a custom `type=` function so the error message is friendly.
```

---

### Issue #4 — Implement `list` command with optional month filter

**Labels:** `feature`
**Assignee:** yourself

**Title:**
```
Implement `list` command with optional month filter
```

**Body:**
```markdown
## Goal
Let users see their expenses in a readable table, with an optional filter by month.

## Acceptance criteria
- [ ] `python tracker.py list` prints all expenses as a table
- [ ] `python tracker.py list --month 2025-05` shows only expenses from May 2025
- [ ] Table has columns: ID, Date, Category, Description, Amount
- [ ] Total is shown at the bottom
- [ ] If no expenses match, a friendly message is shown instead of an empty table

## Example output
```
ID    Date          Category      Description                   Amount
----------------------------------------------------------------------
1     2025-05-08    food          Coffee                         $2.50
2     2025-05-08    transport     Bus ticket                     $1.20
----------------------------------------------------------------------
Total                                                            $3.70
```
```

---

### Issue #5 — Implement `summary` command

**Labels:** `feature`
**Assignee:** yourself

**Title:**
```
Implement `summary` command
```

**Body:**
```markdown
## Goal
Give users a quick overview of their spending: total, category breakdown, and highest spend day.

## Acceptance criteria
- [ ] `python tracker.py summary` shows overall stats
- [ ] `python tracker.py summary --month 2025-05` scopes to one month
- [ ] Category breakdown is sorted by spend (highest first)
- [ ] A simple ASCII bar chart is shown per category (proportional to total)
- [ ] The highest-spend day is highlighted

## Example output
```
Summary (2025-05)
========================================
Total spent:     $48.70
Total entries:   6

By category:
  food           $  18.50  ####
  transport      $  14.20  ###
  utilities      $  12.00  ##
  general        $   4.00  #

Highest spend day: 2025-05-06 ($20.00)
```
```

---

### Issue #6 — Implement `delete` command

**Labels:** `feature`
**Assignee:** yourself

**Title:**
```
Implement `delete` command
```

**Body:**
```markdown
## Goal
Allow users to remove a mistaken or duplicate entry by its ID.

## Acceptance criteria
- [ ] `python tracker.py delete 3` removes the expense with `id == 3`
- [ ] Prints confirmation: `Deleted expense #3: Coffee`
- [ ] If the ID doesn't exist, print an error and exit with code 1
- [ ] The remaining expenses keep their original IDs (no re-numbering)

## Example
```
$ python tracker.py delete 3
Deleted expense #3: Coffee

$ python tracker.py delete 99
Error: No expense found with ID 99.
```
```

---

## PHASE 3 — Bugs & improvements

---

### Issue #7 — Bug: app crashes if expenses.json is missing

**Labels:** `bug`
**Assignee:** yourself

**Title:**
```
Bug: app crashes with FileNotFoundError if expenses.json is missing
```

**Body:**
```markdown
## Bug description
If a user clones the repo and deletes `expenses.json` (or runs the app for the first time without it), every command crashes:

```
FileNotFoundError: [Errno 2] No such file or directory: 'expenses.json'
```

## Steps to reproduce
1. Delete `expenses.json`
2. Run `python tracker.py list`
3. See traceback

## Expected behaviour
The app should silently create `expenses.json` with `[]` on first run and continue normally.

## Fix
In `load_expenses()`, check if the file exists. If not, call `save_expenses([])` first.
```

---

### Issue #8 — Add input validation for amount

**Labels:** `enhancement`
**Assignee:** yourself

**Title:**
```
Add input validation: reject negative amounts and non-numeric input
```

**Body:**
```markdown
## Problem
Running `python tracker.py add "Coffee" -5` or `python tracker.py add "Coffee" abc` produces a raw Python error that is confusing for users.

## Goal
Show a friendly, one-line error message.

## Acceptance criteria
- [ ] Negative numbers rejected: `Error: Amount must be greater than 0, got: -5`
- [ ] Non-numeric input rejected: `Error: Amount must be a number, got: 'abc'`
- [ ] Zero rejected
- [ ] Validation lives in `validate_amount()` function used as `type=` in argparse
- [ ] Unit tests cover all three invalid cases

## Expected output
```
$ python tracker.py add "Coffee" -5
tracker.py add: error: argument amount: Amount must be greater than 0, got: -5
```
```

---

### Issue #9 — Export expenses to CSV

**Labels:** `enhancement`
**Assignee:** yourself

**Title:**
```
Add `export` command to save expenses as CSV
```

**Body:**
```markdown
## Goal
Let users export their data to a CSV file they can open in Excel or Google Sheets.

## Acceptance criteria
- [ ] `python tracker.py export` writes to `expenses.csv`
- [ ] `python tracker.py export --out may-2025.csv` writes to a custom filename
- [ ] CSV has a header row: `id,date,description,amount,category`
- [ ] Uses Python's built-in `csv` module (no third-party dependencies)
- [ ] Prints: `Exported 12 expense(s) to expenses.csv`
- [ ] If there are no expenses, prints: `Nothing to export.`
```

---

## PULL REQUESTS

---

### PR #1 — feat: repo setup, schema, and add command

**Branch:** `feat/setup-and-add`
**Closes:** #1, #2, #3

**Title:**
```
feat: repo setup, JSON schema, and add command
```

**Description:**
```markdown
## What this PR does
Sets up the project from scratch and implements the first working command.

## Changes
- `README.md` — full documentation including data schema
- `tracker.py` — argparse skeleton, `load_expenses`, `save_expenses`, `generate_id`, `validate_amount`, `cmd_add`
- `expenses.json` — empty seed file
- `requirements.txt`, `.gitignore`
- `tests/test_tracker.py` — tests for `load`, `save`, `generate_id`, `validate_amount`, `cmd_add`

## How to test manually
```bash
python tracker.py add "Coffee" 2.50 --category food
python tracker.py add "Bus" 1.20 --category transport
cat expenses.json
```

## Checklist
- [x] Code works manually
- [x] Tests pass (`python -m pytest tests/ -v`)
- [x] README updated

Closes #1
Closes #2
Closes #3
```

---

**Reviewer instructions for PR #1:**

When reviewing this PR, leave these comments to practice the workflow:

1. **Inline comment** on `generate_id`:
   > What happens if two expenses are added at the exact same second in a multi-user scenario? IDs are based on max+1 which is fine for single-user local use — worth a note in the docstring.

2. **Inline comment** on `validate_amount`:
   > Should we also cap the maximum amount? e.g. someone typing `99999999` is probably a typo. Not a blocker — could be a follow-up issue.

3. **Submit as: Approved** with summary:
   > Schema is clean and extensible. `validate_amount` as a type= function is the right pattern. Left two non-blocking comments. Good to merge.

---

### PR #2 — feat: list and summary commands

**Branch:** `feat/list-and-summary`
**Closes:** #4, #5

**Title:**
```
feat: list and summary commands
```

**Description:**
```markdown
## What this PR does
Adds the two read commands: `list` (tabular view) and `summary` (spending overview with category breakdown).

## Changes
- `tracker.py` — `print_table`, `format_row`, `cmd_list`, `cmd_summary`
- `tests/test_tracker.py` — tests for `cmd_list` (all + month filter), `cmd_summary`

## How to test manually
```bash
python tracker.py add "Coffee" 2.50 --category food
python tracker.py add "Bus" 1.20 --category transport
python tracker.py add "Rent" 400.00 --category housing
python tracker.py list
python tracker.py list --month 2025-05
python tracker.py summary
python tracker.py summary --month 2025-05
```

## Checklist
- [x] Month filter works at month boundary (Apr vs May)
- [x] Empty state handled gracefully
- [x] Tests pass

Closes #4
Closes #5
```

---

**Reviewer instructions for PR #2:**

1. **Request changes** with this inline comment on the month filter line:
   > The filter uses `e["date"].startswith(args.month)`. This works for `2025-05` but would also match `2025-050` if someone typed that. Not a real risk here, but consider an exact prefix match with a length check or `datetime.strptime`. Not a blocker — can be a follow-up.

2. After the author acknowledges (you can acknowledge it yourself):
   **Submit as: Approved**
   > `summary` output is clear and the category bar chart is a nice touch. Month filter works correctly for all tested cases. The edge case I flagged is theoretical — fine to merge.

---

### PR #3 — fix: graceful missing file + input validation + delete + export

**Branch:** `fix/validation-and-delete`
**Closes:** #6, #7, #8, #9

**Title:**
```
fix: graceful file handling, input validation, delete, and export
```

**Description:**
```markdown
## What this PR does
Closes out the remaining issues: fixing the crash on missing file, hardening input validation, and adding the delete and export commands.

## Changes
- `tracker.py` — `load_expenses` creates file if missing, `cmd_delete`, `cmd_export`
- `tests/test_tracker.py` — tests for all four areas
- `README.md` — updated with delete and export usage

## How to test manually
```bash
# Test missing file handling
rm expenses.json
python tracker.py list   # should not crash

# Test validation
python tracker.py add "x" -5        # rejected
python tracker.py add "x" abc       # rejected

# Test delete
python tracker.py add "Coffee" 2.50 --category food
python tracker.py delete 1
python tracker.py list              # should be empty

# Test export
python tracker.py add "Coffee" 2.50 --category food
python tracker.py export
cat expenses.csv
```

## Checklist
- [x] No crash on missing `expenses.json`
- [x] Friendly error messages for bad input
- [x] Delete confirms and exits 1 on missing ID
- [x] Export writes valid CSV
- [x] All tests pass

Closes #6
Closes #7
Closes #8
Closes #9
```

---

**Reviewer instructions for PR #3:**

1. **Inline comment** on `cmd_delete` exit:
   > Good use of `sys.exit(1)` — this is the correct way to signal failure to shell scripts. Consider also printing to `stderr` with `print(..., file=sys.stderr)` so the error doesn't pollute stdout pipelines.

2. **Inline comment** on `cmd_export`:
   > Should we offer a `--month` filter here too, so users can export just one month? Could be a follow-up issue rather than blocking this PR.

3. **Submit as: Approved**
   > All four issues resolved cleanly. The missing-file fix is exactly right — create on first load, not on import. Validation messages are user-friendly. Two optional follow-ups left as comments — not blocking. Ship it.

---

## After all PRs are merged — what you've practiced

| GitHub feature | Where you used it |
|---|---|
| Opening an issue with a body, label, assignee | All 9 issues |
| Linking a PR to close an issue automatically | Every PR (`Closes #N`) |
| Inline code review comment | PR #1, #2, #3 |
| Requesting changes | PR #2 |
| Approving a PR with a summary review | All PRs |
| Working on a branch and pushing | Every PR |
| Merging a PR (PR closes → linked issues close) | All PRs |
