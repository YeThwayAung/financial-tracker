# Groups and summarizes transactions by category

from collections import defaultdict


def filter_by_category(transactions, category):
  """Return (matching, category_totals) for transactions whose description contains category."""
  category = category.strip().upper()
  matching = defaultdict(list)        # "deposits" / "purchases" -> matching transactions
  category_totals = defaultdict(float)  # "deposits" / "purchases" -> total of matches

  for kind, items in transactions.items():
    for item in items:
      if category in item["description"].upper():
        matching[kind].append(item)
        category_totals[kind] += item["amount"]

  return matching, category_totals


def print_category_report(category, matching, category_totals):
  """Print the matching transactions and the totals for one category."""
  category = category.strip().upper()

  print(f"\nDeposits matching '{category}':")
  for item in matching["deposits"]:
    print(f"  {item['description']}: ${item['amount']:.2f}")

  print(f"\nPurchases matching '{category}':")
  for item in matching["purchases"]:
    print(f"  {item['description']}: ${item['amount']:.2f}")

  category_deposited = round(category_totals["deposits"], 2)
  category_spent = round(category_totals["purchases"], 2)

  print("------------")
  print(f"Total CAD deposited for '{category}': ${category_deposited:.2f}")
  print(f"Total CAD spent for '{category}': ${category_spent:.2f}")
  print(f"Net for '{category}': ${category_deposited - category_spent:.2f}")
