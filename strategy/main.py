import argparse
import csv

parser = argparse.ArgumentParser()
parser.add_argument("--data", required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()

with open(args.data, "r", encoding="utf-8-sig", newline="") as infile:
    reader = csv.DictReader(infile)

    with open(args.out, "w", newline="") as outfile:
        writer = csv.writer(outfile)
        writer.writerow(["date", "ticker", "weight"])

        for row in reader:
            writer.writerow([row["date"], row["ticker"], 0.0])