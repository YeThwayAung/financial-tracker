from datetime import date

import pytest

from transaction import Transaction


def test_transaction_fields():
  t = Transaction(date(2026, 9, 3), "TIM HORTONS #1042", 4.85, "Food", "RBC", "Chequing")
  assert t.amount == 4.85
  assert t.category == "Food"
  assert t.account_type == "Chequing"


def test_account_type_is_optional():
  t = Transaction(date(2026, 9, 3), "COFFEE", 2.00, "Food", "Tangerine")
  assert t.account_type is None


def test_in_month():
  t = Transaction(date(2026, 9, 3), "COFFEE", 2.00, "Food", "RBC")
  assert t.in_month(2026, 9)
  assert not t.in_month(2026, 10)
  assert not t.in_month(2025, 9)


def test_printing_a_transaction():
  t = Transaction(date(2026, 9, 3), "TIM HORTONS #1042", 4.85, "Food", "RBC")
  assert str(t) == "09/03/2026  TIM HORTONS #1042: $4.85"


def test_typo_in_field_name_is_an_error():
  t = Transaction(date(2026, 9, 3), "COFFEE", 2.00, "Food", "RBC")
  with pytest.raises(AttributeError):
    t.ammount
