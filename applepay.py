"""Read Apple Pay transactions collected in Google Sheets."""

#pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from categorizer import get_category
from transaction import Transaction

SPREADSHEET_ID = "1-3FZFqmqwJUvteMzXYXlHu2s2lLof2bj4CZYFZAWZBk"

# Start of AI snippet
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]

RANGE = "Transactions!A2:D"

# Look for the login files next to this script, so it works from any folder
BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

def authenticate():
    """Checks for Google credentials, otherwise prompts the user to log in."""
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_FILE.write_text(creds.to_json())

    return creds


def parse_sheet_date(raw_date: str):
    """Checks for valid date format in sheet, otherwise returns None."""
    cleaned = raw_date.strip()
    if not cleaned:
        return None  # Handles blank cells like the TEST row
    for fmt in ("%m/%d/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date format: {cleaned!r}")

def get_transactions():
    """Gets Apple Pay transactions from the Google Sheet."""
    creds = authenticate()

    service = build("sheets", "v4", credentials=creds)

    response = service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGE,
        valueRenderOption="FORMATTED_VALUE"
    ).execute()
    # End of AI snippet

    transactions = defaultdict(list)  
    totals = defaultdict(float)   

    for row in response.get("values", []):
        row = (row + [""] * 4)[:4]

        raw_date, merchant, amount, card = row

        amount = amount.replace("$", "").replace(",", "").strip()
        if not amount:
            continue  # skip rows with no amount (e.g. blank or test rows)
        amount = abs(round(float(amount), 2))
        description = merchant.strip()

        # 1. Get a true datetime.date object (falls back to today if cell is blank) (AI)
        parsed_date = parse_sheet_date(raw_date) or datetime.now().date()

        category = get_category(description)

        transaction = Transaction(
            date=parsed_date,  # keep a real date so the searches can compare it
            description=description,
            amount=amount,
            category=category,
            bank="Apple Pay",
            account_type=card.strip() or None,
        )

        kind = "purchases" # test how deposits vs purchases work for apple pay
        transactions[kind].append(transaction)
        totals[kind] += amount
    return transactions, totals