"""Detect and import supported bank statements."""

import csv
from abc import ABC, abstractmethod
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Iterable, Protocol

from categorizer import get_category
from transaction import Transaction

Row = dict[str, str | None]
ParsedRow = tuple[str, Transaction]

RBC_HEADERS = {
  "Account Type", "Account Number", "Transaction Date", "Cheque Number",
  "Description 1", "Description 2", "CAD$", "USD$",
}
TANGERINE_HEADERS = {"Date", "Transaction", "Name", "Memo", "Amount"}


class InvalidTransactionError(ValueError):
  """A supported statement row has an invalid date or amount."""


class RowParser(Protocol):
  """Interface used by the import loop to parse rows from either bank."""

  def parse_row(self, row: Row) -> ParsedRow | None:
    """Determine if a row is valid and parse it into a transaction."""
    ...


def detect_bank(fieldnames):
  """Checks CSV headers to check if they match supported banks."""
  headers = set(fieldnames or [])
  if RBC_HEADERS <= headers:
    return "RBC"
  if TANGERINE_HEADERS <= headers: #Also works with Scotiabank
    return "Tangerine"
  return "Unknown"


class StatementReader(ABC):
  """Read statement rows using a bank-specific parser."""

  def read(self, rows: Iterable[Row], source, transactions, totals):
    """Read and parse rows from a statement."""
    return read_rows(self, rows, source, transactions, totals)

  @abstractmethod
  def parse_row(self, row: Row) -> ParsedRow | None:
    """Return a transaction and its group, or skip an unsupported row."""

  def create_transaction(
    self, raw_date, raw_amount, description, bank,
    *, account_type=None, account_id=None, transfer_details="",
  ) -> ParsedRow:
    """Take values and create a standardized transaction."""
    try:
      transaction_date = datetime.strptime((raw_date or "").strip(), "%m/%d/%Y").date()
    except ValueError as error:
      raise InvalidTransactionError("invalid or missing transaction date") from error

    try:
      amount = Decimal((raw_amount or "").strip())
    except InvalidOperation as error:
      raise InvalidTransactionError("invalid or missing amount") from error
    if not amount.is_finite() or abs(amount) > Decimal("1e308"):
      raise InvalidTransactionError("amount must be a finite supported number")

    kind = "deposits" if amount > 0 else "purchases"
    transaction = Transaction(
      transaction_date, description, float(abs(amount)), get_category(description), bank,
      account_type=account_type, account_id=account_id, transfer_details=transfer_details,
    )
    return kind, transaction


class RBCReader(StatementReader):
  """Parse RBC CAD transactions and retain account and description details."""

  def parse_row(self, row: Row) -> ParsedRow | None:
    """Parse rows for RBC."""
    amount = (row.get("CAD$") or "").strip()
    if not amount and (row.get("USD$") or "").strip():
      return None
    return self.create_transaction(
      row.get("Transaction Date"), amount, (row.get("Description 1") or "").strip(), "RBC",
      account_type=(row.get("Account Type") or "").strip() or None,
      account_id=(row.get("Account Number") or "").strip() or None,
      transfer_details=row.get("Description 2") or "",
    )


class TangerineReader(StatementReader):
  """Parse Tangerine transactions and retain the Name field for matching."""

  def parse_row(self, row: Row) -> ParsedRow:
    """Parse rows for Tangerine."""
    return self.create_transaction(
      row.get("Date"), row.get("Amount"), (row.get("Memo") or "").strip(), "Tangerine",
      transfer_details=row.get("Name") or "",
    )


def read_rows(parser: RowParser, rows: Iterable[Row], source, transactions, totals):
  """Accumulate rows from any parser implementing the row interface."""
  for line_number, row in enumerate(rows, start=2):
    try:
      parsed = parser.parse_row(row)
    except InvalidTransactionError as error:
      print(f"Skipping {source} row {line_number}: {error}")
      continue
    if parsed is not None:
      kind, transaction = parsed
      transactions[kind].append(transaction)
      totals[kind] += transaction.amount
  return transactions, totals


def read_transactions(path, transactions=None, totals=None):
  """Import one bank CSV, optionally adding to existing transactions and totals."""
  if transactions is None:
    transactions = defaultdict(list)
  if totals is None:
    totals = defaultdict(float)

  with open(path, newline="", encoding="utf-8-sig") as file:
    rows = csv.DictReader(file)
    bank = detect_bank(rows.fieldnames)
    print(f"Detected bank: {bank}")
    reader_type = {"RBC": RBCReader, "Tangerine": TangerineReader}.get(bank)
    if reader_type is None:
      print("Unrecognized bank format, skipping this file (supported: RBC, Tangerine).")
      return transactions, totals
    return reader_type().read(rows, path, transactions, totals)
