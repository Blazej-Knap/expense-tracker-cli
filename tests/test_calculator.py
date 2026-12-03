"""Unit tests for analytical calculations and budget checks."""

from __future__ import annotations

import pytest

from expense_tracker.calculator import (
    average_amount,
    category_breakdown,
    category_percentages,
    check_budget_status,
    filter_by_category,
    filter_by_month,
    median_amount,
    top_expenses,
    total_amount,
)
from expense_tracker.models import Expense, create_expense


@pytest.fixture
def sample_expenses() -> list[Expense]:
    return [
        create_expense("Groceries", 120.0, "food", "2026-03-02", "e1"),
        create_expense("Metro pass", 80.0, "transport", "2026-03-02", "e2"),
        create_expense("Internet bill", 100.0, "bills", "2026-03-10", "e3"),
        create_expense("Dinner", 100.0, "food", "2026-03-15", "e4"),
        create_expense("Cinema", 40.0, "entertainment", "2026-02-20", "e5"),
    ]


def test_total_average_and_median_amounts(sample_expenses: list[Expense]) -> None:
    assert total_amount(sample_expenses) == 440.0
    assert average_amount(sample_expenses) == 88.0
    assert median_amount(sample_expenses) == 100.0


def test_aggregates_handle_empty_list() -> None:
    assert total_amount([]) == 0.0
    assert average_amount([]) == 0.0
    assert median_amount([]) == 0.0
    assert category_breakdown([]) == {}
    assert category_percentages([]) == {}


def test_filter_by_category_valid_and_invalid(sample_expenses: list[Expense]) -> None:
    food_items = filter_by_category(sample_expenses, "Food")
    assert [item.id for item in food_items] == ["e1", "e4"]

    with pytest.raises(ValueError, match="Unsupported category"):
        filter_by_category(sample_expenses, "travel")


def test_filter_by_month_valid_and_invalid(sample_expenses: list[Expense]) -> None:
    march_items = filter_by_month(sample_expenses, "2026-03")
    assert [item.id for item in march_items] == ["e1", "e2", "e3", "e4"]

    with pytest.raises(ValueError, match="Invalid month"):
        filter_by_month(sample_expenses, "2026-13")


def test_category_breakdown_and_percentages(sample_expenses: list[Expense]) -> None:
    breakdown = category_breakdown(sample_expenses)
    assert list(breakdown.items()) == [
        ("food", 220.0),
        ("bills", 100.0),
        ("transport", 80.0),
        ("entertainment", 40.0),
    ]

    percentages = category_percentages(sample_expenses)
    assert percentages == {
        "food": 50.0,
        "bills": 22.73,
        "transport": 18.18,
        "entertainment": 9.09,
    }


def test_top_expenses_ordering_and_validation(sample_expenses: list[Expense]) -> None:
    top_two = top_expenses(sample_expenses, limit=2)
    assert [item.id for item in top_two] == ["e1", "e3"]

    with pytest.raises(ValueError, match="Limit"):
        top_expenses(sample_expenses, limit=0)


@pytest.mark.parametrize(
    ("spent", "limit", "expected_status", "expected_remaining", "expected_percent"),
    [
        (250.0, 500.0, "OK", 250.0, 50.0),
        (400.0, 500.0, "WARNING", 100.0, 80.0),
        (500.0, 500.0, "WARNING", 0.0, 100.0),
        (550.0, 500.0, "EXCEEDED", -50.0, 110.0),
    ],
)
def test_check_budget_status_thresholds(
    spent: float,
    limit: float,
    expected_status: str,
    expected_remaining: float,
    expected_percent: float,
) -> None:
    result = check_budget_status(spent, limit)
    assert result == {
        "status": expected_status,
        "spent": spent,
        "limit": limit,
        "remaining": expected_remaining,
        "percent": expected_percent,
    }


def test_check_budget_status_validation_errors() -> None:
    with pytest.raises(ValueError, match="Budget limit"):
        check_budget_status(100.0, 0.0)
    with pytest.raises(ValueError, match="Spent amount"):
        check_budget_status(-10.0, 100.0)
