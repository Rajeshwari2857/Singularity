# Run from the Guide02 folder (or a test folder). Rows are in arrival order.
import sys

book = {}   # id -> [side, price, shares left], kept in arrival order
seen = set()

with open("orders.txt", encoding="utf-8-sig") as source:
    for row in source:
        if not row.strip():
            continue
        kind, name, *fields = row.split()
        if kind not in ("L", "M", "X"):
            sys.exit(f"Bad row: {row.strip()}")

        if kind == "X":
            old = book.pop(name, None)
            if old:
                print("CANCEL", name, old[2])
            else:
                print("REJECT", name)
            continue

        if name in seen:
            print("REJECT", name)
            continue
        seen.add(name)
        side, price, left = fields[0], int(fields[1]), int(fields[2])
        sign = 1 if side == "B" else -1

        while left:
            opposite = [i for i in book if book[i][0] != side]
            if not opposite:
                break
            # min keeps the earliest order when two prices are equal.
            best = min(opposite, key=lambda i: sign * book[i][1])
            _, p, available = book[best]
            if kind == "L" and sign * p > sign * price:
                break
            size = min(left, available)
            print("FILL", name, best, p, size)
            left -= size
            book[best][2] -= size
            if not book[best][2]:
                del book[best]

        if left and kind == "L":
            book[name] = [side, price, left]
            print("REST", name, price, left)
        elif left:
            print("EXPIRE", name, left)

for name, order in book.items():
    print("OPEN", name, *order)
