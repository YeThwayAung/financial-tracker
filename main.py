from reader import load_all_transactions
from categorizer import all_categories, get_category, search_by_category, search_by_date

import os
from datetime import datetime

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
    # Reads every bank CSV in the csv/ folder (.csv and .CSV), plus Apple Pay from Google Sheets once
    csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv")
    transactions, totals = load_all_transactions(csv_folder)

    print(f"Total CAD spent: ${totals['purchases']:.2f}")
    print("------------")
    print(f"Total CAD deposited: ${totals['deposits']:.2f}")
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