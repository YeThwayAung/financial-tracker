#pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
from collections import defaultdict
from datetime import datetime, time
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from categorizer import get_category

spreadsheet_id = "1-3FZFqmqwJUvteMzXYXlHu2s2lLof2bj4CZYFZAWZBk"

# Start of AI snippet
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]

RANGE = "Transactions!A2:D"

def authenticate():
    creds = None

    if Path("token.json").exists():
        creds = Credentials.from_authorized_user_file(
            "token.json", SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        Path("token.json").write_text(creds.to_json())

    return creds


def parse_sheet_date(raw_val: str):
    cleaned = raw_val.strip()
    if not cleaned:
        return None  # Handles blank cells like the TEST row
    for fmt in ("%m/%d/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date format: {cleaned!r}")

def get_transactions():
    creds = authenticate()

    service = build("sheets", "v4", credentials=creds)

    response = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=RANGE,
        valueRenderOption="FORMATTED_VALUE"
    ).execute()
    # End of AI snippet

    transactions = defaultdict(list)  
    totals = defaultdict(float)   

    for row in response.get("values", []):
        row = (row + [""] * 4)[:4]

        raw_date, merchant, amount, card = row

        amount = round(float(amount), 2)
        description = merchant.strip()

        # 1. Get a true datetime.date object (falls back to today if cell is blank) (AI)
        parsed_date = parse_sheet_date(raw_date) or datetime.now().date()

        # 2. Format as M/D/Y string ("12/03/2026") if you need it stored in that exact layout (AI)
        mdy_date = parsed_date.strftime("%m/%d/%Y")

        category = get_category(description)

        transaction = {
        "date": mdy_date,
        "description": description,
        "amount": amount,
        "category": category,
        "bank": "Apple Pay",
        "account type": card
        }

        kind = "purchases" # test how deposits vs purchases work for apple pay
        transactions[kind].append(transaction)
        totals[kind] += amount
    return transactions, totals