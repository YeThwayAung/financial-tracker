"""Load transaction sources and run the terminal spending menu."""

from collections import defaultdict
from datetime import datetime
from pathlib import Path

from google.auth.exceptions import GoogleAuthError
from googleapiclient.errors import Error as GoogleApiError
from oauthlib.oauth2 import OAuth2Error

from applepay import get_transactions
from reader import read_transactions
from categorizer import all_categories, search_by_category, search_by_date
from duplicates import remove_duplicates
from transfers import separate_internal_transfers
from insights import compare_months, top_spending


def ask_month():
  """Keep asking until the user enters a valid month like 9/2026. Returns (year, month)."""
  while True:
    text = input("Enter a month (MM/YYYY, e.g. 9/2026): ").strip()
    try:
      parsed = datetime.strptime(text, "%m/%Y")
      return parsed.year, parsed.month
    except ValueError:
      print("Invalid month, try again.")


def ask_month_or_all():
  """Like ask_month(), but pressing Enter means "all time". Returns (year, month) or (None, None)."""
  while True:
    text = input("Enter a month (MM/YYYY), or press Enter for all time: ").strip()
    if not text:
      return None, None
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


def load_everything(loadapplepay=True):
  """Load all data from bank CSV's and optionally Apple Pay purchases from Google Sheets"""
  # Every source gets merged into these, so the searches see all transactions
  all_transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
  all_totals = defaultdict(float)       # "deposits" / "purchases" -> combined total

  # Every bank CSV in the csv/ folder (.csv and .CSV)
  csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv")
  try:
    statement_paths = sorted(csv_folder.iterdir())
  except FileNotFoundError:
    print("No csv/ folder found.")
    statement_paths = []

  for csv_file in statement_paths:
    if csv_file.is_file() and csv_file.suffix.lower() == ".csv":
      transactions, totals = read_transactions(csv_file)
      add_source(f"File {csv_file.name} (before transfer matching)", transactions, totals,
                 all_transactions, all_totals)

  pairs, ambiguous_count = separate_internal_transfers(all_transactions)
  if pairs:
    print(f"Excluded {len(pairs)} matched internal transfer/card payment pair(s).")
  if ambiguous_count:
    print(f"Kept {ambiguous_count} outgoing row(s) with ambiguous transfer matches.")
  for kind in ("purchases", "deposits"):
    all_totals[kind] = sum(item.amount for item in all_transactions[kind])

  # Apple Pay (Google Sheets), read once. Banks come first so we can spot duplicates:
  # a tap with Apple Pay is charged to a real card, so it can also be on a bank statement.

  if loadapplepay:
    try:
      apple_transactions, _ = get_transactions()
    except (GoogleAuthError, GoogleApiError, OAuth2Error, OSError, ValueError):
      print("Could not import Apple Pay.")
    else:
      new_purchases, duplicates = remove_duplicates(
        apple_transactions["purchases"], all_transactions["purchases"],
      )
      apple_transactions["purchases"] = new_purchases
      apple_totals = defaultdict(float)
      for kind, items in apple_transactions.items():
        apple_totals[kind] = sum(item.amount for item in items)

      add_source("Apple Pay", apple_transactions, apple_totals, all_transactions, all_totals)
      if duplicates:
        print(f"Skipped {len(duplicates)} Apple Pay purchase(s) already on a bank statement:")
        for item in duplicates:
          print(f"  {item}")
        print("------------")

  print(f"Complete Total CAD spent: ${all_totals['purchases']:.2f}")
  print(f"Complete Total CAD deposited: ${all_totals['deposits']:.2f}")
  print("------------")

  return all_transactions, all_totals


def ask_apple_pay():
  """Ask user if they want to include Apple Pay and log into Google."""
  while True:
    if not (os.path.exists("credentials.json") and os.path.exists("token.json")):
      print("Credentials for Google Sheets API not found (required for Apple Pay).")
      applepay_choice = input("Wha would you like to do?\n  1. Authenticate with Google (Opens browser and asks you to log in with google account)\n  2. Skip Apple Pay")

      if applepay_choice == "1":
        applepay = True
        break
      elif applepay_choice == "2":
        applepay = False
        break
      else:
        print("Invalid choice, please pick 1 or 2.")

    else:
      applepay = True
      break


def main():
  """Loads all financial data and asks user for what reports they want."""
  
  include_apple_pay = ask_apple_pay()

  all_transactions, all_totals = load_everything(include_apple_pay)

  while True:
    print("\nWhat would you like to do?")
    print("  1. Search by category (for a month)")
    print("  2. Search by date")
    print("  3. Show overall totals")
    print("  4. Top spending (biggest purchases and categories)")
    print("  5. Compare a month with the month before")
    print("  q. Quit")

    try:
      choice = input("Choose 1-5 or q: ").strip().lower()
    except (EOFError, KeyboardInterrupt):  # Ctrl+Z / Ctrl+C
      choice = "q"

    if choice == "1":
      category = input(f"Enter a category ({', '.join(all_categories())}): ")
      year, month = ask_month()
      search_by_category(all_transactions, category, year, month)
    elif choice == "2":
      search_by_date(all_transactions, ask_date())
    elif choice == "3":
      print(f"\nComplete Total CAD spent: ${all_totals['purchases']:.2f}")
      print(f"Complete Total CAD deposited: ${all_totals['deposits']:.2f}")
    elif choice == "4":
      year, month = ask_month_or_all()
      top_spending(all_transactions, year, month)
    elif choice == "5":
      year, month = ask_month()
      compare_months(all_transactions, year, month)
    elif choice in ("q", "quit", "exit"):
      print("Goodbye!")
      break
    else:
      print("Invalid choice, please pick 1-5 or q.")


if __name__ == "__main__":
  main()
