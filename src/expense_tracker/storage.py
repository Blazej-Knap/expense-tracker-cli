"""Persistence layer for reading, writing, and exporting expenses."""

from __future__ import annotations

from collections.abc import Sequence
import csv
import json
from pathlib import Path

from expense_tracker.models import Expense

CSV_FIELDNAMES: tuple[str, ...] = ("id", "title", "amount", "category", "date_iso")


class StorageError(Exception):
    """Raised when expense data cannot be read or parsed from storage."""


def load_expenses(file_path: Path) -> list[Expense]:
    """Load expenses from a JSON file, returning an empty list if the file is absent."""
    path = Path(file_path)
    if not path.exists():
        return []

    try:
        raw_content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"Could not read storage file '{path}': {exc}") from exc

    try:
        payload = json.loads(raw_content)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"Corrupted JSON in storage file '{path}': {exc.msg}"
        ) from exc

    if not isinstance(payload, list):
        raise StorageError(
            f"Invalid storage format in '{path}': expected a JSON array."
        )

    expenses: list[Expense] = []
    for index, item in enumerate(payload):
        try:
            expenses.append(Expense.from_dict(item))
        except (TypeError, ValueError) as exc:
            raise StorageError(
                f"Invalid expense entry at index {index} in '{path}': {exc}"
            ) from exc

    return expenses


def save_expenses(file_path: Path, expenses: Sequence[Expense]) -> None:
    """Persist expenses to a JSON file, creating parent directories if needed."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = [expense.to_dict() for expense in expenses]
    path.write_text(
        json.dumps(serialized, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def export_to_csv(file_path: Path, expenses: Sequence[Expense]) -> int:
    """Export expenses to a UTF-8 CSV file and return the number of written rows."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for expense in expenses:
            writer.writerow(expense.to_dict())

    return len(expenses)
