"""Analytical calculations, filtering, and budgeting utilities for expenses."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
import re
from statistics import median

from expense_tracker.models import ALLOWED_CATEGORIES, Expense

_YEAR_MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def total_amount(expenses: Sequence[Expense]) -> float:
    """Return the sum of all expense amounts rounded to two decimal places."""
    return round(sum(expense.amount for expense in expenses), 2)


def average_amount(expenses: Sequence[Expense]) -> float:
    """Return the arithmetic mean of expense amounts, or 0.0 for an empty sequence."""
    if not expenses:
        return 0.0
    return round(total_amount(expenses) / len(expenses), 2)


def median_amount(expenses: Sequence[Expense]) -> float:
    """Return the median expense amount, or 0.0 for an empty sequence."""
    if not expenses:
        return 0.0
    return round(float(median(expense.amount for expense in expenses)), 2)


def filter_by_category(expenses: Sequence[Expense], category: str) -> list[Expense]:
    """Return expenses matching a validated category name."""
    clean_category = category.strip().lower()
    if clean_category not in ALLOWED_CATEGORIES:
        allowed = ", ".join(ALLOWED_CATEGORIES)
        raise ValueError(
            f"Unsupported category '{category}'. Allowed categories: {allowed}."
        )
    return [expense for expense in expenses if expense.category == clean_category]


def filter_by_month(expenses: Sequence[Expense], year_month: str) -> list[Expense]:
    """Return expenses recorded in a specific YYYY-MM month."""
    if not isinstance(year_month, str) or not _YEAR_MONTH_PATTERN.fullmatch(year_month):
        raise ValueError(f"Invalid month '{year_month}'. Expected YYYY-MM.")
    prefix = f"{year_month}-"
    return [expense for expense in expenses if expense.date_iso.startswith(prefix)]


def category_breakdown(expenses: Sequence[Expense]) -> dict[str, float]:
    """Aggregate total spending per category sorted from highest to lowest total."""
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.category] += expense.amount

    sorted_items = sorted(
        ((cat, round(amount, 2)) for cat, amount in totals.items()),
        key=lambda item: (-item[1], item[0]),
    )
    return dict(sorted_items)


def category_percentages(expenses: Sequence[Expense]) -> dict[str, float]:
    """Return each category's percentage share of total spending."""
    grand_total = total_amount(expenses)
    if grand_total <= 0:
        return {}

    breakdown = category_breakdown(expenses)
    return {
        category: round((amount / grand_total) * 100.0, 2)
        for category, amount in breakdown.items()
    }


def top_expenses(expenses: Sequence[Expense], limit: int = 5) -> list[Expense]:
    """Return up to `limit` largest expenses sorted by amount descending."""
    if limit <= 0:
        raise ValueError("Limit must be a positive integer.")
    ordered = sorted(
        expenses,
        key=lambda expense: (-expense.amount, expense.date_iso, expense.title),
    )
    return ordered[:limit]


def check_budget_status(spent: float, budget_limit: float) -> dict[str, float | str]:
    """Evaluate spending against a budget limit and classify as OK, WARNING, or EXCEEDED."""
    if budget_limit <= 0:
        raise ValueError("Budget limit must be greater than zero.")
    if spent < 0:
        raise ValueError("Spent amount cannot be negative.")

    ratio = spent / budget_limit
    if spent > budget_limit:
        status = "EXCEEDED"
    elif ratio >= 0.8:
        status = "WARNING"
    else:
        status = "OK"

    return {
        "status": status,
        "spent": round(float(spent), 2),
        "limit": round(float(budget_limit), 2),
        "remaining": round(float(budget_limit - spent), 2),
        "percent": round(ratio * 100.0, 2),
    }


def project_monthly_spend(
    expenses: Sequence[Expense],
    days_elapsed: int,
    days_in_month: int = 30,
) -> float:
    """Project total spending for the full month based on the current daily burn rate."""
    if days_in_month < 28 or days_in_month > 31:
        raise ValueError("days_in_month must be between 28 and 31.")
    if days_elapsed <= 0 or days_elapsed > days_in_month:
        raise ValueError("days_elapsed must be between 1 and days_in_month.")

    current_total = total_amount(expenses)
    if current_total == 0:
        return 0.0

    daily_rate = current_total / days_elapsed
    return round(daily_rate * days_in_month, 2)


def min_max_expense(
    expenses: Sequence[Expense],
) -> tuple[Expense | None, Expense | None]:
    """Return a tuple of (smallest, largest) expense by amount."""
    if not expenses:
        return None, None
    smallest = min(expenses, key=lambda expense: (expense.amount, expense.date_iso))
    largest = max(expenses, key=lambda expense: (expense.amount, expense.date_iso))
    return smallest, largest


def daily_totals(expenses: Sequence[Expense]) -> dict[str, float]:
    """Aggregate total spending per calendar day sorted chronologically."""
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.date_iso] += expense.amount
    return {day: round(totals[day], 2) for day in sorted(totals)}
