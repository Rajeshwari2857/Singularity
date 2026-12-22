from datetime import date
import requests, zipfile
from io import BytesIO
from pathlib import Path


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

    return url


def download_legacy(day):
    url = get_legacy_url(day)

    # saving the files
    raw_dir = (
        Path(__file__).resolve().parent
        / "raw"
        / "bhavcopy"
        / "legacy"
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
   
    # Check if the file already exists
    if file_path.exists():
        if zipfile.is_zipfile(file_path):
            print(f"Already downloaded: {filename}") 
            return 
        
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
    download_legacy(date(2020, 2, 1))     