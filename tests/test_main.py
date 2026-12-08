"""Exercise startup choices and recovery using synthetic bank data."""

import pytest

import main


@pytest.mark.parametrize(("choice", "expected"), [("1", True), ("2", False)])
def test_startup_uses_numbered_apple_pay_choice(monkeypatch, choice, expected):
  answers = iter(["invalid", choice, "q"])
  selected_sources = []
  monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

  def fake_load(include_apple_pay):
    selected_sources.append(include_apple_pay)
    return {}, {}

  monkeypatch.setattr(main, "load_everything", fake_load)
  main.main()

  assert selected_sources == [expected]


def test_missing_bank_folder_has_clear_message(tmp_path, monkeypatch, capsys):
  monkeypatch.setattr(main, "__file__", str(tmp_path / "main.py"))

  transactions, totals = main.load_everything(False)

  assert transactions["purchases"] == []
  assert totals["deposits"] == 0
  assert "No csv/ folder found" in capsys.readouterr().out


def test_apple_pay_failure_keeps_bank_totals(tmp_path, monkeypatch, capsys):
  csv_folder = tmp_path / "csv"
  csv_folder.mkdir()
  (csv_folder / "example.csv").write_text(
    "Date,Transaction,Name,Memo,Amount\n9/1/2026,CREDIT,Demo,PAYROLL,25.00\n",
    encoding="utf-8",
  )
  monkeypatch.setattr(main, "__file__", str(tmp_path / "main.py"))

  def unavailable():
    raise OSError("Fake Google connection failure")

  monkeypatch.setattr(main, "get_transactions", unavailable)

  transactions, totals = main.load_everything(True)

  assert totals["deposits"] == 25
  assert transactions["deposits"][0].description == "PAYROLL"
  assert "Continuing with bank statements only" in capsys.readouterr().out
