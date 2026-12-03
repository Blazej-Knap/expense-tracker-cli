"""Personal expense tracker CLI package."""

from expense_tracker.calculator import (
    average_amount,
    category_breakdown,
    category_percentages,
    check_budget_status,
    daily_totals,
    filter_by_category,
    filter_by_month,
    median_amount,
    min_max_expense,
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
from expense_tracker.models import ALLOWED_CATEGORIES, Expense, create_expense
from expense_tracker.storage import (
    StorageError,
    export_to_csv,
    load_expenses,
    save_expenses,
)

__version__ = "1.0.0"

__all__ = [
    "ALLOWED_CATEGORIES",
    "Expense",
    "StorageError",
    "__version__",
    "average_amount",
    "category_breakdown",
    "category_percentages",
    "check_budget_status",
    "create_expense",
    "daily_totals",
    "export_to_csv",
    "filter_by_category",
    "filter_by_month",
    "format_budget_banner",
    "format_daily_table",
    "format_expenses_table",
    "format_forecast_note",
    "format_summary_table",
    "load_expenses",
    "median_amount",
    "min_max_expense",
    "project_monthly_spend",
    "save_expenses",
    "top_expenses",
    "total_amount",
]
