## THE DATA PIPELINE

This folder contains everything that was needed to gather data, modify them according to our needs, handling edge cases so we don't miss a day unintentionally and make sure we parse them accurately.

Historical equity market data is obtained from the official NSE BhavCopy archives.


# A guide to the contents:

1. `logs/`

    `logs/download_status.csv` contains status of all files downloaded in their order, and the name by which they are stored

    `logs/missing_data.csv` contains dates of data that are not present along with their reason

2. `reference/`

    `reference/holidays.csv` contains list of all the holidays from the year 2020 to 2026

    `reference/special_sessions.csv` contains list of all the special trading session held from the year 2020 to 2026

3. `download.py` contains all the functions required to download NSE BhavCopy in its raw form
    
    The downloader supports two formats:
    - Legacy BhavCopy format: before 8 July 2024.
    - UDiFF BhavCopy format: from 8 July 2024 onwards.

    The downloader uses the NSE trading calendar to distinguish
    between:
    - Regular trading days
    - Weekends
    - Trading holidays
    - Special trading sessions, including Muhurat trading

    Special trading sessions take precedence over regular
    weekend restrictions.


## Running the Downloader
Navigate to the data directory:

```bash
cd data
python download.py
```

The downloader extracts raw NSE BhavCopy files for the
configured date range and sorts them year-wise in their respective format folders.


## Expected Output

The downloader reports the status of each date, including
successful downloads, cached files, holidays, weekends,
and unsuccessful downloads.

A data completeness report is generated at the end of
the execution in the terminal.