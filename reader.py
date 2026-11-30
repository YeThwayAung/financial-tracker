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
print("------------")

#user input category 
category = input("Enter a category to search for: ").strip().upper()

#Get deposits and purchases that match the category
matching_deposits = [item for item in deposits if category in item["description"].upper()]
matching_purchases = [item for item in purchases if category in item["description"].upper()]

print(f"\nDeposits matching '{category}':")
for item in matching_deposits:
  print(f"  {item['description']}: ${item['amount']:.2f}")

print(f"\nPurchases matching '{category}':")
for item in matching_purchases:
  print(f"  {item['description']}: ${item['amount']:.2f}")

category_deposited = round(sum(item["amount"] for item in matching_deposits), 2)
category_spent = round(sum(item["amount"] for item in matching_purchases), 2)

print("------------")
print(f"Total CAD deposited for '{category}': ${category_deposited:.2f}")
print(f"Total CAD spent for '{category}': ${category_spent:.2f}")
print(f"Net for '{category}': ${category_deposited - category_spent:.2f}")