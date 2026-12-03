"""Integration and formatting tests for the expense tracker CLI."""

from __future__ import annotations

from pathlib import Path

import pytest

from expense_tracker.cli import main
from expense_tracker.formatter import (
    format_budget_banner,
    format_expenses_table,
    format_summary_table,
)


def test_cli_add_and_list_expenses(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    storage = tmp_path / "expenses.json"

    exit_add_1 = main(
        [
            "--storage",
            str(storage),
            "add",
            "Morning coffee",
            "15.50",
            "--category",
            "food",
            "--date",
            "2026-03-05",
        ]
    )
    assert exit_add_1 == 0
    assert "Added expense" in capsys.readouterr().out

    exit_add_2 = main(
        [
            "--storage",
            str(storage),
            "add",
            "Monthly tram",
            "90.00",
            "-c",
            "transport",
            "-d",
            "2026-03-06",
        ]
    )
    assert exit_add_2 == 0
    capsys.readouterr()

    exit_list = main(["--storage", str(storage), "list"])
    out = capsys.readouterr().out
    assert exit_list == 0
    assert "Morning coffee" in out
    assert "Monthly tram" in out
    assert "15.50" in out
    assert "90.00" in out


def test_cli_list_with_filters_and_top(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    storage = tmp_path / "expenses.json"
    records = [
        ("Groceries", "120", "food", "2026-03-01"),
        ("Snack", "20", "food", "2026-03-03"),
        ("Old dinner", "80", "food", "2026-02-15"),
        ("Electric bill", "200", "bills", "2026-03-04"),
    ]
    for title, amount, category, date_iso in records:
        assert (
            main(
                [
                    "--storage",
                    str(storage),
                    "add",
                    title,
                    amount,
                    "--category",
                    category,
                    "--date",
                    date_iso,
                ]
            )
            == 0
        )
    capsys.readouterr()

    exit_code = main(
        [
            "--storage",
            str(storage),
            "list",
            "--category",
            "food",
            "--month",
            "2026-03",
            "--top",
            "1",
        ]
    )
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Groceries" in out
    assert "Snack" not in out
    assert "Old dinner" not in out


def test_cli_summary_and_budget_commands(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    storage = tmp_path / "expenses.json"
    main(
        [
            "--storage",
            str(storage),
            "add",
            "Rent",
            "450",
            "--category",
            "bills",
            "--date",
            "2026-03-01",
        ]
    )
    main(
        [
            "--storage",
            str(storage),
            "add",
            "Lunch",
            "50",
            "--category",
            "food",
            "--date",
            "2026-03-02",
        ]
    )
    capsys.readouterr()

    assert main(["--storage", str(storage), "summary", "--month", "2026-03"]) == 0
    summary_out = capsys.readouterr().out
    assert "bills" in summary_out
    assert "TOTAL" in summary_out
    assert "500.00" in summary_out
    assert "Count: 2" in summary_out

    assert main(["--storage", str(storage), "budget", "600", "--month", "2026-03"]) == 0
    budget_ok_out = capsys.readouterr().out
    assert "Budget Status: [WARNING]" in budget_ok_out
    assert "Remaining: 100.00" in budget_ok_out

    assert main(["--storage", str(storage), "budget", "400", "--month", "2026-03"]) == 0
    budget_over_out = capsys.readouterr().out
    assert "Budget Status: [EXCEEDED]" in budget_over_out
    assert "Over budget by: 100.00" in budget_over_out


def test_cli_validation_error_returns_nonzero_and_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    storage = tmp_path / "expenses.json"

    exit_code = main(
        [
            "--storage",
            str(storage),
            "add",
            "Invalid",
            "-25",
            "--category",
            "food",
            "--date",
            "2026-03-01",
        ]
    )
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Error:" in captured.err


def test_formatter_empty_and_budget_banner_output() -> None:
    assert format_expenses_table([]) == "No expenses recorded."
    assert format_summary_table({}, {}) == "No expenses to summarize."

    banner = format_budget_banner(
        {
            "status": "OK",
            "spent": 100.0,
            "limit": 400.0,
            "remaining": 300.0,
            "percent": 25.0,
        },
        width=10,
    )
    assert "Budget Status: [OK]" in banner
    assert "[##--------] 25.0%" in banner
    assert "Remaining: 300.00" in banner
