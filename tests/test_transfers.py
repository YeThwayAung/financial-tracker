"""Check matching rules and the combined totals on synthetic statements."""

from datetime import date

import main
from test_reader import RBC_HEADER, TANGERINE_HEADER, write_csv
from transaction import Transaction
from transfers import separate_internal_transfers


def test_combined_import_excludes_transfers_and_payoffs(tmp_path, monkeypatch):
  csv_folder = tmp_path / "csv"
  csv_folder.mkdir()
  write_csv(csv_folder, "chequing.csv", [
    RBC_HEADER,
    "Chequing,DEMO-1,9/1/2026,,PAYROLL,,1200.00,",
    "Chequing,DEMO-1,9/2/2026,,GROCERY,, -50.00,",
    "Chequing,DEMO-1,9/4/2026,,E-TRANSFER TO OWN TANGERINE,, -300.00,",
    "Chequing,DEMO-1,9/6/2026,,PAYMENT TO OWN RBC VISA,, -200.00,",
  ])
  write_csv(csv_folder, "visa.csv", [
    RBC_HEADER,
    "Visa,DEMO-2,9/3/2026,,AMAZON,,-200.00,",
    "Visa,DEMO-2,9/7/2026,,PAYMENT RECEIVED FROM OWN CHEQUING,,200.00,",
  ])
  write_csv(csv_folder, "savings.csv", [
    TANGERINE_HEADER,
    "9/5/2026,CREDIT,Own RBC Chequing,E-TRANSFER FROM OWN RBC,300.00",
    "9/8/2026,CREDIT,Customer,INTERAC E-TRANSFER RECEIVED - TUTORING,75.00",
  ])
  monkeypatch.setattr(main, "__file__", str(tmp_path / "main.py"))

  transactions, totals = main.load_everything(False)

  assert totals["purchases"] == 250
  assert totals["deposits"] == 1275
  assert {item.description for item in transactions["purchases"]} == {"GROCERY", "AMAZON"}
  assert any(item.amount == 75 for item in transactions["deposits"])
  assert {outgoing.amount for outgoing, _ in transactions["transfers"]} == {200, 300}


def transfer_row(description, bank):
  return Transaction(date(2026, 9, 4), description, 75.0, "Other", bank)


def test_same_amount_external_e_transfer_stays_in_totals():
  outgoing = transfer_row("E-TRANSFER TO OWN TANGERINE", "RBC")
  incoming = transfer_row("E-TRANSFER RECEIVED - TUTORING", "Tangerine")
  transactions = {"purchases": [outgoing], "deposits": [incoming]}

  assert separate_internal_transfers(transactions) == ([], 0)
  assert transactions["purchases"] == [outgoing]
  assert transactions["deposits"] == [incoming]


def test_ambiguous_transfer_candidates_stay_in_totals():
  outgoing = transfer_row("E-TRANSFER TO OWN TANGERINE", "RBC")
  incoming = transfer_row("E-TRANSFER FROM OWN RBC", "Tangerine")
  transactions = {"purchases": [outgoing], "deposits": [incoming, incoming]}

  assert separate_internal_transfers(transactions) == ([], 1)
  assert transactions["purchases"] == [outgoing]
  assert transactions["deposits"] == [incoming, incoming]
