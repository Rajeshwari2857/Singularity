# Order book design
Owner: Ruhan Dave | Validator: Rajeshwari Vaghela 

## Inputs
Each row in orders.txt is one order or cancel, and the rows are processed line by line.
- Limit order: `L ID ACTION PRICE QUANTITY`
- Market order: `M ID ACTION 0 QUANTITY` (the 0 is only a placeholder)
- Cancel: `X ID`

ACTION is B (buy) or S (sell). Prices are in whole rupees and quantities are in whole shares.
Every new order must have an ID that has not been used before.
A row that does not start with L, M or X is a bad row. The program does not check for this yet.

## How the book is stored
The program stores the lines from orders.txt, and uses two separate dictionaries for bids
and asks. The order ID is the key, and a list of price and quantity is the value.

After event 4:

    bids = {"D": [99, 6]}
    asks = {"A": [102, 4], "B": [101, 3], "C": [101, 5]}

To find the best price, sorted() is used on the opposite side, with the price as the key
(-price for bids, so that the highest bid comes first). Orders with the same price stay in
the order they came in.

To cancel an order, its ID is searched for in both dictionaries and removed using pop().
A list called used_ids stores all the IDs, so that none of them can be used again (unless the current order is a CANCEL order).

## Why this structure
Dictionaries are very easy to use, work well with Python's built-in sorting, and allow an
order to be found directly by its ID. No other structure was considered.

To find the best price, every order on the opposite side is looked at. This is fine for a
small book, but would be slow for a very large one.

pop() can remove an order from the middle without changing the order of the others.

## Matching rules
An incoming limit buy trades while the lowest ask is within its limit, and an incoming
limit sell trades while the highest bid is within its limit. A market order has no limit. If at any instant the quantity of the incoming buy or sell trade is exhausted, no matter the order type, then the trade is stopped.

The better price goes first. At the same price, the order that came first goes first.
A trade happens at the resting order's price, for the smaller of the two quantities.
A partly filled resting order keeps its place.

If a limit order is not fully filled, the remaining quantity rests in the book (REST), and thus gets stored in either bids or asks.
If a market order is not fully filled, the remaining quantity expires (EXPIRE).

## Cancels and bad input
- Reused ID: the order is rejected, and the book does not change.
- Empty opposite side: a limit order rests, and a market order expires.
- Bad rows, zero quantities and bad prices are not checked yet.

## What Week 2 has to add
- Receiving new_order and cancel messages over TCP, one JSON message per line.
- Sending back ack, fill and book_update messages (Contract 2).
- Keeping the matching code separate from the network code.
- Rejecting zero quantities, bad prices and broken rows.
- Storing decimal prices as a whole number of ticks.
