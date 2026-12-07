from datetime import date

import pytest

from categorizer import all_categories, get_category, search_by_category, search_by_date


# ---------- get_category() ----------

@pytest.mark.parametrize("description, expected", [
  ("CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042", "Food"),
  ("CONTACTLESS INTERAC PURCHASE - 7939 MARY BROWNS 901", "Food"),
  ("GROCERY STORE #214", "Food"),
  ("PRE-AUTHORIZED DEBIT - CITY UTILITIES", "Utilities"),
  ("ONLINE PURCHASE - AMAZON.COM", "Shopping"),
  ("MONTHLY ACCOUNT FEE", "Bank Fees"),
  ("CHEQUE CLEARED", "Cheques"),
])
def test_get_category_matches_keywords(description, expected):
  assert get_category(description) == expected


def test_get_category_ignores_capitalization():
  assert get_category("tim hortons") == "Food"
  assert get_category("Amazon") == "Shopping"


def test_get_category_unknown_is_other():
  assert get_category("SOME RANDOM SHOP") == "Other"
  assert get_category("") == "Other"


def test_all_categories_ends_with_other():
  categories = all_categories()
  assert categories[-1] == "Other"
  assert "Food" in categories


# ---------- search_by_category() ----------

def test_search_by_category_totals(sample_transactions, capsys):
  search_by_category(sample_transactions, "food", 2026, 9)
  output = capsys.readouterr().out

  assert "'Food' purchases in 9/2026" in output
  assert "TIM HORTONS" in output
  assert "MARY BROWNS" in output
  assert "GROCERY STORE" not in output        # that one is in October
  assert "Total spent on 'Food': $20.57" in output   # 15.72 + 4.85
  assert "Total deposited:        $1000.00" in output
  assert "Left over:              $979.43" in output
  assert "2.1% of the month's deposits" in output


def test_search_by_category_only_that_category(sample_transactions, capsys):
  search_by_category(sample_transactions, "Shopping", 2026, 9)
  output = capsys.readouterr().out
  assert "AMAZON" in output
  assert "TIM HORTONS" not in output
  assert "$29.99" in output


def test_search_by_category_unknown_category(sample_transactions, capsys):
  search_by_category(sample_transactions, "pizza", 2026, 9)
  assert "Unknown category" in capsys.readouterr().out


def test_search_by_category_empty_month(sample_transactions, capsys):
  search_by_category(sample_transactions, "Food", 2027, 1)
  output = capsys.readouterr().out
  assert "(none)" in output
  assert "no deposits that month to compare against" in output


# ---------- search_by_date() ----------

def test_search_by_date_groups_by_category(sample_transactions, capsys):
  search_by_date(sample_transactions, date(2026, 9, 3))
  output = capsys.readouterr().out

  assert "Food:" in output
  assert "Shopping:" in output
  assert "Utilities:" not in output           # that was on 9/4
  assert "Total spent on 09/03/2026:          $34.84" in output   # 4.85 + 29.99
  assert "Deposited in 9/2026 (whole month): $1000.00" in output


def test_search_by_date_no_purchases(sample_transactions, capsys):
  search_by_date(sample_transactions, date(2026, 9, 2))   # payday, no purchases
  output = capsys.readouterr().out
  assert "(none)" in output
  assert "Deposited on 09/02/2026:            $1000.00" in output
