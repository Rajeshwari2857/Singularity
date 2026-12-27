import csv

filename = "./backtester/lab_prices.csv" 
fields = []  # Column names
rows = []    # Data rows

with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)  # Reader object

    fields = next(csvreader)  # Read header
    for row in csvreader:     # Read rows
        rows.append(row)

print('\n5 rows are:\n')
for row in rows[:5]:  # Slices first 5 rows 
    for col in row:
        print(col, end=" ")
    print()