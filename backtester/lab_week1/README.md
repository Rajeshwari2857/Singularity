# Five-day account replay

**Owner:** Ruhan Dave | **Validator:** Rajeshwari Vaghela

**Input:** `lab_prices.csv` | Simulated stock (no ticker) | 2026-01-05 to 2026-01-09 | Practice dataset provided in Singularity Week 1 Guide 01.

**Run:** Python 3 | `python solution.py`

**Rule:** Buy 5 shares at the opening price on Day 2 (2026-01-06), hold on Days 3 and 4, and sell all 5 shares at the opening price on Day 5 (2026-01-09).

**Starting cash:** ₹1,000 | **Fee:** 0.1% of each buy and each sale

**Output:** date, trade, shares, fee, cash, equity, simple %, log %

**Limits:** One stock, five days, fills at the open, no slippage, no borrowing, no short selling.

**Checks:** See [VALIDATION.md](VALIDATION.md).