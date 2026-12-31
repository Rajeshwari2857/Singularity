# Order book

Owner: Ruhan Dave | Validator: Rajeshwari Vaghela

Language and version: Python 3.13

Run from this folder: py order_book.py

Input: orders.txt, one row per event, in arrival order
- `L ID ACTION PRICE QUANTITY`
- `M ID ACTION 0 QUANTITY`
- `X ID`

Output:
- `REST ID PRICE QUANTITY`
- `FILL INCOMING_ID RESTING_ID PRICE QUANTITY`
- `EXPIRE ID QUANTITY`
- `CANCEL ID QUANTITY`
- `REJECT ID`
- `OPEN ID ACTION PRICE QUANTITY` for every order left, in arrival order

Tests: run from inside each folder in tests/ using `python ../../[your_file].py`, and compare with its expected.txt

Limits: one stock, whole-rupee prices, positive whole-share quantities, well-formed rows only

Design: see DESIGN.md | Checks: see VALIDATION.md
