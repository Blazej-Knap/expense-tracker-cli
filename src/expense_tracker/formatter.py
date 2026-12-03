"""Terminal formatting helpers powered by tabulate."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from tabulate import tabulate

from expense_tracker.models import Expense


def format_expenses_table(expenses: Sequence[Expense]) -> str:
    """Format a sequence of expenses as an aligned terminal table."""
    if not expenses:
        return "No expenses recorded."

    rows = [
        [
            expense.id,
            expense.date_iso,
            expense.category,
            expense.title,
            f"{expense.amount:.2f}",
        ]
        for expense in expenses
    ]
    return tabulate(
        rows,
        headers=["ID", "Date", "Category", "Title", "Amount"],
        tablefmt="github",
        colalign=("left", "left", "left", "left", "right"),
        disable_numparse=True,
    )


def format_summary_table(
    breakdown: Mapping[str, float],
    percentages: Mapping[str, float],
) -> str:
    """Format category totals and percentage shares as a terminal table."""
    if not breakdown:
        return "No expenses to summarize."

    rows = [
        [
            category,
            f"{amount:.2f}",
            f"{percentages.get(category, 0.0):.1f}%",
        ]
        for category, amount in breakdown.items()
    ]
    total = round(sum(breakdown.values()), 2)
    rows.append(["TOTAL", f"{total:.2f}", "100.0%"])

    return tabulate(
        rows,
        headers=["Category", "Total", "Share"],
        tablefmt="github",
        colalign=("left", "right", "right"),
        disable_numparse=True,
    )


def format_budget_banner(
    status_info: Mapping[str, float | str],
    width: int = 20,
) -> str:
    """Render a textual budget status banner with an ASCII progress bar."""
    if width <= 0:
        raise ValueError("Progress bar width must be positive.")

    status = str(status_info["status"])
    spent = float(status_info["spent"])
    limit = float(status_info["limit"])
    remaining = float(status_info["remaining"])
    percent = float(status_info["percent"])

    clamped_ratio = max(0.0, min(percent / 100.0, 1.0))
    filled = round(clamped_ratio * width)
    bar = "#" * filled + "-" * (width - filled)

    if remaining < 0:
        balance_line = f"Over budget by: {abs(remaining):.2f}"
    else:
        balance_line = f"Remaining: {remaining:.2f}"

    lines = [
        f"Budget Status: [{status}]",
        f"[{bar}] {percent:.1f}% ({spent:.2f} / {limit:.2f})",
        balance_line,
    ]
    return "\n".join(lines)


def format_forecast_note(
    projected_total: float,
    days_elapsed: int,
    days_in_month: int,
) -> str:
    """Format a projected end-of-month spending estimate."""
    if days_in_month <= 0:
        raise ValueError("days_in_month must be positive.")
    daily_avg = round(projected_total / days_in_month, 2)
    lines = [
        f"Monthly Forecast (day {days_elapsed}/{days_in_month}):",
        f"Projected total: {projected_total:.2f} (avg {daily_avg:.2f}/day)",
    ]
    return "\n".join(lines)


def format_daily_table(totals: Mapping[str, float]) -> str:
    """Format daily spending totals as a terminal table."""
    if not totals:
        return "No daily totals available."

    rows = [[day, f"{amount:.2f}"] for day, amount in totals.items()]
    return tabulate(
        rows,
        headers=["Date", "Daily Total"],
        tablefmt="github",
        colalign=("left", "right"),
        disable_numparse=True,
    )
