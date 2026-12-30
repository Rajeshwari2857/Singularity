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

cash = args.cash
cost = args.cost

prices = defaultdict(dict)

with open(args.prices, "r", encoding="utf-8-sig", newline="") as infile:
    reader = csv.DictReader(infile)

    for row in reader:
        date = row["date"]
        ticker = row["ticker"]

        prices[date][ticker] = {
            "open": float(row["open"]),
            "close": float(row["close"])
        }

trading_dates = sorted(prices)
weights = defaultdict(dict)

with open(args.weights, "r", encoding="utf-8-sig", newline="") as infile:
    reader = csv.DictReader(infile)

    for row in reader:
        date = row["date"]
        ticker = row["ticker"]
        weight = float(row["weight"])

        if not math.isfinite(weight) or weight < 0:
            raise ValueError(f"Invalid weight for {ticker} on {date}")

        weights[date][ticker] = weight

for date in weights:
    if sum(weights[date].values()) > 1 + 1e-9:
        raise ValueError(f"Total weight exceeds 1 on {date}")
    
rebalances = {}

for date in sorted(weights):
    index = bisect_right(trading_dates, date)

    if index < len(trading_dates):
        execution_date = trading_dates[index]
        rebalances[execution_date] = weights[date]
        
holdings = defaultdict(float)
last_close = {}
results = []

for date in trading_dates:
    today_prices = prices[date]

    if date in rebalances:
        targets = rebalances[date]

        opening_equity = cash

        for ticker in sorted(holdings):
            if ticker in today_prices:
                opening_equity += (
                    holdings[ticker] * today_prices[ticker]["open"]
                )

        tickers = sorted(set(holdings) | set(targets))

        for ticker in tickers:
            if ticker not in today_prices:
                continue

            opening = today_prices[ticker]["open"]
            weight = targets.get(ticker, 0.0)

            target_shares = weight * opening_equity / opening
            trade = target_shares - holdings[ticker]

            fee = abs(trade) * opening * cost

            holdings[ticker] += trade
            cash -= trade * opening + fee

    for ticker in today_prices:
        last_close[ticker] = today_prices[ticker]["close"]

    equity = cash

    for ticker in sorted(holdings):
        if holdings[ticker] != 0:
            equity += holdings[ticker] * last_close[ticker]

    results.append([date, equity])
            
with open(args.out, "w", newline="") as outfile:
    writer = csv.writer(outfile)

    writer.writerow(["date", "equity"])
    writer.writerows(results)