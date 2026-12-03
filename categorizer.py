# Groups and summarizes transactions by category

from collections import defaultdict


# Keywords that decide which category a purchase belongs to.
# Can add more keywords (or categories) here 
CATEGORY_KEYWORDS = {
  "Food": ["MARY BROWNS", "TIM HORTONS", "GROCERY"],
  "Utilities": ["UTILITIES"],
  "Shopping": ["AMAZON"],
  "Bank Fees": ["ACCOUNT FEE"],
  "Cheques": ["CHEQUE"],
}
OTHER = "Other"  # used when no keyword matches


def get_category(description):
  """Return the category name for a transaction description."""
  description = description.upper()

  for category, keywords in CATEGORY_KEYWORDS.items():
    for keyword in keywords:
      if keyword in description:
        return category

  return OTHER


def all_categories():
  """Return every category name, including "Other"."""
  return list(CATEGORY_KEYWORDS) + [OTHER]


def search_by_category(transactions, category, year, month):
  """Show purchases in one category for a month and compare them to that month's deposits."""
  # Accept any capitalization, e.g. "food" -> "Food"
  category = next((name for name in all_categories() if name.upper() == category.strip().upper()), None)
  if category is None:
    print(f"\nUnknown category. Choose from: {', '.join(all_categories())}")
    return

  def in_month(item):
    return item["date"].year == year and item["date"].month == month

  purchases = [item for item in transactions["purchases"]
               if item["category"] == category and in_month(item)]
  deposits = [item for item in transactions["deposits"] if in_month(item)]

  spent = sum(item["amount"] for item in purchases)
  deposited = sum(item["amount"] for item in deposits)

  print(f"\n'{category}' purchases in {month}/{year}:")
  if not purchases:
    print("  (none)")
  for item in purchases:
    print(f"  {item['date']:%m/%d/%Y}  {item['description']}: ${item['amount']:.2f}")

  print(f"\nDeposits in {month}/{year}:")
  if not deposits:
    print("  (none)")
  for item in deposits:
    print(f"  {item['date']:%m/%d/%Y}  {item['description']}: ${item['amount']:.2f}")

  print("------------")
  print(f"Total spent on '{category}': ${spent:.2f}")
  print(f"Total deposited:        ${deposited:.2f}")
  print(f"Left over:              ${deposited - spent:.2f}")
  print_share_of_deposits(spent, deposited)


def search_by_date(transactions, date):
  """Show purchases on one date grouped by category, and compare each category to the month's deposits."""
  by_category = defaultdict(list)    # category -> purchases on that date
  category_totals = defaultdict(float)  # category -> amount spent on that date

  for item in transactions["purchases"]:
    if item["date"] == date:
      by_category[item["category"]].append(item)
      category_totals[item["category"]] += item["amount"]

  # A single day rarely has a deposit, so compare against the deposits for that whole month
  deposited_today = sum(item["amount"] for item in transactions["deposits"] if item["date"] == date)
  deposited_month = sum(item["amount"] for item in transactions["deposits"]
                        if item["date"].year == date.year and item["date"].month == date.month)

  print(f"\nPurchases on {date:%m/%d/%Y}:")
  if not by_category:
    print("  (none)")

  for category, items in by_category.items():
    print(f"\n  {category}:")
    for item in items:
      print(f"    {item['description']}: ${item['amount']:.2f}")
    print(f"    Subtotal: ${category_totals[category]:.2f}", end="")
    print_share_of_deposits(category_totals[category], deposited_month, indent="  ")

  total_spent = sum(category_totals.values())
  print("------------")
  print(f"Total spent on {date:%m/%d/%Y}:          ${total_spent:.2f}")
  print(f"Deposited on {date:%m/%d/%Y}:            ${deposited_today:.2f}")
  print(f"Deposited in {date.month}/{date.year} (whole month): ${deposited_month:.2f}")
  print_share_of_deposits(total_spent, deposited_month)


def print_share_of_deposits(spent, deposited, indent=""):
  """Print what percent of the deposits an amount of spending uses up."""
  if deposited > 0:
    print(f"{indent}  -> {spent / deposited * 100:.1f}% of the month's deposits")
  else:
    print(f"{indent}  -> no deposits that month to compare against")
