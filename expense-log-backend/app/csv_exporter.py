import csv
import io

def export_expenses_to_csv(expenses: list[dict]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "description", "amount", "category"])

    for item in expenses:
        description = str(item["description"])
        if description.startswith(("=", "+", "-", "@", "\t", "\r")):
            description = f"'{description}'"

        category = str(item["category"])
        if category.startswith(("=", "+", "-", "@", "\t", "\r")):
            category = f"'{category}'"

        writer.writerow([
            item["id"],
            description,
            f"{item['amount']:.2f}",
            category
        ])
    return output.getvalue()