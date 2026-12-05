# Reads RBC bank statments

import csv
import os
from collections import defaultdict
from datetime import datetime
from applepay import get_transactions

from categorizer import all_categories, get_category, search_by_category, search_by_date

def detect_bank(fieldnames):

  header_set = set(fieldnames or [])
  if {"Account Type","Account Number","Transaction Date","Cheque Number","Description 1","Description 2","CAD$","USD$",} <= header_set:
    return "RBC"
  elif {"Date","Transaction","Name","Memo","Amount"} <= header_set:
    return "Tangerine"
  else:
    return "Unknown"

def create_transaction(date, description, amount, category, bank, account_type=None):
  transaction = {
    "date": date,
    "description": description,
    "amount": amount,
    "category": category,
    "bank": bank,
  }
  if account_type:
    transaction["account type"] = account_type
  return transaction

def rbc(reader, transactions, totals):

  for row in reader:
    CAD = row["CAD$"].strip()

    if CAD:
      amount = float(CAD)
      description = row["Description 1"].strip()
      date = datetime.strptime(row["Transaction Date"].strip(), "%m/%d/%Y").date()

      # Purchases are negative, deposits are positive
      kind = "deposits" if amount > 0 else "purchases"
      amount = abs(amount)

  
      temp_transaction = create_transaction(date, description, amount, get_category(description), "RBC", row["Account Type"])  
      transactions[kind].append(temp_transaction)
      totals[kind] += amount

  return transactions, totals

def tangerine(reader, transactions, totals):

  for row in reader:

    amount = float(row["Amount"].strip())
    description = row["Memo"].strip()
    date = datetime.strptime(row["Date"].strip(), "%m/%d/%Y").date()

    # Purchases are negative, deposits are positive
    kind = "deposits" if amount > 0 else "purchases"
    amount = abs(amount)

    temp_transaction = create_transaction(date, description, amount, get_category(description), "Tangerine")
    transactions[kind].append(temp_transaction)
    totals[kind] += amount

  return transactions, totals


def unknown_bank(reader, transactions, totals):
#test for non rbc/tangerine banks
  for row in reader:
    amount = row.get("Amount") or row.get("amount")or row.get("CAD$") or row.get("$CAD") or row.get("$")
    if amount:
      amount = float(amount)
      print(amount) #TEST TO FIX
    else:
      raise ValueError("No found amounts")
  return ValueError("TEST") #TEST TO FIX


def read_transactions(path):
  """Read the CSV and return (transactions, totals), grouped into "deposits" and "purchases"."""
  transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
  totals = defaultdict(float)       # "deposits" / "purchases" -> running total

  with open(path, mode="r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    print("headers", (reader.fieldnames)) #test

    bank = detect_bank(reader.fieldnames)

    print(f"Detected bank: {bank}") #test

    if bank == "RBC":
      transactions, totals = rbc(reader, transactions, totals)

    elif bank == "Tangerine":
      transactions, totals = tangerine(reader, transactions, totals)

    elif bank == "Unknown":
      transactions, totals = unknown_bank(reader, transactions, totals)

    else:
      raise ValueError(f"Error")

  get_transactions(transactions, totals)
  
  return transactions, totals



#moved logic to main.py

if __name__ == "__main__":
  # FIX reads each csv twice, isn't reading the .CSV file from tang.
  csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv")
  for csv_file in os.listdir(csv_folder):
    if csv_file.endswith(".csv" or ".CSV"):
      path = os.path.join(csv_folder, csv_file)
      transactions, totals = read_transactions(path)
      print(f"File: {csv_file}")
      print(f"Total CAD spent: ${round(totals['purchases'], 2)}")
      print("------------")
      print(f"Total CAD deposited: ${round(totals['deposits'], 2)}")
      print("------------")