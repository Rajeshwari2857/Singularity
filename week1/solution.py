import csv, math

filename = "./backtester/lab/lab_prices.csv" 
fields = []  # Column names
rows = []    # Data rows

with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)  # Reader object

    fields = next(csvreader)  # Read header
    for row in csvreader:     # Read rows
        rows.append(row)

# print('\n5 rows are:\n')
# for row in rows[:5]:  # Slices first 5 rows 
#     for col in row:
#         print(col, end=" ")
#     print()

day = 1
cash = 1000
shares = 0
today_close = 0

while day<6:
    trade = 0
    index = day-1
    if day==2:
        trade = 5
    elif day==5:
        trade = -5

    open = float(rows[index][1])

    shares = shares + trade

    fee = abs(trade)*open*0.001

    cash = cash - trade*open - fee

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