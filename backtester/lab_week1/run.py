import csv
import math

cash, shares = 1000.0, 0
fee_rate = 0.001
previous = None

with open("lab_prices.csv", encoding="utf-8-sig") as file:
    for day, row in enumerate(csv.DictReader(file), start=1):
        opening = float(row["open"])
        close = float(row["close"])
        if not all(math.isfinite(x) and x > 0 for x in (opening, close)):
            raise ValueError(f"Bad price on {row['date']}")

        # The plan is fixed before day 1.
        trade = 0
        if day == 2:
            trade = 5
        if day == 5:
            trade = -5

        fee = abs(trade) * opening * fee_rate
        cash -= trade * opening + fee
        shares += trade
        equity = cash + shares * close

        returns = "NA NA"
        if previous is not None:
            ratio = close / previous
            returns = f"{100*(ratio-1):.2f} {100*math.log(ratio):.2f}"
        print(row["date"], trade, shares, f"{fee:.2f}",
              f"{cash:.2f}", f"{equity:.2f}", returns)
        previous = close
