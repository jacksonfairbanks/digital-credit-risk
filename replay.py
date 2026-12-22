"""Digital Credit Risk: the simulations behind the video.

Run `python3 replay.py` with Python 3.8 or newer. There is nothing to install.
To test a different structure, change the inputs below and run it again.
"""

import csv
from calendar import monthrange
from collections import Counter
from datetime import date, timedelta
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

# Strive's structure: December 11, 2026 holdings, January 2027 dividend rates.
BITCOIN = 44_310
CASH = 425_300_000
SATA_SHARES, SATA_DIVIDEND = 14_030_176, 13.50  # dollars a year per $100 share
SATS_SHARES, SATS_DIVIDEND = 7_177_904, 15.00

# Assumptions.
TODAY = date(2026, 12, 19)  # "today" in the video
PRICE = 45_000  # Bitcoin's price throughout the video
CASH_RULE = 0.50  # cash pays dividends when Bitcoin is at least this far below its high

# The record close each crash fell from.
CRASHES = {
    "2011": date(2011, 6, 8),
    "Mt. Gox": date(2013, 11, 29),
    "2018": date(2017, 12, 16),
    "2022": date(2021, 11, 8),
}

# Derived from the inputs above.
PREFERRED = 100 * (SATA_SHARES + SATS_SHARES)
DIVIDENDS = SATA_SHARES * SATA_DIVIDEND + SATS_SHARES * SATS_DIVIDEND  # a year
RATE = DIVIDENDS / PREFERRED
AMPLIFICATION = PREFERRED / (BITCOIN * PRICE)


# ----------------------------------- Model -----------------------------------


def pay(bitcoin, cash, dividend, price, high):
    """Pay one dividend: cash first if the cash rule allows it, then Bitcoin sales."""
    from_cash = min(cash, dividend) if price <= high * (1 - CASH_RULE) else 0
    return bitcoin - (dividend - from_cash) / price, cash - from_cash


class Period(NamedTuple):
    """How one holding period of the backtest ended."""

    start: date
    end: date
    bitcoin: float  # Bitcoin left; below zero means a dividend went unpaid
    common: float  # common equity: Bitcoin + cash - preferred - accrued dividends
    spot: float  # the same starting dollars held in Bitcoin instead


def backtest(prices, carried, years, amplification=AMPLIFICATION, rate=RATE):
    """Hold the structure for a number of years from every day in the price history.

    Each period opens at the same amplification, then follows Bitcoin's actual
    percentage moves from its start day. Dividends are paid at every month-end.
    """
    opening_price = PREFERRED / (BITCOIN * amplification)
    opening_common = BITCOIN * opening_price + CASH - PREFERRED
    if opening_common <= 0:
        raise ValueError("Bitcoin plus cash must start above the preferred.")
    monthly = PREFERRED * rate / 12
    highs = dict(zip(prices, accumulate(prices.values(), max)))  # record so far
    month_ends = [day for day in prices if day.day == days_in_month(day)]

    periods = []
    for start in prices:
        end = years_later(start, years)
        if end not in prices or start in carried or end in carried:
            continue
        scale = opening_price / prices[start]
        bitcoin, cash = BITCOIN, CASH
        for day in month_ends:
            if start < day <= end:
                # The first payment covers only the days since the start.
                dividend = monthly * min(1, (day - start).days / day.day)
                price, high = prices[day] * scale, highs[day] * scale
                bitcoin, cash = pay(bitcoin, cash, dividend, price, high)
        days_accrued = end.day % days_in_month(end)  # zero on a month-end
        accrued = monthly * days_accrued / days_in_month(end)
        common = bitcoin * prices[end] * scale + cash - PREFERRED - accrued
        spot = opening_common * prices[end] / prices[start]
        periods.append(Period(start, end, bitcoin, common, spot))
    return periods


def crash_path(prices, start, peak):
    """A past crash day by day, scaled to fall from `peak`, until it first recovers."""
    path, day = [peak], start
    while day == start or prices[day] < prices[start]:
        day += timedelta(days=1)
        path.append(peak * prices[day] / prices[start])
    return path


def replay(path, amplification=AMPLIFICATION, rate=RATE):
    """Pay a dividend every seventh day of a crash, starting at the peak.

    Returns the share of the Bitcoin left after each payment. Every case starts
    with the same number of months of dividends in cash.
    """
    annual = BITCOIN * PRICE * amplification * rate
    bitcoin, cash = BITCOIN, CASH * annual / DIVIDENDS
    left = []
    for price in path[7::7]:
        bitcoin, cash = pay(bitcoin, cash, annual / 52, price, path[0])
        left.append(bitcoin / BITCOIN)
    return left


# ---------------------------------- Helpers ----------------------------------


def read_prices(filename):
    """Prices by date, and the dates that carry an earlier price forward."""
    path = Path(__file__).parent / "data" / filename
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    prices = {date.fromisoformat(row["date"]): float(row["usd"]) for row in rows}
    carried = {day for day, row in zip(prices, rows) if row["status"] == "carried"}
    return prices, carried


def days_in_month(day):
    return monthrange(day.year, day.month)[1]


