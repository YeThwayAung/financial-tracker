# Shared setup for all tests. pytest loads this file automatically.

import os
import sys
from collections import defaultdict
from datetime import date

import pytest

# Let the tests import main.py, reader.py, etc. from the folder above
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transaction import Transaction  # noqa: E402


def make(day, description, amount, category="Other", bank="RBC", month=9, year=2026):
  """Quick way to build a Transaction in a test, e.g. make(3, "TIM HORTONS", 4.85, "Food")."""
  return Transaction(date(year, month, day), description, amount, category, bank)


@pytest.fixture
def sample_transactions():
  """A small, made-up statement covering August, September and October 2026."""
  transactions = defaultdict(list)
  transactions["purchases"] = [
    make(1, "CONTACTLESS INTERAC PURCHASE - MARY BROWNS 901", 15.72, "Food"),
    make(3, "CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042", 4.85, "Food"),
    make(3, "ONLINE PURCHASE - AMAZON.COM", 29.99, "Shopping"),
    make(4, "PRE-AUTHORIZED DEBIT - CITY UTILITIES", 112.40, "Utilities"),
    make(28, "ONLINE PURCHASE - AMAZON.COM", 10.00, "Shopping", month=8),
    make(5, "GROCERY STORE #214", 120.00, "Food", month=10),
  ]
  transactions["deposits"] = [
    make(2, "PAYROLL DEPOSIT - ACME CORP", 1000.00),
    make(5, "PAYROLL DEPOSIT - ACME CORP", 1000.00, month=10),
  ]
  return transactions
