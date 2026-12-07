import pytest

from insights import compare_months, describe_change, merchant_name, money, previous_month, top_spending


# ---------- small helpers ----------

@pytest.mark.parametrize("description, expected", [
  ("CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042", "Tim Hortons"),
  ("CONTACTLESS INTERAC PURCHASE - 7939 MARY BROWNS 901", "Mary Browns"),
  ("ONLINE PURCHASE - AMAZON.COM", "Amazon"),
  ("Tim Hortons", "Tim Hortons"),
  ("Amazon", "Amazon"),
])
def test_merchant_name(description, expected):
  assert merchant_name(description) == expected


def test_previous_month():
  assert previous_month(2026, 10) == (2026, 9)
  assert previous_month(2026, 1) == (2025, 12)    # January -> December of last year


def test_money_puts_minus_sign_first():
  assert money(12.5) == "$12.50"
  assert money(-268.7) == "-$268.70"
  assert money(0) == "$0.00"


@pytest.mark.parametrize("old, new, expected", [
  (100, 129, "up $29.00 (+29%)"),
  (100, 50, "down $50.00 (-50%)"),
  (100, 100, "no change"),
  (0, 25, "new (+$25.00)"),
])
def test_describe_change(old, new, expected):
  assert describe_change(old, new) == expected


# ---------- top_spending() ----------

def test_top_spending_all_time(sample_transactions, capsys):
  top_spending(sample_transactions)
  output = capsys.readouterr().out

  lines = output.splitlines()
  first_biggest = lines[lines.index("Top 5 biggest purchases (all time):") + 1]
  assert "$  120.00" in first_biggest                      # grocery is the biggest
  assert "Top 3 categories by money spent (all time):" in output
  assert "Total spent (all time): $292.96 across 6 purchases" in output


def test_top_spending_one_month(sample_transactions, capsys):
  top_spending(sample_transactions, 2026, 9)
  output = capsys.readouterr().out
  assert "Grocery" not in output                           # October purchase left out
  assert "Total spent (9/2026): $162.96 across 4 purchases" in output


def test_top_spending_category_percentages(sample_transactions, capsys):
  top_spending(sample_transactions, 2026, 9)
  output = capsys.readouterr().out
  assert "Utilities   69.0% of spending" in output         # 112.40 / 162.96


def test_top_spending_empty_month(sample_transactions, capsys):
  top_spending(sample_transactions, 2030, 1)
  assert "No purchases for 1/2030." in capsys.readouterr().out


# ---------- compare_months() ----------

def test_compare_months(sample_transactions, capsys):
  compare_months(sample_transactions, 2026, 10)
  output = capsys.readouterr().out

  assert "Spending: 10/2026 vs 9/2026" in output
  food = next(line for line in output.splitlines() if line.strip().startswith("Food"))
  assert "$20.57" in food and "$120.00" in food and "up $99.43" in food
  utilities = next(line for line in output.splitlines() if line.strip().startswith("Utilities"))
  assert "down $112.40 (-100%)" in utilities


def test_compare_months_across_new_year(sample_transactions, capsys):
  compare_months(sample_transactions, 2027, 1)
  output = capsys.readouterr().out
  assert "Spending: 1/2027 vs 12/2026" in output
  assert "No purchases in 12/2026 or 1/2027." in output
