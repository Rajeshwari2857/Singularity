import csv
from datetime import date
from pathlib import Path

REFERENCE_DIR = Path(__file__).resolve().parent / "reference"


def load_calendar(filename):
    file_path = REFERENCE_DIR / filename

    calendar = {}

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        # "DictReader" produces a dictionary for each row in a csv file

        for row in reader:
            day = date.fromisoformat(row["date"])
            # converts date from str to int as csv values are read as strings
            calendar[day] = row["reason"]

    return calendar


def classifying_day(day, holidays, special_sessions):
    
    if day in special_sessions:
        return "TRADING_DAY", special_sessions[day]

    if day in holidays:
        return "HOLIDAY", holidays[day]

    if day.weekday() >= 5:
        return "WEEKEND", "Saturday or Sunday"

    return "TRADING_DAY", "Regular trading session"    