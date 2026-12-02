# Reads RBC bank statments

import csv
import os
from collections import defaultdict

from categorizer import filter_by_category, print_category_report


def read_transactions(path):
  """Read the CSV and return (transactions, totals), grouped into "deposits" and "purchases"."""
  transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
  totals = defaultdict(float)       # "deposits" / "purchases" -> running total

  with open(path, mode="r", newline="", encoding="utf-8") as file:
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

  return transactions, totals


def main():
  transactions, totals = read_transactions(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_transactions.csv"))

  print(f"Total CAD spent: ${round(totals['purchases'], 2)}")
  print("------------")
  print(f"Total CAD deposited: ${round(totals['deposits'], 2)}")
  print("------------")

  #user input category
  category = input("Enter a category to search for: ")

  matching, category_totals = filter_by_category(transactions, category)
  print_category_report(category, matching, category_totals)


if __name__ == "__main__":
  main()
