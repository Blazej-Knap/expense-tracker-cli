# expense-tracker-cli

Konsolowy menedżer wydatków osobistych napisany w Pythonie z układem `src/` oraz zestawem testów `pytest` o kontrolowanym pokryciu kodu (~80–85%), zaprojektowany z myślą o testowaniu narzędzi analizy pokrycia kodu.

## Struktura projektu

```text
expense-tracker-cli/
├── requirements.txt
├── README.md
├── src/
│   └── expense_tracker/
│       ├── __init__.py
│       ├── models.py
│       ├── calculator.py
│       ├── storage.py
│       ├── formatter.py
│       └── cli.py
└── tests/
    ├── __init__.py
    ├── test_models.py
    ├── test_calculator.py
    ├── test_storage.py
    └── test_cli.py
```

## Instalacja

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Użycie CLI

Dodawanie, przeglądanie, podsumowywanie wydatków i sprawdzanie budżetu:

```powershell
$env:PYTHONPATH = "src"

python -m expense_tracker.cli --storage expenses.json add "Obiad" 32.50 --category food --date 2026-03-10
python -m expense_tracker.cli --storage expenses.json list --category food --month 2026-03 --export-csv export.csv
python -m expense_tracker.cli --storage expenses.json summary --month 2026-03 --days-elapsed 10 --daily
python -m expense_tracker.cli --storage expenses.json budget 500 --month 2026-03
```

Dozwolone kategorie: `food`, `transport`, `bills`, `entertainment`, `health`, `other`.

## Uruchamianie testów

```bash
pytest -v
```

Zestaw testów wykorzystuje wyłącznie fiksturę `tmp_path` i celowo pozostawia niepokryte wybrane gałęzie/funkcje (m.in. `export_to_csv`, obsługę uszkodzonego JSON-a w `load_expenses`, `project_monthly_spend` oraz blok `if __name__ == "__main__":`), aby raporty pokrycia kodu wyraźnie prezentowały zarówno pokryte, jak i niepokryte linie (~80–85%).
