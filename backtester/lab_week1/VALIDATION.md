# Validation log

Validator: Rajeshwari Vaghela | Date: 2026-12-28 | Commit: [57bfff0e25262f9bf0a84a8958a65bc47bfac6c5]

Command: `python solution.py`

| Test | What I changed | Expected (worked out before running) | Got | Pass/Fail |
|------|----------------|--------------------------------------|-----|-----------|
| 0 | Nothing | Matches expected.txt | Matching output; final equity 1038.94 | PASS |
| A | Fee rate to 0 | Final equity 1040.00 | 1040.00 | PASS |
| B | All prices to 100 | Final equity 999.00 | 999.00 | PASS |
| C | Last open 110 to 90 | Final equity 939.04; first four rows unchanged | 939.04; first four rows unchanged | PASS |
| D | Day 3 close to 0 | ValueError: Bad price on 2026-01-07 | Expected ValueError after fix | PASS (after fix) |
| E | Day 2 row duplicated | Original program produces 993.99; corrected program rejects duplicate dates | Initially 993.99 | PASS (after fix) |
| F | Swapped day 2 and 3 | Reject unsorted dates | Chronological order error | PASS (after fix) |
| G | Starting cash reduced to 500 |Reject unaffordable purchase | Negative calculated values initially | PASS (after fix) |

- **Stock's biggest daily move:** On 2020-01-06, the close fell from ₹1,537.15 to ₹1,501.50, a drop of ₹35.65 (-2.32%).
- **Account's biggest daily change:** On 2020-01-06, equity fell from ₹10,094.55 to ₹9,951.95, a drop of ₹142.60 (-1.41%), because we were holding 4 shares when the stock fell by ₹35.65 per share.
- **Total fees:** ₹12.12 (₹6.05 to buy on 2020-01-02 and ₹6.08 to sell on 2020-01-07)


## Problems found and how they were fixed:

**1. Invalid price handling (Test D)**

The program initially raised a mathematical domain error while calculating logarithmic returns for a zero closing price.

Fixed by validating that opening and closing prices are finite and strictly positive using `math.isfinite()` and a positive-value check before performing any trading or return calculations.

**2. Duplicate trading dates (Test E)**

The program initially relied on row positions without validating trading dates. Duplicating the second record caused the program to sell shares on the wrong date, resulting in incorrect final equity of 993.99.

Fixed by adding dataset validation to ensure:

- All trading dates are unique.
- The dataset contains exactly five trading days.
- Trading dates are arranged in chronological order.

Both failed tests were successfully retested after implementing the fixes.

**3. Insufficient cash validation (Test G)**

The original implementation allowed transactions
without checking whether sufficient cash was available,
potentially resulting in negative cash balances.

Fixed by checking the total purchase cost, including
transaction fees, against the available cash before
executing the transaction.

An additional check was implemented to prevent selling
more shares than the account currently holds.

## Not checked yet:

- Independent validation using real historical stock data.
- Independent tests for missing rows and unsorted dates.
- Regression testing on the original dataset after all fixes.

Signed: Rajeshwari Vaghela