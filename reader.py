# Reads RBC bank statments

import csv

deposits = []
purchases = []

with open("sample_transactions.csv", mode="r", newline="", encoding="utf-8") as file:
  reader = csv.DictReader(file)

  for row in reader:
    CAD = row["CAD$"].strip()

    if CAD:
      amount = float(CAD)
      description = row["Description 1"].strip()
      
      if amount > 0: # Purchases are negative, therefore this appends depodits
        deposits.append({"description": description, "amount": amount})
      else:
        amount = abs(float(CAD))
        purchases.append({"description": description, "amount": amount})



total_spent = sum(item["amount"] for item in purchases).__round__(2)
total_deposited = sum(item["amount"] for item in deposits).__round__(2)

print(f"Total CAD spent: ${total_spent}")
print("------------")
print(f"Total CAD deposited: ${total_deposited}")