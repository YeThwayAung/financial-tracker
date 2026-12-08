"""Tag if transactions are imported from bank statements or Apple Pay."""

from dataclasses import dataclass, field
from datetime import date as Date


@dataclass
class Transaction:
  """A single purchase or deposit.

  The amount is always positive; whether it is a purchase or a deposit is
  decided by which list ("purchases" or "deposits") it is stored in.
  """
  date: Date
  description: str
  amount: float
  category: str
  bank: str                       # "RBC", "Tangerine" or "Apple Pay"
  account_type: str | None = None  # e.g. "Chequing" or the Apple Pay card name

  account_id: str | None = field(default=None, repr=False, compare=False)
  transfer_details: str = field(default="", repr=False, compare=False)

  def in_month(self, year, month):
    """True if this transaction happened in the given month."""
    return self.date.year == year and self.date.month == month

  def __str__(self):
    """How a transaction is printed in lists, e.g. "09/03/2026  TIM HORTONS #1042: $4.85"."""
    return f"{self.date:%m/%d/%Y}  {self.description}: ${self.amount:.2f}"
