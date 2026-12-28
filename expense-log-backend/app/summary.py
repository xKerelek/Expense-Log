def summarize_expenses(expenses: list[dict]) -> str:
    total = 0.0
    by_category: dict[str, float] = {}

    for item in expenses:
        amount = float(item["amount"])
        category = item["category"]
        total += amount
        if category not in by_category:
            by_category[category] = 0.0
        by_category[category] += amount

    return {
        "total": round(total, 2),
        "by_category": {k: round(v, 2) for k, v in by_category.items()},
    }