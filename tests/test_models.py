"""Unit tests for expense domain models and validation."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from expense_tracker.models import ALLOWED_CATEGORIES, Expense, create_expense


def test_create_expense_valid_explicit_fields() -> None:
    expense = create_expense(
        title="  Lunch at bistro  ",
        amount=42.5,
        category=" FOOD ",
        date_iso="2026-03-10",
        expense_id="exp-001",
    )

    assert expense == Expense(
        id="exp-001",
        title="Lunch at bistro",
        amount=42.5,
        category="food",
        date_iso="2026-03-10",
    )


def test_create_expense_defaults_id_and_today_date() -> None:
    expense = create_expense(
        title="Bus ticket",
        amount=5,
        category="transport",
    )

    assert len(expense.id) == 8
    assert expense.amount == 5.0
    assert expense.date_iso == date.today().isoformat()


def test_expense_is_frozen_dataclass() -> None:
    expense = create_expense("Coffee", 12.0, "food", "2026-03-01", "id-1")

    with pytest.raises(FrozenInstanceError):
        expense.amount = 99.0  # type: ignore[misc]


@pytest.mark.parametrize("bad_title", ["", "   "])
def test_create_expense_rejects_empty_title(bad_title: str) -> None:
    with pytest.raises(ValueError, match="Title"):
        create_expense(bad_title, 10.0, "food", "2026-03-01")


@pytest.mark.parametrize("bad_amount", [0, -15.5, float("nan"), float("inf"), True])
def test_create_expense_rejects_non_positive_or_invalid_amount(bad_amount: float) -> None:
    with pytest.raises(ValueError, match="Amount"):
        create_expense("Snack", bad_amount, "food", "2026-03-01")


def test_create_expense_rejects_unknown_category() -> None:
    assert "food" in ALLOWED_CATEGORIES
    with pytest.raises(ValueError, match="Unsupported category"):
        create_expense("Laptop", 3000.0, "electronics", "2026-03-01")


@pytest.mark.parametrize("bad_date", ["2026/03/01", "01-03-2026", "2026-3-1", "2026-02-30"])
def test_create_expense_rejects_invalid_date(bad_date: str) -> None:
    with pytest.raises(ValueError, match="date"):
        create_expense("Rent", 1500.0, "bills", bad_date)


def test_expense_to_dict_and_from_dict_roundtrip() -> None:
    original = create_expense(
        title="Pharmacy",
        amount=64.9,
        category="health",
        date_iso="2026-02-14",
        expense_id="med-42",
    )

    as_dict = original.to_dict()
    assert as_dict == {
        "id": "med-42",
        "title": "Pharmacy",
        "amount": 64.9,
        "category": "health",
        "date_iso": "2026-02-14",
    }
    assert Expense.from_dict(as_dict) == original


def test_from_dict_missing_required_fields_raises() -> None:
    with pytest.raises(ValueError, match="Missing required expense fields"):
        Expense.from_dict({"id": "1", "title": "Book"})


def test_from_dict_blank_id_raises() -> None:
    with pytest.raises(ValueError, match="Expense id"):
        Expense.from_dict(
            {
                "id": "   ",
                "title": "Book",
                "amount": 35.0,
                "category": "other",
                "date_iso": "2026-03-05",
            }
        )
