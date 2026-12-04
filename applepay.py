#Needs real life testing still
#test
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

spreadsheet_id = "1-3FZFqmqwJUvteMzXYXlHu2s2lLof2bj4CZYFZAWZBk"

# Start of AI snippet
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]

RANGE = "Transactions!A2:E"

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


def get_transactions():
    creds = authenticate()

    service = build("sheets", "v4", credentials=creds)

    response = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=RANGE,
        valueRenderOption="UNFORMATTED_VALUE"
    ).execute()
    # End of AI snippet

    transactions = []

    for row in response.get("values", []):
        row = (row + [""] * 5)[:5]

        date, merchant, amount, card, raw = row
        amount = float(amount)

        transactions.append({"date": str(date), "merchant": merchant, "amount": amount, "card": card, "raw_transaction_test": raw, "source": "apple_wallet"})

    return transactions


if __name__ == "__main__":
    transactions = get_transactions()

    for row in transactions:
        print(row["date"], row["merchant"], f'{row["amount"]:.2f}', row["card"], row["raw_transaction_test"]
        )