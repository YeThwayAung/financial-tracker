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
  """Skip CSVs from banks we don't support yet, without crashing the program."""
  print("Unrecognized bank format, skipping this file (supported: RBC, Tangerine).")
  return transactions, totals


def read_transactions(path, transactions=None, totals=None):
  """Read one CSV and add its rows to (transactions, totals), grouped into "deposits" and "purchases".

  Pass in existing transactions/totals to combine several files; leave them out to start fresh.
  """
  if transactions is None:
    transactions = defaultdict(list)  # "deposits" / "purchases" -> list of transactions
  if totals is None:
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

  return transactions, totals


def load_all_transactions(csv_folder):
  """Read every CSV in csv_folder, then add the Apple Pay transactions once."""
  transactions = defaultdict(list)
  totals = defaultdict(float)

  for csv_file in sorted(os.listdir(csv_folder)):
    if csv_file.lower().endswith(".csv"):  # matches .csv and .CSV
      read_transactions(os.path.join(csv_folder, csv_file), transactions, totals)

  # Apple Pay comes from Google Sheets, not a CSV, so only add it once
  get_transactions(transactions, totals)

  return transactions, totals


#moved logic to main.py

if __name__ == "__main__":
  # Prints totals for each CSV file separately (Apple Pay not included)
  csv_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv")
  for csv_file in os.listdir(csv_folder):
    if csv_file.lower().endswith(".csv"):  # matches .csv and .CSV
      path = os.path.join(csv_folder, csv_file)
      transactions, totals = read_transactions(path)
      print(f"File: {csv_file}")
      print(f"Total CAD spent: ${round(totals['purchases'], 2)}")
      print("------------")
      print(f"Total CAD deposited: ${round(totals['deposits'], 2)}")
      print("------------")