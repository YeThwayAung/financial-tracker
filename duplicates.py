# Finds Apple Pay purchases that also show up on a bank statement,
# so the same purchase isn't counted twice.

import re#by claude code

MAX_DAYS_APART = 2  # banks often post a tap a day or two after it happens

# Words that appear in many bank descriptions and say nothing about the merchant
IGNORED_WORDS = {
  "CONTACTLESS", "INTERAC", "PURCHASE", "ONLINE", "DEBIT", "CREDIT", "VISA",
  "MASTERCARD", "POS", "PRE", "AUTHORIZED", "PAYMENT", "THE", "AND", "INC", "LTD", "COM",
}

#used claude code for this function
def merchant_words(description):
  """Return the meaningful words in a description, e.g. "TIM HORTONS #1042" -> {"TIM", "HORTONS"}."""
  words = re.findall(r"[A-Z]+", description.upper())  # letters only, drops numbers and symbols
  return {word for word in words if len(word) >= 3 and word not in IGNORED_WORDS}


def is_same_purchase(apple_item, bank_item):
  """True if an Apple Pay purchase and a bank purchase look like the same transaction."""
  same_amount = abs(apple_item["amount"] - bank_item["amount"]) < 0.01
  close_dates = abs((apple_item["date"] - bank_item["date"]).days) <= MAX_DAYS_APART
  shared_words = merchant_words(apple_item["description"]) & merchant_words(bank_item["description"])
  return same_amount and close_dates and bool(shared_words)


def remove_duplicates(apple_purchases, bank_purchases):
  """Split Apple Pay purchases into (new, duplicates).

  new        -> purchases not on any bank statement (keep these)
  duplicates -> purchases already on a bank statement (skip these)

  Example - Each bank purchase can match only one Apple Pay purchase, so two real
  $4.85 coffees on the same day are not both thrown away.
  """
  new = []
  duplicates = []
  already_matched = set()  # positions in bank_purchases that were already used

  for apple_item in apple_purchases:
    match = None
    for index, bank_item in enumerate(bank_purchases):
      if index not in already_matched and is_same_purchase(apple_item, bank_item):
        match = index
        break

    if match is None:
      new.append(apple_item)
    else:
      already_matched.add(match)
      duplicates.append(apple_item)

  return new, duplicates
