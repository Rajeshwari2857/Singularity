from datetime import date, timedelta
import requests, zipfile, time, csv
from io import BytesIO
from pathlib import Path
from trading_calendar import load_calendar, classifying_day

format_change_date = date(2024, 7, 8)
LOG_DIR = Path(__file__).resolve().parent / "logs"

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
    
    
def download_bhavcopy(day):
    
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

    raw_dir.mkdir(parents=True, exist_ok=True)
    # ".mkdir()" Creates directories
    # "exist_ok=True" Does not raise an error if the directory already exists.

    filename = url.split("/")[-1]
    # ".split()" method divides a string url into a list using a specified separator. [-1] gave us the last element, ie, the filename
    file_path = raw_dir / filename
   
    # Check if the file already exists to avoid duplicates
    if file_path.exists():
        if zipfile.is_zipfile(file_path):
            print(f"Already downloaded: {filename}") 
            return file_path
        
    # downloading the file
    response = requests.get(url, timeout=30)
    response.raise_for_status() 
    
    if not zipfile.is_zipfile(BytesIO(response.content)):
        # BytesIO() allows python to inspect the downloaded file wo saving it to disk first
        # zipfile.is_zipfile() checks whether the received content has a valid ZIP signature
        raise ValueError("Invalid ZIP archive")
    
    file_path.write_bytes(response.content)
    # ".write_bytes()" Writes binary content to a file
    
    print(f"Downloaded: {filename}")
    
    
def generate_dates(start_date, end_date):
    
    day = start_date
    
    while day <= end_date:
        yield day 
        day += timedelta(days=1)
        

def log_status(day, status, details):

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
    
    
def download_date_range(start_date, end_date):

    holidays = load_calendar("holidays.csv")
    special_sessions = load_calendar("special_sessions.csv")

    for day in generate_dates(start_date, end_date):

        status, reason = classifying_day(day, holidays, special_sessions)

        if status != "TRADING_DAY":
            log_status(day, status, reason)
            continue

        try:
            file_path = download_bhavcopy(day)

            log_status(day, "AVAILABLE", file_path.name)

        except requests.exceptions.Timeout:
            log_status(day, "FAILED", "Request timed out")

        except requests.exceptions.HTTPError as e:

            if e.response.status_code == 404:
                log_status(day, "MISSING", "HTTP 404")
            else:
                log_status(day, "FAILED", str(e))

        except requests.exceptions.RequestException as e:
            log_status(day, "FAILED", str(e))

        except ValueError as e:
            log_status(day, "INVALID", str(e))

        except OSError as e:
            log_status(day, "FAILED", str(e))

        finally:
            time.sleep(2)
       