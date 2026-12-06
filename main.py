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
    csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv" or "CSV") #still doesn't open tang. csv
    for csv_file in os.listdir(csv_folder):
        if csv_file.endswith(".csv" or ".CSV"):
            path = os.path.join(csv_folder, csv_file)
            transactions, totals = read_transactions(path)
            print(f"File: {csv_file}")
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