# Reads RBC bank statments

import csv
import os
from collections import defaultdict
from datetime import datetime

from categorizer import all_categories, get_category, search_by_category, search_by_date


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
        date = datetime.strptime(row["Transaction Date"].strip(), "%m/%d/%Y").date()

        # Purchases are negative, deposits are positive
        kind = "deposits" if amount > 0 else "purchases"
        amount = abs(amount)

        transactions[kind].append({
          "date": date,
          "description": description,
          "amount": amount,
          "category": get_category(description),
        })
        totals[kind] += amount

  return transactions, totals


def ask_month():
  """Keep asking until the user enters a valid month like 9/2026. Returns (year, month)."""
  while True:
    text = input("Enter a month (MM/YYYY, e.g. 9/2026): ").strip()
    try:
      parsed = datetime.strptime(text, "%m/%Y")
      return parsed.year, parsed.month
    except ValueError:
      print("Invalid month, try again.")


def ask_date():
  """Keep asking until the user enters a valid date like 9/3/2026."""
  while True:
    text = input("Enter a date (MM/DD/YYYY, e.g. 9/3/2026): ").strip()
    try:
      return datetime.strptime(text, "%m/%d/%Y").date()
    except ValueError:
      print("Invalid date, try again.")


def main():
  transactions, totals = read_transactions(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_transactions.csv"))

  print(f"Total CAD spent: ${round(totals['purchases'], 2)}")
  print("------------")
  print(f"Total CAD deposited: ${round(totals['deposits'], 2)}")
  print("------------")

  print("Search by:")
  print("  1. Category (for a month)")
  print("  2. Date")
  choice = input("Choose 1 or 2: ").strip()

  if choice == "1":
    category = input(f"Enter a category ({', '.join(all_categories())}): ")
    year, month = ask_month()
    search_by_category(transactions, category, year, month)
  elif choice == "2":
    search_by_date(transactions, ask_date())
  else:
    print("Invalid choice.")


if __name__ == "__main__":
  main()
