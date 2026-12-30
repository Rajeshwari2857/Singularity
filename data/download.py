from datetime import date, timedelta
import requests, zipfile, time, csv
from io import BytesIO
from pathlib import Path
import pandas as pd

format_change_date = date(2024, 7, 8)
LOG_DIR = Path(__file__).resolve().parent / "logs"
REFERENCE_DIR = Path(__file__).resolve().parent / "reference"
MAX_ATTEMPTS = 3
SNAPSHOT_DATE = date(2019, 12, 31)


def get_legacy_url(day):
    year = day.year
    month = day.strftime("%b").upper()
    formatted_date = day.strftime("%d%b%Y").upper()
    # strftime() converts a date object into a formatted string.

    url = (
        f"https://archives.nseindia.com/content/"
        f"historical/EQUITIES/{year}/{month}/"
        f"cm{formatted_date}bhav.csv.zip"
    )
    # needs to be in the same format as the released zip format

    return url


def get_udiff_url(day):
    formatted_date = day.strftime("%Y%m%d")
    
    url = (
        "https://archives.nseindia.com/content/cm/"
        f"BhavCopy_NSE_CM_0_0_0_{formatted_date}_F_0000.csv.zip"
    )
    
    return url


def get_bhavcopy_info(day):
    
    if day < format_change_date:
        return get_legacy_url(day), "legacy"
    
    else:
        return get_udiff_url(day), "udiff"    
    
    
def get_bhavcopy_path(day):
    
    url, file_format = get_bhavcopy_info(day)

    # saving the files
    raw_dir = (
        Path(__file__).resolve().parent
        / "raw"
        / "bhavcopy"
        / file_format
        / str(day.year) #converts year which is an int to a str
    )
    # Using __file__ ensures that the file is saved in the correct location. 
    # Path(__file__) converts the path string into a Path object (relative path)
    # ".resolve()" Converts it into an absolute path
    # ".parent"	Gets the containing directory (data/ in our case)
    # "/" Joins path components

    filename = url.split("/")[-1]
    # ".split()" method divides a string url into a list using a specified separator. [-1] gave us the last element, ie, the filename
    file_path = raw_dir / filename
    
    return file_path
   
   
def download_bhavcopy(day):
    
    url, file_format = get_bhavcopy_info(day)

    file_path = get_bhavcopy_path(day)
    
    file_path.parent.mkdir(parents=True, exist_ok=True)
    # ".mkdir()" Creates directories
    # "exist_ok=True" Does not raise an error if the directory already exists.

    # Check if the file already exists to avoid duplicates
    
    filename = file_path.name
    
    # Check for an existing valid file
    if file_path.exists():
        if validate_zip(file_path):
            print(f"{day} | CACHED | {filename}")
            return file_path

    content = fetch_bhavcopy(url)

    # Validate the received ZIP
    if not validate_zip(BytesIO(content)):
        raise ValueError("Invalid ZIP archive")

    # avoiding partially written ZIP archive at the final destination by storing them in a temp variable first and then renaming it the file path
    temp_path = file_path.with_suffix(".zip.part")
    temp_path.write_bytes(content)
    temp_path.replace(file_path)
    
    # recording status in downloading_status.
    record_status(day, "DOWNLOADED", filename)
            
    return file_path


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

 
def generate_dates(start_date, end_date):
    
    day = start_date
    
    while day <= end_date:
        yield day 
        day += timedelta(days=1)
        

# recording status of file download as per date
def record_status(day, status, details):

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    log_path = LOG_DIR / "download_status.csv"

    write_header = (
        not log_path.exists()
        or log_path.stat().st_size == 0
    )

    with log_path.open("a", newline="", encoding="utf-8") as file:
        # "a"   Append mode; preserves previous records
        writer = csv.writer(file)

        if write_header:
            writer.writerow(["date", "status", "details"])
            # writes one row record

        writer.writerow([day.isoformat(), status, details])

    print(f"{day} | {status} | {details}")
    

