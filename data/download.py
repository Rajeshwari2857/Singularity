from datetime import date
import requests
import zipfile
from io import BytesIO


def get_legacy_url(day):
    year = day.year
    month = day.strftime("%b").upper()
    formatted_date = day.strftime("%d%b%Y").upper()

    url = (
        f"https://archives.nseindia.com/content/"
        f"historical/EQUITIES/{year}/{month}/"
        f"cm{formatted_date}bhav.csv.zip"
    )

    return url


day = date(2020, 1, 1)

url = get_legacy_url(day)

response = requests.get(url, timeout=30)
response.raise_for_status()

print(response.status_code)
print(zipfile.is_zipfile(BytesIO(response.content)))