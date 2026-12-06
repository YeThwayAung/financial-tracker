# Spending insights: biggest purchases, favourite merchants, and month-to-month comparison

import re
from collections import defaultdict

from categorizer import all_categories


def merchant_name(description):
  """Turn a bank description into a short merchant name.

  "CONTACTLESS INTERAC PURCHASE - TIM HORTONS #1042" -> "Tim Hortons"
  "Tim Hortons" (Apple Pay)                          -> "Tim Hortons"
  """
  name = description.split(" - ", 1)[-1]          # drop "CONTACTLESS INTERAC PURCHASE - "
  name = re.sub(r"#?\d+", "", name)               # drop store numbers like "#1042" or "7939"
  name = re.sub(r"\.(COM|CA|NET)\b", "", name, flags=re.I)  # "AMAZON.COM" -> "AMAZON"
  name = " ".join(name.split())                   # tidy up leftover spaces
  return name.title() or description.title()


def money(amount):
  """Format money with the sign in front, e.g. -268.7 -> "-$268.70"."""
  return f"-${-amount:.2f}" if amount < 0 else f"${amount:.2f}"


def in_month(item, year, month):
  return item["date"].year == year and item["date"].month == month


def previous_month(year, month):
  """Return (year, month) for the month before, e.g. (2026, 1) -> (2025, 12)."""
  return (year - 1, 12) if month == 1 else (year, month - 1)


def top_spending(transactions, year=None, month=None, how_many=5):
  """Show the biggest purchases and the categories you spend the most on.

  Leave year/month as None to look at all transactions.
  """
  purchases = transactions["purchases"]
  if year is not None:
    purchases = [item for item in purchases if in_month(item, year, month)]
  period = f"{month}/{year}" if year is not None else "all time"

  if not purchases:
    print(f"\nNo purchases for {period}.")
    return

  # 1. Biggest single purchases
  biggest = sorted(purchases, key=lambda item: item["amount"], reverse=True)[:how_many]
  print(f"\nTop {len(biggest)} biggest purchases ({period}):")
  for rank, item in enumerate(biggest, start=1):
    print(f"  {rank}. ${item['amount']:>8.2f}  {item['date']:%m/%d/%Y}  {merchant_name(item['description'])}  [{item['category']}]")

  # 2. Categories you spend the most on
  category_totals = defaultdict(float)  # category -> total spent
  category_counts = defaultdict(int)    # category -> number of purchases
  for item in purchases:
    category_totals[item["category"]] += item["amount"]
    category_counts[item["category"]] += 1

  total = sum(item["amount"] for item in purchases)

  top_categories = sorted(category_totals, key=category_totals.get, reverse=True)[:how_many]
  print(f"\nTop {len(top_categories)} categories by money spent ({period}):")
  for rank, category in enumerate(top_categories, start=1):
    count = category_counts[category]
    share = category_totals[category] / total * 100
    print(f"  {rank}. ${category_totals[category]:>8.2f}  {category:<10} {share:5.1f}% of spending  ({count} purchase{'s' if count != 1 else ''})")

  print("------------")
  print(f"Total spent ({period}): ${total:.2f} across {len(purchases)} purchases")


def compare_months(transactions, year, month):
  """Compare spending per category (and deposits) between a month and the month before it."""
  prev_year, prev_month = previous_month(year, month)

  this_totals = defaultdict(float)  # category -> spent this month
  last_totals = defaultdict(float)  # category -> spent last month
  for item in transactions["purchases"]:
    if in_month(item, year, month):
      this_totals[item["category"]] += item["amount"]
    elif in_month(item, prev_year, prev_month):
      last_totals[item["category"]] += item["amount"]

  this_label = f"{month}/{year}"
  last_label = f"{prev_month}/{prev_year}"

  print(f"\nSpending: {this_label} vs {last_label}")
  print(f"  {'Category':<12}{last_label:>12}{this_label:>12}{'Change':>24}")

  for category in all_categories():
    last, this = last_totals[category], this_totals[category]
    if last == 0 and this == 0:
      continue  # nothing to compare
    print(f"  {category:<12}{money(last):>12}{money(this):>12}{describe_change(last, this):>24}")

  total_last, total_this = sum(last_totals.values()), sum(this_totals.values())
  deposits_last = sum(item["amount"] for item in transactions["deposits"] if in_month(item, prev_year, prev_month))
  deposits_this = sum(item["amount"] for item in transactions["deposits"] if in_month(item, year, month))

  print("  " + "-" * 60)
  print(f"  {'Total spent':<12}{money(total_last):>12}{money(total_this):>12}{describe_change(total_last, total_this):>24}")
  print(f"  {'Deposited':<12}{money(deposits_last):>12}{money(deposits_this):>12}{describe_change(deposits_last, deposits_this):>24}")
  print(f"  {'Left over':<12}{money(deposits_last - total_last):>12}{money(deposits_this - total_this):>12}")

  if total_last == 0 and total_this == 0:
    print(f"\nNo purchases in {last_label} or {this_label}.")


def describe_change(old, new):
  """Describe the change between two amounts, e.g. "up $70.00 (+29%)"."""
  difference = new - old
  if abs(difference) < 0.005:
    return "no change"
  if old == 0:
    return f"new (+${new:.2f})"
  direction = "up" if difference > 0 else "down"
  return f"{direction} ${abs(difference):.2f} ({difference / old * 100:+.0f}%)"
