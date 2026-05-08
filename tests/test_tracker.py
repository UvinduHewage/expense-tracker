"""
Tests for expense-tracker-cli.

Run with:
    python -m pytest tests/ -v
"""

import json
import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import tracker


# ── fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def tmp_data_file(tmp_path, monkeypatch):
    """Redirect DATA_FILE to a temp path for every test."""
    data_file = tmp_path / "expenses.json"
    monkeypatch.setattr(tracker, "DATA_FILE", str(data_file))
    return data_file


# ── load / save ───────────────────────────────────────────────────────────────

def test_load_creates_file_if_missing():
    """Issue #7: app should not crash if expenses.json doesn't exist."""
    result = tracker.load_expenses()
    assert result == []


def test_save_and_load_roundtrip():
    data = [{"id": 1, "date": "2025-05-01", "description": "Coffee",
              "amount": 2.50, "category": "food"}]
    tracker.save_expenses(data)
    assert tracker.load_expenses() == data


# ── generate_id ───────────────────────────────────────────────────────────────

def test_generate_id_empty():
    assert tracker.generate_id([]) == 1


def test_generate_id_increments():
    expenses = [{"id": 3}, {"id": 1}, {"id": 5}]
    assert tracker.generate_id(expenses) == 6


# ── validate_amount ───────────────────────────────────────────────────────────

def test_validate_amount_valid():
    assert tracker.validate_amount("12.50") == 12.50


def test_validate_amount_rounds():
    assert tracker.validate_amount("2.999") == 3.0


def test_validate_amount_rejects_letters():
    import argparse
    with pytest.raises(argparse.ArgumentTypeError, match="must be a number"):
        tracker.validate_amount("abc")


def test_validate_amount_rejects_negative():
    import argparse
    with pytest.raises(argparse.ArgumentTypeError, match="greater than 0"):
        tracker.validate_amount("-5")


def test_validate_amount_rejects_zero():
    import argparse
    with pytest.raises(argparse.ArgumentTypeError, match="greater than 0"):
        tracker.validate_amount("0")


# ── cmd_add ───────────────────────────────────────────────────────────────────

def make_args(**kwargs):
    """Build a simple namespace object."""
    import argparse
    return argparse.Namespace(**kwargs)


def test_cmd_add_creates_expense(capsys):
    args = make_args(description="Coffee", amount=2.50, category="food")
    tracker.cmd_add(args)
    expenses = tracker.load_expenses()
    assert len(expenses) == 1
    assert expenses[0]["description"] == "Coffee"
    assert expenses[0]["amount"] == 2.50
    assert expenses[0]["category"] == "food"


def test_cmd_add_increments_id(capsys):
    for desc, amt in [("Coffee", 2.5), ("Bus", 1.2), ("Lunch", 8.0)]:
        tracker.cmd_add(make_args(description=desc, amount=amt, category="general"))
    expenses = tracker.load_expenses()
    ids = [e["id"] for e in expenses]
    assert ids == [1, 2, 3]


def test_cmd_add_category_lowercase(capsys):
    tracker.cmd_add(make_args(description="Tea", amount=1.5, category="FOOD"))
    assert tracker.load_expenses()[0]["category"] == "food"


# ── cmd_list ──────────────────────────────────────────────────────────────────

def test_cmd_list_all(capsys):
    tracker.save_expenses([
        {"id": 1, "date": "2025-04-10", "description": "Bus", "amount": 1.20, "category": "transport"},
        {"id": 2, "date": "2025-05-01", "description": "Coffee", "amount": 2.50, "category": "food"},
    ])
    tracker.cmd_list(make_args(month=None))
    out = capsys.readouterr().out
    assert "Bus" in out
    assert "Coffee" in out


def test_cmd_list_month_filter(capsys):
    tracker.save_expenses([
        {"id": 1, "date": "2025-04-10", "description": "Bus", "amount": 1.20, "category": "transport"},
        {"id": 2, "date": "2025-05-01", "description": "Coffee", "amount": 2.50, "category": "food"},
    ])
    tracker.cmd_list(make_args(month="2025-05"))
    out = capsys.readouterr().out
    assert "Coffee" in out
    assert "Bus" not in out


# ── cmd_delete ────────────────────────────────────────────────────────────────

def test_cmd_delete_removes_expense(capsys):
    tracker.save_expenses([
        {"id": 1, "date": "2025-05-01", "description": "Coffee", "amount": 2.50, "category": "food"},
        {"id": 2, "date": "2025-05-02", "description": "Bus", "amount": 1.20, "category": "transport"},
    ])
    tracker.cmd_delete(make_args(id=1))
    remaining = tracker.load_expenses()
    assert len(remaining) == 1
    assert remaining[0]["id"] == 2


def test_cmd_delete_nonexistent_id(capsys):
    tracker.save_expenses([])
    with pytest.raises(SystemExit):
        tracker.cmd_delete(make_args(id=99))


# ── cmd_export ────────────────────────────────────────────────────────────────

def test_cmd_export_writes_csv(tmp_path, capsys):
    tracker.save_expenses([
        {"id": 1, "date": "2025-05-01", "description": "Coffee", "amount": 2.50, "category": "food"},
    ])
    out_file = str(tmp_path / "out.csv")
    tracker.cmd_export(make_args(out=out_file))
    with open(out_file) as f:
        content = f.read()
    assert "Coffee" in content
    assert "2.5" in content
