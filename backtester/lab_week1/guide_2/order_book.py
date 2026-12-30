orders_list = []

with open("orders.txt", "r") as orders:
    for order in orders:
        parts = order.split()  # takes each line and splits its contents into a list
        orders_list.append([parts[1], parts[2], int(parts[3]), int(parts[4])])

bids = []
asks = []

for x in (0,4):
    if orders_list[x][1]=="S":
        asks.append(orders_list[x][2])
    elif orders_list[x][1]=="B":
        bids.append(orders_list[x][2])

print(f"Best bid is {max(bids)}\nBest ask is {min(asks)}")
