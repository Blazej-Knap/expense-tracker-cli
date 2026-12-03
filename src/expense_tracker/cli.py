"""Command-line interface for the personal expense tracker."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from expense_tracker.calculator import (
    average_amount,
    category_breakdown,
    category_percentages,
    check_budget_status,
    daily_totals,
    filter_by_category,
    filter_by_month,
    median_amount,
    project_monthly_spend,
    top_expenses,
    total_amount,
)
from expense_tracker.formatter import (
    format_budget_banner,
    format_daily_table,
    format_expenses_table,
    format_forecast_note,
    format_summary_table,
)
from expense_tracker.models import ALLOWED_CATEGORIES, create_expense
from expense_tracker.storage import (
    StorageError,
    export_to_csv,
    load_expenses,
    save_expenses,
)

DEFAULT_STORAGE_PATH = Path("expenses.json")


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="Track personal expenses, view summaries, and monitor budgets.",
    )
    parser.add_argument(
        "--storage",
        type=Path,
        default=DEFAULT_STORAGE_PATH,
        help="Path to the JSON file used to store expenses (default: expenses.json).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Record a new expense.")
    add_parser.add_argument("title", help="Short description of the expense.")
    add_parser.add_argument("amount", type=float, help="Positive expense amount.")
    add_parser.add_argument(
        "-c",
        "--category",
        required=True,
        help=f"Expense category ({', '.join(ALLOWED_CATEGORIES)}).",
    )
    add_parser.add_argument(
        "-d",
        "--date",
        default=None,
        help="Expense date in YYYY-MM-DD format (defaults to today).",
    )

    list_parser = subparsers.add_parser("list", help="Display recorded expenses.")
    list_parser.add_argument(
        "-c",
        "--category",
        default=None,
        help="Filter expenses by category.",
    )
    list_parser.add_argument(
        "-m",
        "--month",
        default=None,
        help="Filter expenses by month in YYYY-MM format.",
    )
    list_parser.add_argument(
        "-n",
        "--top",
        type=int,
        default=None,
        help="Show only the top N largest expenses.",
    )
    list_parser.add_argument(
        "--export-csv",
        type=Path,
        default=None,
        help="Optional CSV file path to export the matching expenses.",
    )

    summary_parser = subparsers.add_parser(
        "summary",
        help="Show spending summary grouped by category.",
    )
    summary_parser.add_argument(
        "-m",
        "--month",
        default=None,
        help="Limit the summary to a specific YYYY-MM month.",
    )
    summary_parser.add_argument(
        "--days-elapsed",
        type=int,
        default=None,
        help="Include an end-of-month forecast based on elapsed days.",
    )
    summary_parser.add_argument(
        "--days-in-month",
        type=int,
        default=30,
        help="Total days in the month for forecasting (default: 30).",
    )
    summary_parser.add_argument(
        "--daily",
        action="store_true",
        help="Also print a breakdown of spending by day.",
    )

    budget_parser = subparsers.add_parser(
        "budget",
        help="Compare spending against a budget limit.",
    )
    budget_parser.add_argument("limit", type=float, help="Budget limit amount.")
    budget_parser.add_argument(
        "-m",
        "--month",
        default=None,
        help="Evaluate the budget only for a specific YYYY-MM month.",
    )

    return parser


def _handle_add(args: argparse.Namespace) -> int:
    expenses = load_expenses(args.storage)
    expense = create_expense(
        title=args.title,
        amount=args.amount,
        category=args.category,
        date_iso=args.date,
    )
    expenses.append(expense)
    save_expenses(args.storage, expenses)
    print(
        f"Added expense {expense.id}: {expense.title} "
        f"({expense.amount:.2f}, {expense.category}, {expense.date_iso})"
    )
    return 0


def _handle_list(args: argparse.Namespace) -> int:
    expenses = load_expenses(args.storage)
    if args.category is not None:
        expenses = filter_by_category(expenses, args.category)
    if args.month is not None:
        expenses = filter_by_month(expenses, args.month)
    if args.top is not None:
        expenses = top_expenses(expenses, limit=args.top)

    print(format_expenses_table(expenses))
    if args.export_csv is not None:
        exported_count = export_to_csv(args.export_csv, expenses)
        print(f"Exported {exported_count} expenses to {args.export_csv}")
    return 0


def _handle_summary(args: argparse.Namespace) -> int:
    expenses = load_expenses(args.storage)
    if args.month is not None:
        expenses = filter_by_month(expenses, args.month)

    breakdown = category_breakdown(expenses)
    percentages = category_percentages(expenses)
    print(format_summary_table(breakdown, percentages))
    if expenses:
        print(
            f"\nCount: {len(expenses)} | "
            f"Total: {total_amount(expenses):.2f} | "
            f"Average: {average_amount(expenses):.2f} | "
            f"Median: {median_amount(expenses):.2f}"
        )
    if args.days_elapsed is not None:
        projected = project_monthly_spend(
            expenses,
            days_elapsed=args.days_elapsed,
            days_in_month=args.days_in_month,
        )
        print()
        print(format_forecast_note(projected, args.days_elapsed, args.days_in_month))
    if args.daily:
        print()
        print(format_daily_table(daily_totals(expenses)))
    return 0


def _handle_budget(args: argparse.Namespace) -> int:
    expenses = load_expenses(args.storage)
    if args.month is not None:
        expenses = filter_by_month(expenses, args.month)

    spent = total_amount(expenses)
    status_info = check_budget_status(spent=spent, budget_limit=args.limit)
    print(format_budget_banner(status_info))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point for the expense tracker CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    handlers = {
        "add": _handle_add,
        "list": _handle_list,
        "summary": _handle_summary,
        "budget": _handle_budget,
    }

    try:
        return handlers[args.command](args)
    except (ValueError, StorageError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