def years_later(day, years):
    """The same date in a later year. February 29 becomes February 28 if needed."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def print_table(lines):
    """Line up rows of text whose columns are separated by two spaces."""
    rows = [line.split("  ") for line in lines]
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print("  ".join(cell.rjust(width) for cell, width in zip(row, widths)))


# ---------------------------------- Results ----------------------------------


def print_structure(record, record_day):
    common = BITCOIN * PRICE + CASH - PREFERRED
    print("THE STRUCTURE")
    print(f"Bitcoin reserve: {BITCOIN:,} BTC")
    print(f"Cash reserve: ${CASH:,}, {12 * CASH / DIVIDENDS:.1f} months of dividends")
    print(f"Preferred: ${PREFERRED:,} notional")
    print(f"Dividends: ${DIVIDENDS:,.0f} a year, {RATE:.4%} of the preferred")
    print(f"Common equity: ${common:,} (Bitcoin at ${PRICE:,} + cash - preferred)\n")

    lines = ["Bitcoin price  Bitcoin reserve  Amplification  Bitcoin Coverage Years"]
    for price in (PRICE, record):
        reserve = BITCOIN * price
        lines.append(
            f"${price:,.0f}  ${reserve:,.0f}"
            f"  {PREFERRED / reserve:.1%}  {reserve / DIVIDENDS:.1f}"
        )
    print_table(lines)
    days = (TODAY - record_day).days
    print(f"${record:,.0f} is the record close, on {record_day}.")
    print(f"${PRICE:,} is {1 - PRICE / record:.1%} lower, {days} days later.")


def print_backtest(prices, carried):
    print("\n\nBACKTEST: hold from every start day, dividends paid monthly")
    cases = [(years, AMPLIFICATION, RATE) for years in (3, 4, 5)]
    cases += [(4, amplification, RATE) for amplification in (1.00, 1.20)]
    cases += [(4, AMPLIFICATION, rate) for rate in (0.12, 0.16)]
    lines = [
        "Years  Amplification  Rate  Periods  Fully funded  Beat Bitcoin  Below zero"
    ]
    for years, amplification, rate in cases:
        periods = backtest(prices, carried, years, amplification, rate)
        count = len(periods)
        funded = sum(period.bitcoin >= 0 for period in periods)
        beat = sum(period.common > period.spot for period in periods)
        below = sum(period.common < 0 for period in periods)
        lines.append(
            f"{years}  {amplification:.0%}  {rate:.0%}  {count:,}"
            f"  {funded:,} {funded / count:.0%}  {beat:,} {beat / count:.1%}  {below:,}"
        )
    print_table(lines)
    periods = backtest(prices, carried, 4)
    first, last = periods[0].start, periods[-1].start
    sold = sum(period.bitcoin < BITCOIN for period in periods)
    print(f"4-year periods start from {first} to {last}. {sold:,} sold Bitcoin.")


def print_stacking(paths, record):
    drawdown = 1 - PRICE / record
    print(f"\nStacked starts: an old crash on top of today's {drawdown:.1%} drawdown")
    lines = ["Crash  Fall from the record close  Days at least 90% down"]
    for name in ("Mt. Gox", "2018", "2022"):
        stacked = [price * PRICE / record for price in paths[name]]
        days = sum(price <= record / 10 for price in stacked)
        lines.append(f"{name}  {1 - min(stacked) / record:.1%}  {days}")
    print_table(lines)
    most = max(sum(price <= record / 10 for price in path) for path in paths.values())
    print(f"The most in any of Bitcoin's actual crashes is {most} days.")


def print_crashes(paths, record):
    print(f"\n\nWORST CRASHES: replayed from ${record:,.0f}, dividends paid weekly")
    lines = ["Crash  Peak  Recovered  Days  Fall  Payments  Bitcoin left"]
    for name, path in paths.items():
        peak, days, left = CRASHES[name], len(path) - 1, replay(path)
        lines.append(
            f"{name}  {peak}  {peak + timedelta(days=days)}  {days:,}"
            f"  {1 - min(path) / record:.1%}  {len(left)}  {left[-1]:.1%}"
        )
    print_table(lines)

    path = paths["Mt. Gox"]
    low, trigger = min(path), record * (1 - CASH_RULE)
    below = sum(price < PRICE for price in path)
    held, payments = Counter(replay(path)).most_common(1)[0]
    print("\nMt. Gox at today's prices")
    print(f"Low: ${low:,.0f}, another {1 - low / PRICE:.1%} below ${PRICE:,}")
    print(f"Under ${PRICE:,}: {below} days, or {below / 365.2425 * 12:.1f} months")
    print(f"Cash pays at: ${trigger:,.0f} or lower, {CASH_RULE:.0%} below the record")
    print(f"Longest on cash: {payments - 1} weeks, with {held:.1%} of the Bitcoin left")


def print_sensitivity(paths, record):
    print("\n\nSENSITIVITY: Bitcoin left, and percentage points from today's result")
    today = {name: replay(path)[-1] for name, path in paths.items()}
    amplifications = (0.80, 1.00, AMPLIFICATION, 1.20, 1.40)
    rates = (0.10, 0.12, RATE, 0.16, 0.18)
    tables = {
        "Amplification": [(value, value, RATE) for value in amplifications],
        "Dividend rate": [(value, AMPLIFICATION, value) for value in rates],
    }
    for title, cases in tables.items():
        lines = ["  ".join([title, "Starting BCY", *paths])]
        for value, amplification, rate in cases:
            line = f"{value:.0%}  {record / (PRICE * amplification * rate):.1f}"
            for name, path in paths.items():
                left = replay(path, amplification, rate)[-1]
                line += f"  {left:.1%} {100 * (left - today[name]):+.1f}"
            lines.append(line)
        print_table(lines)
        print()


def main():
    prices, carried = read_prices("bitstamp.csv")
    # Bitstamp's prices start after the 2011 peak, so that crash uses Coin Metrics.
    early, _ = read_prices("coinmetrics-2011.csv")
    record_day = max(prices, key=prices.get)
    record = prices[record_day]
    paths = {
        name: crash_path(early if name == "2011" else prices, start, record)
        for name, start in CRASHES.items()
    }
    print_structure(record, record_day)
    print_backtest(prices, carried)
    print_stacking(paths, record)
    print_crashes(paths, record)
    print_sensitivity(paths, record)


if __name__ == "__main__":
    main()
