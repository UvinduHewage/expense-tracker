"""
expense-tracker-cli — track your personal expenses from the terminal.

Usage:
    python tracker.py add "Coffee" 2.50 --category food
    python tracker.py list
    python tracker.py list --month 2025-05
    python tracker.py summary
    python tracker.py summary --month 2025-05
    python tracker.py delete <id>
    python tracker.py export --out expenses.csv
"""

import argparse
import json
import csv
import os
import sys
from datetime import datetime

DATA_FILE = "expenses.json"


# ── helpers ──────────────────────────────────────────────────────────────────

def load_expenses():
    """Load expenses from JSON file. Create file if it doesn't exist."""
    if not os.path.exists(DATA_FILE):
        save_expenses([])
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_expenses(expenses):
    """Save expenses list to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=2)


def generate_id(expenses):
    """Generate a unique integer ID (max existing + 1)."""
    if not expenses:
        return 1
    return max(e["id"] for e in expenses) + 1


def validate_amount(value):
    """Validate that amount is a positive number."""
    try:
        amount = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"Amount must be a number, got: '{value}'"
        )
    if amount <= 0:
        raise argparse.ArgumentTypeError(
            f"Amount must be greater than 0, got: {amount}"
        )
    return round(amount, 2)


def format_row(expense):
    """Format a single expense as a readable table row."""
    return (
        f"{expense['id']:<6}"
        f"{expense['date']:<14}"
        f"{expense['category']:<14}"
        f"{expense['description']:<30}"
        f"${expense['amount']:>8.2f}"
    )


def print_table(expenses):
    """Print expenses in a formatted table."""
    if not expenses:
        print("No expenses found.")
        return
    header = f"{'ID':<6}{'Date':<14}{'Category':<14}{'Description':<30}{'Amount':>9}"
    separator = "-" * len(header)
    print(header)
    print(separator)
    for e in expenses:
        print(format_row(e))
    print(separator)
    total = sum(e["amount"] for e in expenses)
    print(f"{'Total':<64}${total:>8.2f}")


# ── commands ──────────────────────────────────────────────────────────────────

def cmd_add(args):
    """Add a new expense."""
    expenses = load_expenses()
    expense = {
        "id": generate_id(expenses),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "description": args.description,
        "amount": args.amount,
        "category": args.category.lower(),
    }
    expenses.append(expense)
    save_expenses(expenses)
    print(f"Added expense #{expense['id']}: {expense['description']} — ${expense['amount']:.2f} [{expense['category']}]")


def cmd_list(args):
    """List all expenses, optionally filtered by month."""
    expenses = load_expenses()
    if args.month:
        expenses = [e for e in expenses if e["date"].startswith(args.month)]
        if not expenses:
            print(f"No expenses found for {args.month}.")
            return
    print_table(expenses)


def cmd_summary(args):
    """Show spending summary."""
    expenses = load_expenses()
    if args.month:
        expenses = [e for e in expenses if e["date"].startswith(args.month)]
        label = args.month
    else:
        label = "all time"

    if not expenses:
        print(f"No expenses found for {label}.")
        return

    total = sum(e["amount"] for e in expenses)
    print(f"\nSummary ({label})")
    print("=" * 40)
    print(f"Total spent:     ${total:.2f}")
    print(f"Total entries:   {len(expenses)}")

    # breakdown by category
    categories = {}
    for e in expenses:
        categories[e["category"]] = categories.get(e["category"], 0) + e["amount"]

    print("\nBy category:")
    for cat, amt in sorted(categories.items(), key=lambda x: -x[1]):
        bar = "#" * int(amt / total * 20)
        print(f"  {cat:<14} ${amt:>8.2f}  {bar}")

    # highest spend day
    days = {}
    for e in expenses:
        days[e["date"]] = days.get(e["date"], 0) + e["amount"]
    top_day, top_amt = max(days.items(), key=lambda x: x[1])
    print(f"\nHighest spend day: {top_day} (${top_amt:.2f})")


def cmd_delete(args):
    """Delete an expense by ID."""
    expenses = load_expenses()
    match = [e for e in expenses if e["id"] == args.id]
    if not match:
        print(f"Error: No expense found with ID {args.id}.")
        sys.exit(1)
    expenses = [e for e in expenses if e["id"] != args.id]
    save_expenses(expenses)
    print(f"Deleted expense #{args.id}: {match[0]['description']}")


def cmd_export(args):
    """Export expenses to CSV."""
    expenses = load_expenses()
    if not expenses:
        print("Nothing to export.")
        return
    fieldnames = ["id", "date", "description", "amount", "category"]
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)
    print(f"Exported {len(expenses)} expense(s) to {args.out}")


# ── CLI setup ─────────────────────────────────────────────────────────────────

def build_parser():
    parser = argparse.ArgumentParser(
        description="expense-tracker-cli — manage your personal expenses",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="Add a new expense")
    p_add.add_argument("description", help="Short description, e.g. 'Coffee'")
    p_add.add_argument("amount", type=validate_amount, help="Amount (positive number)")
    p_add.add_argument("--category", default="general", help="Category tag (default: general)")
    p_add.set_defaults(func=cmd_add)

    # list
    p_list = sub.add_parser("list", help="List expenses")
    p_list.add_argument("--month", help="Filter by month, e.g. 2025-05")
    p_list.set_defaults(func=cmd_list)

    # summary
    p_sum = sub.add_parser("summary", help="Show spending summary")
    p_sum.add_argument("--month", help="Filter by month, e.g. 2025-05")
    p_sum.set_defaults(func=cmd_summary)

    # delete
    p_del = sub.add_parser("delete", help="Delete an expense by ID")
    p_del.add_argument("id", type=int, help="Expense ID to delete")
    p_del.set_defaults(func=cmd_delete)

    # export
    p_exp = sub.add_parser("export", help="Export expenses to CSV")
    p_exp.add_argument("--out", default="expenses.csv", help="Output filename")
    p_exp.set_defaults(func=cmd_export)

    return parser


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