# recording missing data in a csv and showing status in terminal
def audit_downloads(start_date, end_date):

    holidays = load_calendar("holidays.csv")
    special_sessions = load_calendar("special_sessions.csv")

    expected = 0
    available = 0
    missing = []

    for day in generate_dates(start_date, end_date):

        status, reason = classifying_day(
            day, holidays, special_sessions
        )

        if status != "TRADING_DAY":
            continue

        expected += 1

        file_path = get_bhavcopy_path(day)

        if not file_path.exists():
            missing.append((day, "File absent"))

        elif not validate_zip(file_path):
            missing.append((day, "Invalid ZIP"))
            #  BytesIO() allows python to inspect the downloaded file wo saving it to disk first
            #  zipfile.is_zipfile() checks whether the received content has a valid ZIP signature

        else:
            available += 1

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    report_path = LOG_DIR / "missing_data.csv"

    with report_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(["date", "reason"])

        for day, reason in missing:
            writer.writerow([day.isoformat(), reason])
            print(f"MISSING: {day} - {reason}")

    print("\n--- DATA COMPLETENESS REPORT ---")
    print(f"Expected trading days: {expected}")
    print(f"Available trading days: {available}")
    print(f"Missing trading days: {len(missing)}")

    if expected > 0:
        coverage = available / expected * 100
        print(f"Coverage: {coverage:.2f}%")

    return missing
    
    
# downloading data when given start and end date 
def download_date_range(start_date, end_date):

    holidays = load_calendar("holidays.csv")
    special_sessions = load_calendar("special_sessions.csv")

    for day in generate_dates(start_date, end_date):

        status, reason = classifying_day(
            day, holidays, special_sessions
        )

        if status != "TRADING_DAY":
            print(f"{day} | {status} | {reason}")
            continue

        try:
            download_bhavcopy(day)

        except requests.exceptions.Timeout:
            record_status(day, "FAILED", "Request timed out")

        except requests.exceptions.HTTPError as e:

            if e.response.status_code == 429:
                record_status(day, "FAILED", "Rate limit exceeded")
                break
            
            if e.response.status_code == 404:
                record_status(day, "MISSING", "HTTP 404")
            else:
                record_status(day, "FAILED", str(e))

        except requests.exceptions.RequestException as e:
            record_status(day, "FAILED", str(e))

        except ValueError as e:
            record_status(day, "INVALID", str(e))

        except OSError as e:
            record_status(day, "FAILED", str(e))


def validate_zip(source):

    try:
        with zipfile.ZipFile(source, "r") as archive:
            return archive.testzip() is None
        # archive.testzip() checks Cyclic Redunancy Check, used to detect accidental corruption of data

    except (zipfile.BadZipFile, OSError):
        return False
    
    
# makes sure 
def fetch_bhavcopy(url):

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            return response.content

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ):

            if attempt == MAX_ATTEMPTS:
                raise # re-raises the exception just caught

            print(f"Network failure. Attempt {attempt} failed.")

        except requests.exceptions.HTTPError as e:

            retryable_codes = {500, 502, 503, 504}

            if e.response.status_code not in retryable_codes:
                raise

            if attempt == MAX_ATTEMPTS:
                raise

            print(f"Server error. Attempt {attempt} failed.")

        finally:
            time.sleep(2)

        time.sleep(2 ** attempt)
        # 2** is used to progressively increaste the waiting time between unsuccessful requests, this is called exponential backoff


def load_isin_mapping():

    file_path = get_bhavcopy_path(SNAPSHOT_DATE)

    df = pd.read_csv(
        file_path,
        compression="zip",
        dtype="string"
    )

    mapping = df.loc[
        df["SERIES"].isin(["EQ", "BE"]),
        ["SYMBOL", "ISIN"]
    ].copy()

    mapping = mapping.rename(columns={
        "SYMBOL": "ticker",
        "ISIN": "isin"
    })
    
    mapping = mapping.drop_duplicates(
        subset=["ticker", "isin"]
    ).reset_index(drop=True)

    return mapping

    
if __name__ == "__main__":
    download_bhavcopy(SNAPSHOT_DATE)
    mapping = load_isin_mapping()

    print(mapping.head())
    print("Total records:", len(mapping))
    print("Unique tickers:", mapping["ticker"].nunique())
    print("Unique ISINs:", mapping["isin"].nunique())