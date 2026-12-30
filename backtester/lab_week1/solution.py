import csv, math, zipfile

zip_folder = "../../data/raw/bhavcopy/legacy/2020/"
symbol = "RELIANCE" 

zip_files = ["cm01JAN2020bhav.csv.zip",
             "cm02JAN2020bhav.csv.zip",
             "cm03JAN2020bhav.csv.zip",
             "cm06JAN2020bhav.csv.zip",
             "cm07JAN2020bhav.csv.zip"]
zip_dates = ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"]

selected_rows = [] 

for i in range(len(zip_files)):
    found = False

    with zipfile.ZipFile(zip_folder + zip_files[i], 'r') as archive:
        data_csv = archive.namelist()[0]  # fetches the csv inside the zip
        lines = archive.read(data_csv).decode("utf-8").splitlines()

        csvreader = csv.reader(lines)
        header = next(csvreader)

        symbol_col = header.index("SYMBOL")
        series_col = header.index("SERIES")
        open_col = header.index("OPEN")
        close_col = header.index("CLOSE")

        for row in csvreader:
            if row[symbol_col] == symbol and row[series_col] == "EQ":
                selected_rows.append([zip_dates[i], row[open_col], row[close_col]])
                found = True

    if not found:
        raise ValueError(f"{symbol} not found on {zip_dates[i]}")

with open("./sol_lab_prices.csv", 'w', newline="") as outfile:
    csvwriter = csv.writer(outfile)
    csvwriter.writerow(["date", "open", "close"])
    csvwriter.writerows(selected_rows)

filename = "./sol_lab_prices.csv" 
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

days = 6
cash = 10000
shares = 0

for day in range(1, days):
    trade = 0
    index = day-1
 
    opening = float(rows[index][1])
    today_close = float(rows[index][2])
    
    if not all(math.isfinite(p) and p > 0 for p in (opening, today_close)):
        raise ValueError(f"Bad price on {rows[index][0]}")
        
    if day==2:
        trade = 4
    elif day==5:
        trade = -4

    fee = abs(trade)*opening*0.001
    
    # checking if we have enough cash
    if trade>0 and (cash < (trade*opening + fee)):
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
