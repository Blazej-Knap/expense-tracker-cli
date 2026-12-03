"""Unit tests for JSON storage persistence."""

from __future__ import annotations

import json
from pathlib import Path

from expense_tracker.models import create_expense
from expense_tracker.storage import load_expenses, save_expenses


def test_load_expenses_returns_empty_list_when_file_missing(tmp_path: Path) -> None:
    missing_file = tmp_path / "does_not_exist.json"
    assert load_expenses(missing_file) == []


def test_save_and_load_expenses_roundtrip(tmp_path: Path) -> None:
    storage_file = tmp_path / "nested" / "expenses.json"
    expenses = [
        create_expense("Coffee", 14.5, "food", "2026-03-01", "id-a"),
        create_expense("Train", 55.0, "transport", "2026-03-04", "id-b"),
    ]

    save_expenses(storage_file, expenses)

    assert storage_file.exists()
    raw_json = json.loads(storage_file.read_text(encoding="utf-8"))
    assert len(raw_json) == 2
    assert raw_json[0]["title"] == "Coffee"

    loaded = load_expenses(storage_file)
    assert loaded == expenses


def test_save_expenses_overwrites_existing_file(tmp_path: Path) -> None:
    storage_file = tmp_path / "expenses.json"
    first_batch = [create_expense("Old item", 10.0, "other", "2026-01-01", "old")]
    second_batch = [create_expense("New item", 25.0, "health", "2026-03-09", "new")]

    save_expenses(storage_file, first_batch)
    save_expenses(storage_file, second_batch)

    loaded = load_expenses(storage_file)
    assert loaded == second_batch
