# Validation log
Validator: Rajeshwari Vaghela | Date: 2027-01-01 | Commit: [ID]
Language and version: Python 3.13.11
Run command: `python order_book.py` (main folder), `python ../../order_book.py` (test folders)

Predictions were written before executing each case.

| Case | My prediction | What the program printed | Pass/Fail |
|------|---------------|--------------------------|-----------|
| Ten events (main folder) | Five fills totalling 17 shares and ₹1,707 in traded value. Cancel 2 shares of C, expire 2 shares of F, reject cancellation of D. G remains with 1 share at ₹99. | All expected events matched. Final output: `OPEN G B 99 1`. | Pass |
| tests/empty | J's entire market buy quantity of 3 shares expires because the book is empty. | `EXPIRE J 3` | Pass |
| tests/no_cross | A rests at ₹103 and B rests at ₹102. No fills occur. OPEN statements follow arrival order. | Initially, B was printed before A. After correcting the final output loops, both orders were printed in arrival order. | Pass after fix |
| tests/fifo | C buys 2 shares from Z. D buys Z's remaining 1 share before buying 1 share from A. The book becomes empty. | `FILL C Z 100 2`, `FILL D Z 100 1`, `FILL D A 100 1` | Pass |
| tests/levels | C sells 1 share to B at ₹100. C's remaining 2 shares rest at ₹99. A's bid at ₹98 remains untouched. | `FILL C B 100 1`, `REST C 99 2`, `OPEN A B 98 3`, `OPEN C S 99 2` | Pass |
| tests/cancel | K is cancelled once for 4 shares. Repeated cancellation, unknown cancellation and reuse of K are rejected. | `REST K 95 4`, `CANCEL K 4`, `REJECT K`, `REJECT Q`, `REJECT K` | Pass |
| tests/sweep | C buys 1 share at ₹100 and 2 shares at ₹103. The remaining 1 share expires. | `FILL C A 100 1`, `FILL C B 103 2`, `EXPIRE C 1` | Pass |
| tests/my_test (written by us) | A rests with 5 shares at ₹100. B expires with 3 shares because no buyers exist. C buys 2 shares from A. A's remaining 3 shares are cancelled. |  REST A 100 5; EXPIRE B 3; FILL C A 100 2; CANCEL A 3  | Pass |

## Problems found and the rerun

### Issue 1: Incorrect ordering of final OPEN statements

- Test: `tests/no_cross`
- Expected: Remaining orders must be printed in their original arrival order.
- Actual: Buy orders were printed before sell orders, regardless of arrival sequence.
- Cause: Separate loops iterated over the bids and asks dictionaries.
- Fix: Replaced the separate loops with a single iteration over unique IDs in arrival order, printing only active orders.
- Rerun: Passed. OPEN statements now follow the required arrival order.

## Not checked yet

- Submission of a new order using an ID referenced by an unsuccessful cancellation.
- Independent verification of all internal order book invariants after every event.

Signed: Rajeshwari Vaghela