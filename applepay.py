#Needs real life testing still
#pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
from datetime import datetime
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


def get_transactions(transactions, totals):
    creds = authenticate()

    service = build("sheets", "v4", credentials=creds)

    response = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=RANGE,
        valueRenderOption="FORMATTED_VALUE"
    ).execute()
    # End of AI snippet

    for row in response.get("values", []):
        row = (row + [""] * 4)[:4]

        date, merchant, amount, card = row

        amount = round(float(amount), 2)
        description = merchant.strip()
        # date = datetime.strptime(date.strip(), "%m/%d/%Y").date() #has date problem needs to be fixed
        date = datetime.now().date() #temp
        category = get_category(description)

        transaction = {
        "date": date,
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


# for testing
# if __name__ == "__main__":
#     transactions = get_transactions()

#     for row in transactions:
#         print(row["date"], row["merchant"], f'{row["amount"]:.2f}', row["card"])