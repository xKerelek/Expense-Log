from collections import defaultdict
from collections.abc import Mapping, Sequence
from decimal import Decimal
from typing import Any

def summarize_expenses(expenses: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    total = Decimal(0)
    by_category: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for item in expenses:
        amount = Decimal(str(item["amount"]))
        category = str(item["category"])
        total += amount
        by_category[category] += amount

    return {
        "total": float(round(total, 2)),
        "by_category": {k: float(round(v, 2)) for k, v in by_category.items()},
    }