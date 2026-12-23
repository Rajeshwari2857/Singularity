from datetime import date
import requests, zipfile, time
from io import BytesIO
from pathlib import Path

format_change_date = date(2024, 7, 8)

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
    
    
if __name__ == "__main__":
    test_dates = [
        date(2020, 1, 1),
        date(2024, 7, 5),
        date(2024, 7, 6),
        date(2024, 7, 7),
        date(2024, 7, 8),
        date(2026, 12, 16)
    ]

    for day in test_dates:
        try:
            download_bhavcopy(day)
            
        except requests.exceptions.Timeout:
            print(f"{day}: Request timed out")
        
        except requests.exceptions.HTTPError as e:
           
            if e.response.status_code == 404:
                print(f"{day}: File not found")
            else: 
                print(f"{day}: HTTP error {e}")
        
        except requests.exceptions.RequestException as e:
            print(f"{day}: Network error {e}")
            
        except ValueError as e:
            print(f"{day}: Invalid data {e}")
            
        # handles file system related errors
        except OSError as e:
            print(f"{day}: File system error {e}") 
            
        # executes regardless of success or failure
        finally:
            time.sleep(2)