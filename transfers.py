# AI-assisted: This module was generated with AI assistance.
"""Identify conservative, one-to-one matches for movements within imported accounts."""

import re
from collections import defaultdict
from decimal import Decimal

MAX_DAYS_APART = 2
TRANSFER = re.compile(r"\b(?:E[ -]?TRANSFER|TRANSFER)\b")
PAYMENT = re.compile(r"\b(?:PAYMENT|PAYOFF)\b")
CARD = re.compile(r"\b(?:VISA|MASTERCARD|CREDIT CARD)\b")
REFERENCE = re.compile(
  r"\bREF(?:ERENCE)?\s*[:#]\s*([A-Z0-9-]{4,})\b"
)


def transfer_details(item):
  """Normalize the bank description and supplemental statement field."""
  return " ".join(f"{item.description} {item.transfer_details}".upper().split())


def transaction_clue(item):
  text = transfer_details(item)
  if re.search(r"\b(?:PAYROLL|SALARY|REFUND|REVERSAL)\b", text):
    return None
  if PAYMENT.search(text) and (CARD.search(text) or CARD.search((item.account_type or "").upper())):
    return "card payment", text
  if TRANSFER.search(text):
    return "transfer", text
  return None


def different_accounts(outgoing, incoming):
  """RBC provides account identifiers. Tangerine does not in the supported export."""
  if outgoing.bank != incoming.bank:
    return True
  return bool(outgoing.account_id and incoming.account_id and outgoing.account_id != incoming.account_id)


def mentions_own_account(text):
  return bool(re.search(r"\b(?:MY|OWN)\b", text))


def connected(outgoing, incoming, outgoing_clue, incoming_clue):
  outgoing_kind, outgoing_text = outgoing_clue
  incoming_kind, incoming_text = incoming_clue
  if outgoing_kind != incoming_kind:
    return False

  outgoing_ref = REFERENCE.search(outgoing_text)
  incoming_ref = REFERENCE.search(incoming_text)
  if outgoing_ref and incoming_ref:
    return outgoing_ref.groups() == incoming_ref.groups()

  if outgoing_kind == "card payment":
    # Require a named card on the outgoing side and a payment credit on a card account.
    outgoing_card = CARD.search(outgoing_text)
    incoming_card = CARD.search((incoming.account_type or "").upper())
    return bool(
      outgoing_card and incoming_card
      and outgoing_card.group() in (incoming_card.group(), "CREDIT CARD")
      and not CARD.search((outgoing.account_type or "").upper())
      and (mentions_own_account(outgoing_text) or mentions_own_account(incoming_text))
    )

  return mentions_own_account(outgoing_text) and mentions_own_account(incoming_text)


def amount_key(item):
  # Use the exported decimal value as the key, without float subtraction.
  return Decimal(str(item.amount))


def separate_internal_transfers(transactions):
  """Keep confirmed pairs under 'transfers' and return new pairs and ambiguity count."""
  outgoing_rows = transactions.get("purchases", [])
  incoming_rows = transactions.get("deposits", [])
  incoming_by_amount = defaultdict(list)
  for index, item in enumerate(incoming_rows):
    clue = transaction_clue(item)
    if clue and item.amount > 0:
      incoming_by_amount[amount_key(item)].append((index, item, clue))

  candidates = defaultdict(list)
  incoming_candidate_counts = defaultdict(int)
  for outgoing_index, outgoing in enumerate(outgoing_rows):
    clue = transaction_clue(outgoing)
    if not clue or not outgoing.amount > 0:
      continue
    for incoming_index, incoming, incoming_clue in incoming_by_amount[amount_key(outgoing)]:
      if abs((outgoing.date - incoming.date).days) > MAX_DAYS_APART:
        continue
      if different_accounts(outgoing, incoming) and connected(outgoing, incoming, clue, incoming_clue):
        candidates[outgoing_index].append(incoming_index)
        incoming_candidate_counts[incoming_index] += 1

  pairs = []
  matched_outgoing = set()
  matched_incoming = set()
  for outgoing_index, options in candidates.items():
    if len(options) == 1 and incoming_candidate_counts[options[0]] == 1:
      incoming_index = options[0]
      matched_outgoing.add(outgoing_index)
      matched_incoming.add(incoming_index)
      pairs.append((outgoing_rows[outgoing_index], incoming_rows[incoming_index]))

  transactions["purchases"] = [item for i, item in enumerate(outgoing_rows) if i not in matched_outgoing]
  transactions["deposits"] = [item for i, item in enumerate(incoming_rows) if i not in matched_incoming]
  transactions.setdefault("transfers", []).extend(pairs)
  return pairs, len(candidates) - len(pairs)
