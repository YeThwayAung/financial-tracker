from conftest import make
from duplicates import is_same_purchase, merchant_words, remove_duplicates


# ---------- merchant_words() ----------

def test_merchant_words_drops_bank_words_and_numbers():
  assert merchant_words("CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042") == {"TIM", "HORTONS"}


def test_merchant_words_is_case_insensitive():
  assert merchant_words("Tim Hortons") == {"TIM", "HORTONS"}


def test_merchant_words_drops_short_words():
  assert merchant_words("A&W #12") == set()


# ---------- is_same_purchase() ----------

BANK_COFFEE = make(3, "CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042", 4.85, "Food")


def test_same_purchase_exact_match():
  apple = make(3, "Tim Hortons", 4.85, "Food", bank="Apple Pay")
  assert is_same_purchase(apple, BANK_COFFEE)


def test_same_purchase_posted_a_day_later():
  apple = make(2, "Tim Hortons", 4.85, "Food", bank="Apple Pay")
  assert is_same_purchase(apple, BANK_COFFEE)


def test_not_same_if_dates_too_far_apart():
  apple = make(10, "Tim Hortons", 4.85, "Food", bank="Apple Pay")
  assert not is_same_purchase(apple, BANK_COFFEE)


def test_not_same_if_amount_differs():
  apple = make(3, "Tim Hortons", 3.25, "Food", bank="Apple Pay")
  assert not is_same_purchase(apple, BANK_COFFEE)


def test_not_same_if_merchant_differs():
  apple = make(3, "Starbucks", 4.85, "Food", bank="Apple Pay")
  assert not is_same_purchase(apple, BANK_COFFEE)


# ---------- remove_duplicates() ----------

def test_remove_duplicates_splits_new_and_duplicate():
  bank = [BANK_COFFEE, make(6, "ONLINE PURCHASE - AMAZON.COM", 29.99, "Shopping")]
  apple = [
    make(3, "Tim Hortons", 4.85, "Food", bank="Apple Pay"),     # duplicate
    make(5, "Amazon", 29.99, "Shopping", bank="Apple Pay"),     # duplicate, 1 day apart
    make(3, "Tim Hortons", 3.25, "Food", bank="Apple Pay"),     # new (different amount)
  ]
  new, duplicates = remove_duplicates(apple, bank)

  assert [t.amount for t in duplicates] == [4.85, 29.99]
  assert [t.amount for t in new] == [3.25]


def test_two_identical_coffees_only_one_is_a_duplicate():
  # The bank shows ONE $4.85 coffee, Apple Pay shows TWO -> the second is a real extra purchase
  apple = [make(3, "Tim Hortons", 4.85, "Food", bank="Apple Pay"),
           make(3, "Tim Hortons", 4.85, "Food", bank="Apple Pay")]
  new, duplicates = remove_duplicates(apple, [BANK_COFFEE])

  assert len(duplicates) == 1
  assert len(new) == 1


def test_remove_duplicates_with_no_bank_data():
  apple = [make(3, "Tim Hortons", 4.85, "Food", bank="Apple Pay")]
  new, duplicates = remove_duplicates(apple, [])
  assert new == apple
  assert duplicates == []
