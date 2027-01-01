import argparse
import csv
import math
from collections import defaultdict
from bisect import bisect_right

parser = argparse.ArgumentParser()

parser.add_argument("--prices", required=True)
parser.add_argument("--weights", required=True)
parser.add_argument("--cash", type=float, required=True)
parser.add_argument("--cost", type=float, required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()
# creating a command line interface, unables us to write "python backtester/main.py --prices prices.csv --weights weights.csv etc"
# argparse receives these arguments as strings and creates a Namespace object 

cash = args.cash
cost = args.cost
# internally, args looks like 
# Namespace(
#     prices="prices.csv",
#     weights="weights.csv",
#     cash=10000.0,
#     cost=0.001,
#     out="equity.csv"
# )

prices = defaultdict(dict)
# we use defaultdict and not a dict cuz defaultdict wont raise a keyerror when trying to access a non existent key

# creating a nested dict data structure

# FOR PRICES:
with open(args.prices, "r", encoding="utf-8-sig", newline="") as price_file:
    reader = csv.DictReader(price_file)

    for row in reader:
        date = row["date"]
        ticker = row["ticker"]

        prices[date][ticker] = {
            "open": float(row["open"]),
            "close": float(row["close"])
        }

trading_dates = sorted(prices)
# so the dates are in YYYY-MM-DD format regardless of the way they were stored in csv
# format looks like this: 
# {
#     "2020-01-01": {
#         "A": 0.5,
#         "B": 0.3
#     }
# }

# FOR WEIGHTS: (weights represent what you want to own)
weights = defaultdict(dict)

with open(args.weights, "r", encoding="utf-8-sig", newline="") as infile:
    reader = csv.DictReader(infile)

    for row in reader:
        date = row["date"]
        ticker = row["ticker"]
        weight = float(row["weight"])

        # checking if each value is a valid finite numerical value
        if not math.isfinite(weight) or weight < 0:
            raise ValueError(f"Invalid weight for {ticker} on {date}")

        weights[date][ticker] = weight

for date in weights:
    if sum(weights[date].values()) > 1 + 1e-9:
        # 1e-9 is a floating-point tolerance
        raise ValueError(f"Total weight exceeds 1 on {date}")

# rebalances is the date-wise account of how much to spend on which company
rebalances = {}

for date in sorted(weights):
    index = bisect_right(trading_dates, date)
    # bisect_right uses binary search to find the insertion position immediately after any matching value.
    # if signal is dated friday then bisect_right will return monday's index

    # signal is dated on or after the last trading date, no future opening price exists
    if index < len(trading_dates):
        execution_date = trading_dates[index]
        # execution date will be the day we perform the trade
        # we need rebalances dict so tht iterating over a single date chronologically wont overwrite an older signal scheduled for the same execution date
        rebalances[execution_date] = weights[date]

holdings = defaultdict(float) # holdings represent no of shares you actually own per ticker
# defaultdicT(float) initialises missing holdings to 0.0
last_close = {}
results = [] # daily equity observation

# every iteration represents one trading day
for date in trading_dates:
    today_prices = prices[date]

    # only trade on scheduled rebalance dates, while retain the existing shares and allow their market values to fluctuate natually
    # this is called portfolio weight drift
    if date in rebalances:
        targets = rebalances[date]

        # calculating the opening equity
        # equity = cash + (shares)x(respective opening)
        opening_equity = cash

        # iterating thru multiple stocks 
        for ticker in sorted(holdings):
            # held row may not have a price row on a particular trading day, so check if the ticker is available
            if ticker in today_prices:
                opening_equity += holdings[ticker] * today_prices[ticker]["open"]
                
        # performing a union of stocks we already have and targeted stocks
        tickers = sorted(set(holdings) | set(targets))

        for ticker in tickers:
            if ticker not in today_prices:
                continue

            opening = today_prices[ticker]["open"]
            weight = targets.get(ticker, 0.0)

            target_shares = weight * opening_equity / opening
            trade = target_shares - holdings[ticker]
            # target is the amt of shares u want to own after rebalancing
            # trade is the amt of shares we need to purchase/sell

            fee = abs(trade) * opening * cost

            holdings[ticker] += trade
            cash -= trade * opening + fee

    for ticker in today_prices:
        last_close[ticker] = today_prices[ticker]["close"]

    equity = cash

    # calcuating the total market value of portfolio
    # this process is called mark-to-market valuation
    for ticker in sorted(holdings):
        if holdings[ticker] != 0:
            equity += holdings[ticker] * last_close[ticker]

    results.append([date, equity])
            
with open(args.out, "w", newline="") as equity_file:
    writer = csv.writer(equity_file)

    writer.writerow(["date", "equity"])
    writer.writerows(results)