"""Domain models and validation logic for personal expenses."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
import math
import re
from typing import Any
import uuid

ALLOWED_CATEGORIES: tuple[str, ...] = (
    "food",
    "transport",
    "bills",
    "entertainment",
    "health",
    "other",
)

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_REQUIRED_FIELDS = ("id", "title", "amount", "category", "date_iso")


@dataclass(frozen=True)
class Expense:
    """Immutable representation of a single personal expense."""

    id: str
    title: str
    amount: float
    category: str
    date_iso: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize the expense into a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "amount": self.amount,
            "category": self.category,
            "date_iso": self.date_iso,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Expense:
        """Deserialize and validate an expense from a mapping."""
        if not isinstance(data, Mapping):
            raise ValueError("Expense data must be a mapping.")

        missing = [field for field in _REQUIRED_FIELDS if field not in data]
        if missing:
            raise ValueError(f"Missing required expense fields: {', '.join(missing)}.")

        raw_id = data["id"]
        if not isinstance(raw_id, str) or not raw_id.strip():
            raise ValueError("Expense id must be a non-empty string.")

        return create_expense(
            title=data["title"],
            amount=data["amount"],
            category=data["category"],
            date_iso=data["date_iso"],
            expense_id=raw_id,
        )


def _validate_date_iso(date_iso: str) -> str:
    """Validate that a date string strictly follows YYYY-MM-DD."""
    if not isinstance(date_iso, str) or not _DATE_PATTERN.fullmatch(date_iso):
        raise ValueError(f"Invalid date format '{date_iso}'. Expected YYYY-MM-DD.")

    try:
        date.fromisoformat(date_iso)
    except ValueError as exc:
        raise ValueError(f"Invalid calendar date '{date_iso}'.") from exc

    return date_iso


def create_expense(
    title: str,
    amount: float,
    category: str,
    date_iso: str | None = None,
    expense_id: str | None = None,
) -> Expense:
    """Validate inputs and construct an immutable Expense instance."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Title must be a non-empty string.")
    clean_title = title.strip()

    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or math.isnan(amount)
        or math.isinf(amount)
        or amount <= 0
    ):
        raise ValueError("Amount must be a finite number greater than zero.")
    clean_amount = float(amount)

    if not isinstance(category, str):
        raise ValueError("Category must be a string.")
    clean_category = category.strip().lower()
    if clean_category not in ALLOWED_CATEGORIES:
        allowed = ", ".join(ALLOWED_CATEGORIES)
        raise ValueError(
            f"Unsupported category '{category}'. Allowed categories: {allowed}."
        )

    resolved_date = date.today().isoformat() if date_iso is None else _validate_date_iso(date_iso)

    if expense_id is None:
        clean_id = uuid.uuid4().hex[:8]
    else:
        if not isinstance(expense_id, str) or not expense_id.strip():
            raise ValueError("Expense id must be a non-empty string.")
        clean_id = expense_id.strip()

    return Expense(
        id=clean_id,
        title=clean_title,
        amount=clean_amount,
        category=clean_category,
        date_iso=resolved_date,
    )
