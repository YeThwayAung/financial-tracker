from collections import defaultdict
from datetime import datetime
import os

from applepay import get_transactions
from reader import read_transactions
from categorizer import all_categories, search_by_category, search_by_date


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


def add_source(name, transactions, totals, all_transactions, all_totals):
  """Print one source's totals, then merge its transactions into the combined ones."""
  print(f"{name}:")
  print(f"  Total CAD spent: ${totals['purchases']:.2f}")
  print(f"  Total CAD deposited: ${totals['deposits']:.2f}")
  print("------------")

  for kind, items in transactions.items():
    all_transactions[kind].extend(items)
  for kind, amount in totals.items():
    all_totals[kind] += amount


def main():
  # Every source gets merged into these, so the searches see all transactions
  all_transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
  all_totals = defaultdict(float)       # "deposits" / "purchases" -> combined total

  # Apple Pay (Google Sheets), read once
  apple_transactions, apple_totals = get_transactions()
  add_source("Apple Pay", apple_transactions, apple_totals, all_transactions, all_totals)

  # Every bank CSV in the csv/ folder (.csv and .CSV)
  csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv")
  for csv_file in sorted(os.listdir(csv_folder)):
    if csv_file.lower().endswith(".csv"):
      transactions, totals = read_transactions(os.path.join(csv_folder, csv_file))
      add_source(f"File {csv_file}", transactions, totals, all_transactions, all_totals)

  print(f"Complete Total CAD spent: ${all_totals['purchases']:.2f}")
  print(f"Complete Total CAD deposited: ${all_totals['deposits']:.2f}")
  print("------------")

  print("Search by:")
  print("  1. Category (for a month)")
  print("  2. Date")
  choice = input("Choose 1 or 2: ").strip()

  if choice == "1":
    category = input(f"Enter a category ({', '.join(all_categories())}): ")
    year, month = ask_month()
    search_by_category(all_transactions, category, year, month)
  elif choice == "2":
    search_by_date(all_transactions, ask_date())
  else:
    print("Invalid choice.")


if __name__ == "__main__":
  main()
