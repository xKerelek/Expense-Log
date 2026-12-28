from app.summary import summarize_expenses

def test_summary_for_empty_list():
    result = summarize_expenses([])
    assert result == {"total": 0.0, "by_category": {}}

def test_summary_calculates_total_and_category_totals():
    expenses = [
        {"description": "Kawa", "amount": 10.10, "category": "Jedzenie"},
        {"description": "Obiad", "amount": 20.20, "category": "Jedzenie"},
        {"description": "Bilet", "amount": 15.00, "category": "Transport"},
    ]

    result = summarize_expenses(expenses)
    assert result["total"] == 45.3
    assert result["by_category"] == {
        "Jedzenie": 30.3,
        "Transport": 15.0,
    }