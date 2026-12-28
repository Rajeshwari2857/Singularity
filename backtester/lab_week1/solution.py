import csv, math

filename = "./lab_prices.csv" 
fields = []  # Column names
rows = []    # Data rows

with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)  # Reader object

    fields = next(csvreader)  # Read header
    for row in csvreader:     # Read rows
        rows.append(row)
        
# dataset validation 

dates = [row[0] for row in rows]

if len(dates) != len(set(dates)):
    raise ValueError("Duplicate trading dates detected")

if len(dates) != 5:
    raise ValueError("Expected exactly five trading days")

if dates != sorted(dates):
    raise ValueError("Trading dates must be in chronological order")

# print('\n5 rows are:\n')
# for row in rows[:5]:  # Slices first 5 rows 
#     for col in row:
#         print(col, end=" ")
#     print()

day = 1
cash = 1000
shares = 0

while day<6:
    trade = 0
    index = day-1
 
    opening = float(rows[index][1])
    today_close = float(rows[index][2])
    
    if not all(math.isfinite(p) and p > 0 for p in (opening, today_close)):
        raise ValueError(f"Bad price on {rows[index][0]}")
        
    if day==2:
        trade = 5
    elif day==5:
        trade = -5

    fee = abs(trade)*opening*0.001
    
    # checking if we have enough cash
    if trade>0 and (cash < (trade*opening - fee)):
        raise ValueError(f"Insufficient cash on {rows[index][0]}")
    
    # checking if we have enough shares
    if trade<0 and (abs(trade) > shares):
        raise ValueError(f"Insufficient shares on {rows[index][0]}")
    
    shares = shares + trade
    cash = cash - trade*opening - fee

    if index==0:
        simple_return = "NA"
        complex_return = "NA"
    else: 
        yest_close = float(rows[index-1][2])
        today_close = float(rows[index][2])
        simple_return = f"{((today_close/yest_close)-1)*100:.2f}"
        complex_return = f"{math.log(today_close/yest_close)*100:.2f}"

    equity = cash + shares*today_close

    print(f"{rows[index][0]} {trade} {shares} {fee:.2f} {cash:.2f} {equity:.2f} {simple_return} {complex_return}")

    day += 1