import csv
import io
from collections.abc import Mapping, Sequence
from typing import Any

CSV_HEADERS = ("id", "description", "amount", "category")
DANGEROUS_CSV_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

def sanitize_csv_cell(value: object) -> str:
    text = str(value)
    if text.startswith(DANGEROUS_CSV_PREFIXES):
        return f"'{text}"
    return text

def export_expenses_to_csv(expenses: Sequence[Mapping[str, Any]]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(CSV_HEADERS)

    for item in expenses:
        writer.writerow([
            item["id"],
            sanitize_csv_cell(item["description"]),
            f"{item['amount']:.2f}",
            sanitize_csv_cell(item["category"]),
        ])
    return output.getvalue()