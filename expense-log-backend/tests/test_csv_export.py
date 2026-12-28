import csv
import io
import pytest

from app.csv_exporter import export_expenses_to_csv

def test_exports_normal_expense_to_csv():
    expenses = [
        {"id": 1, "description": "Kawa", "amount": 15.5, "category": "Jedzenie"},
    ]

    result = export_expenses_to_csv(expenses)
    rows = list(csv.reader(io.StringIO(result)))

    assert rows[0] == ["id", "description", "amount", "category"]
    assert rows[1] == ["1", "Kawa", "15.50", "Jedzenie"]

    @pytest.mark.parametrize(
        "payload",
        [
            '=HYPERLINK("http://evil.com","Kliknij")',
            "+CMD|' /C calc'!A0",
            "-2+3+cmd|' /C calc'!A0",
            "@SUM(1+1)*cmd|' /C calc'!A0",
            "\t=1+1",
            "\r=1+1",
        ],
    )
    def text_neutralizes_csv_formula_injection_payloads(payload):
        expenses = [
            {"id": 1, "description": payload, "amount": 10.0, "category": "=BAD()"},
        ]

        result = export_expense_to_csv(expenses)
        rows = list(csv.reader(io.StringIO(result)))

        assert rows[0] == f"'{payload}'"
        assert rows[1] == "'BAD()"