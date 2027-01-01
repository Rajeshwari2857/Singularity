orders_list = []

with open("orders.txt", "r") as orders:
    for order in orders:
        parts = order.split()  # takes each line and splits its contents into a list
        for n in range(3,5):
            try:
                parts[n] = int(parts[n])  # convert the numerical characters in the text to integer
            except IndexError:
                continue
        orders_list.append(parts)


bids = {} # stores pending buy orders
asks = {} #stores pending sell orders
used_ids = []

for x in range(len(orders_list)):

    order_type = orders_list[x][0]
    
    id = orders_list[x][1]

    if id in used_ids:
        if order_type!="X":
            print(f"REJECT {id}") # Reject an id if already used, unless it is a CANCEL order
            continue
    used_ids.append(id)


    try:
        action = orders_list[x][2]
        order_price = orders_list[x][3]
        order_quantity = orders_list[x][4]
    except IndexError:
        print(end="")

    if order_type=="X":
        try:
            quantity_left = bids[id][1]
            bids.pop(id) 
            print(f"CANCEL {id} {quantity_left}")
        except KeyError:
            try:
                quantity_left = asks[id][1]
                asks.pop(id)
                print(f"CANCEL {id} {quantity_left}")
            except KeyError:
                print(f"REJECT {id}")

    elif action=="S":
        # making a list of eligible bids that are sorted first by decreasing prices (program will automatically sort them in order they arrived)
        eligible_bids = {
            order_id: info
            for order_id, info in sorted(
                (item for item in bids.items() if order_type== "M" or item[1][0] >= order_price),  # in case of a market order, all bids will be eligible (since 'price' in order list will be 0)
                key=lambda item: -item[1][0],
            )
        }
        while eligible_bids:
            order_id, info = next(iter(eligible_bids.items()))
            size = min(order_quantity, info[1])
            print(f"FILL {id} {order_id} {info[0]} {size}")
            order_quantity -= size
            info[1] -= size
            if info[1] <= 0:
                eligible_bids.pop(order_id)
                bids.pop(order_id)
            elif info[1] > 0:
                bids[order_id] = list(info)
            if order_quantity<=0:
                break
        if order_quantity>0 and order_type=="M":
            print(f"EXPIRE {id} {order_quantity}") # if eligible bids are empty and order is market order, then expire it
        elif order_quantity>0 and order_type=="L":
            print(f"REST {id} {order_price} {order_quantity}")
            asks[id] = [order_price,order_quantity] # if eligible bids are empty and order is limit order, then store it


    elif action=="B":
        # making a list of eligible asks that are sorted first by increasing prices (program will automatically sort them in order they arrived)
        eligible_asks = {
            order_id: info
            for order_id, info in sorted(
                (item for item in asks.items() if order_type== "M" or item[1][0] <= order_price),
                key=lambda item: item[1][0],
            )
        }
        while eligible_asks:
            order_id, info = next(iter(eligible_asks.items()))
            size = min(order_quantity, info[1])
            print(f"FILL {id} {order_id} {info[0]} {size}")
            order_quantity -= size
            info[1] -= size
            if info[1] <= 0:
                eligible_asks.pop(order_id)
                asks.pop(order_id)
            elif info[1] > 0:
                asks[order_id] = list(info)
            if order_quantity<=0:
                break
        if order_quantity>0 and order_type=="M":
            print(f"EXPIRE {id} {order_quantity}") # if eligible asks are empty and order is market order, then expire it
        elif order_quantity>0 and order_type=="L":
            print(f"REST {id} {order_price} {order_quantity}")
            bids[id] = [order_price,order_quantity] # if eligible asks are empty and order is limit order, then store it


# look for pending orders
for order_id in dict.fromkeys(used_ids):
    if order_id in bids:
        info = bids[order_id]
        print(f"OPEN {order_id} B {info[0]} {info[1]}")

    elif order_id in asks:
        info = asks[order_id]
        print(f"OPEN {order_id} S {info[0]} {info[1]}")