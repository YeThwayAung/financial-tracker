# Reads RBC bank statments

import csv
from collections import defaultdict

transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
totals = defaultdict(float)       # "deposits" / "purchases" -> running total

with open("sample_transactions.csv", mode="r", newline="", encoding="utf-8") as file:
  reader = csv.DictReader(file)

  for row in reader:
    CAD = row["CAD$"].strip()

    if CAD:
      amount = float(CAD)
      description = row["Description 1"].strip()

      # Purchases are negative, deposits are positive
      kind = "deposits" if amount > 0 else "purchases"
      amount = abs(amount)

      transactions[kind].append({"description": description, "amount": amount})
      totals[kind] += amount


print(f"Total CAD spent: ${round(totals['purchases'], 2)}")
print("------------")
print(f"Total CAD deposited: ${round(totals['deposits'], 2)}")
print("------------")

#user input category 
category = input("Enter a category to search for: ").strip().upper()

#Get deposits and purchases that match the category
matching = defaultdict(list)
category_totals = defaultdict(float)

for kind, items in transactions.items():
  for item in items:
    if category in item["description"].upper():
      matching[kind].append(item)
      category_totals[kind] += item["amount"]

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
