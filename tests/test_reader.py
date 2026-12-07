from datetime import date

import pytest

from reader import detect_bank, read_transactions
from transaction import Transaction

RBC_HEADER = "Account Type,Account Number,Transaction Date,Cheque Number,Description 1,Description 2,CAD$,USD$"
TANGERINE_HEADER = "Date,Transaction,Name,Memo,Amount"


def write_csv(folder, name, lines):
  """Write a small CSV file for a test and return its path."""
  path = folder / name
  path.write_text("\n".join(lines) + "\n", encoding="utf-8")
  return path


# ---------- detect_bank() ----------

def test_detect_bank_rbc():
  assert detect_bank(RBC_HEADER.split(",")) == "RBC"


def test_detect_bank_tangerine():
  assert detect_bank(TANGERINE_HEADER.split(",")) == "Tangerine"


def test_detect_bank_extra_columns_still_match():
  assert detect_bank(RBC_HEADER.split(",") + ["Something New"]) == "RBC"


@pytest.mark.parametrize("headers", [
  ["Date", "Amount"],          # not enough columns
  [],                          # empty file
  None,                        # csv gives None for a completely empty file
])
def test_detect_bank_unknown(headers):
  assert detect_bank(headers) == "Unknown"


# ---------- read_transactions() ----------

def test_read_rbc_csv(tmp_path):
  path = write_csv(tmp_path, "rbc.csv", [
    RBC_HEADER,
    "Chequing,00000-0000000,9/1/2026,,CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042,,-4.85,",
    "Chequing,00000-0000000,9/2/2026,,PAYROLL DEPOSIT - ACME CORP,,1450.00,",
    "Chequing,00000-0000000,9/3/2026,,USD ONLY ROW,,,10.00",   # no CAD amount -> skipped
  ])
  transactions, totals = read_transactions(path)

  assert len(transactions["purchases"]) == 1
  assert len(transactions["deposits"]) == 1

  coffee = transactions["purchases"][0]
  assert isinstance(coffee, Transaction)
  assert coffee.date == date(2026, 9, 1)
  assert coffee.amount == 4.85               # stored as positive
  assert coffee.category == "Food"
  assert coffee.bank == "RBC"
  assert coffee.account_type == "Chequing"

  assert totals["purchases"] == pytest.approx(4.85)
  assert totals["deposits"] == pytest.approx(1450.00)


def test_read_tangerine_csv(tmp_path):
  path = write_csv(tmp_path, "tangerine.CSV", [
    TANGERINE_HEADER,
    "9/5/2026,DEBIT,AMAZON,ONLINE PURCHASE - AMAZON.COM,-29.99",
    "9/6/2026,CREDIT,E-TRANSFER,INTERAC E-TRANSFER RECEIVED,65.00",
  ])
  transactions, totals = read_transactions(path)

  assert transactions["purchases"][0].category == "Shopping"
  assert transactions["purchases"][0].bank == "Tangerine"
  assert totals["purchases"] == pytest.approx(29.99)
  assert totals["deposits"] == pytest.approx(65.00)


def test_read_unknown_bank_is_skipped(tmp_path, capsys):
  path = write_csv(tmp_path, "mystery.csv", ["When,What,HowMuch", "9/1/2026,Coffee,-3.00"])
  transactions, totals = read_transactions(path)

  assert transactions["purchases"] == []
  assert totals["purchases"] == 0
  assert "Unrecognized bank format" in capsys.readouterr().out


def test_read_handles_excel_bom(tmp_path):
  # Excel often saves CSVs with an invisible "BOM" character at the start
  path = tmp_path / "excel.csv"
  path.write_text(RBC_HEADER + "\nChequing,0,9/1/2026,,TIM HORTONS,,-2.00,\n", encoding="utf-8-sig")
  transactions, _ = read_transactions(path)
  assert len(transactions["purchases"]) == 1


def test_read_two_files_into_the_same_totals(tmp_path):
  first = write_csv(tmp_path, "a.csv", [RBC_HEADER, "Chequing,0,9/1/2026,,TIM HORTONS,,-5.00,"])
  second = write_csv(tmp_path, "b.csv", [TANGERINE_HEADER, "9/2/2026,DEBIT,X,AMAZON,-10.00"])

  transactions, totals = read_transactions(first)
  transactions, totals = read_transactions(second, transactions, totals)

  assert len(transactions["purchases"]) == 2
  assert totals["purchases"] == pytest.approx(15.00)
