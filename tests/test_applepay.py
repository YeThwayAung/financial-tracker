# Tests Apple Pay parsing with a FAKE Google Sheet, so no internet or login is needed.

from datetime import date

import pytest

import applepay
from transaction import Transaction


class FakeSheetService:
  """Pretends to be the Google Sheets API and returns the rows we give it."""

  def __init__(self, rows):
    self.rows = rows

  def spreadsheets(self):
    return self

  def values(self):
    return self

  def get(self, **kwargs):
    return self

  def execute(self):
    return {"values": self.rows}


@pytest.fixture
def fake_sheet(monkeypatch):
  """Call fake_sheet([...rows...]) to make get_transactions() read those rows."""
  def use_rows(rows):
    monkeypatch.setattr(applepay, "authenticate", lambda: None)
    monkeypatch.setattr(applepay, "build", lambda *args, **kwargs: FakeSheetService(rows))
  return use_rows


# ---------- parse_sheet_date() ----------

def test_parse_sheet_date_formats():
  assert applepay.parse_sheet_date("9/3/2026") == date(2026, 9, 3)
  assert applepay.parse_sheet_date("2026-09-03") == date(2026, 9, 3)


def test_parse_sheet_date_blank_is_none():
  assert applepay.parse_sheet_date("   ") is None


def test_parse_sheet_date_bad_format_raises():
  with pytest.raises(ValueError):
    applepay.parse_sheet_date("Sept 3rd")


# ---------- get_transactions() ----------

def test_get_transactions_reads_rows(fake_sheet):
  fake_sheet([
    ["9/3/2026", "Tim Hortons", "4.85", "Visa"],
    ["2026-09-07", "Amazon", "$1,229.99", "Visa"],   # dollar sign and comma
  ])
  transactions, totals = applepay.get_transactions()

  purchases = transactions["purchases"]
  assert len(purchases) == 2
  assert all(isinstance(t, Transaction) for t in purchases)

  coffee, laptop = purchases
  assert coffee.date == date(2026, 9, 3)
  assert coffee.category == "Food"
  assert coffee.bank == "Apple Pay"
  assert coffee.account_type == "Visa"
  assert laptop.amount == 1229.99
  assert totals["purchases"] == pytest.approx(1234.84)


def test_get_transactions_skips_rows_without_amount(fake_sheet):
  fake_sheet([
    ["", "TEST", "", ""],                 # blank test row
    ["9/3/2026", "Tim Hortons"],          # short row, missing amount and card
  ])
  transactions, totals = applepay.get_transactions()
  assert transactions["purchases"] == []
  assert totals["purchases"] == 0


def test_get_transactions_negative_amount_is_stored_positive(fake_sheet):
  fake_sheet([["9/3/2026", "Tim Hortons", "-4.85", "Visa"]])
  transactions, _ = applepay.get_transactions()
  assert transactions["purchases"][0].amount == 4.85


def test_get_transactions_empty_sheet(fake_sheet):
  fake_sheet([])
  transactions, totals = applepay.get_transactions()
  assert transactions["purchases"] == []
