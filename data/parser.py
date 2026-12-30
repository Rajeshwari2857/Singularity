import pandas as pd
from datetime import date
import download, validation
from pathlib import Path


LOG_DIR = Path(__file__).resolve().parent / "logs"

legacy_path = download.get_bhavcopy_path(date(2024, 7, 5))
udiff_path = download.get_bhavcopy_path(date(2024, 7, 8))

legacy_df = pd.read_csv(legacy_path, compression="zip")
udiff_df = pd.read_csv(udiff_path, compression="zip")

LEGACY_COLUMNS = {
    "TIMESTAMP": "date",
    "ISIN": "isin",
    "OPEN": "open",
    "HIGH": "high",
    "LOW": "low",
    "CLOSE": "close",
    "TOTTRDQTY": "volume",
    "SERIES": "series"
}


UDIFF_COLUMNS = {
    "TradDt": "date",
    "ISIN": "isin",
    "OpnPric": "open",
    "HghPric": "high",
    "LwPric": "low",
    "ClsPric": "close",
    "TtlTradgVol": "volume",
    "SctySrs": "series"
}


STANDARD_COLUMNS = [
    "date",
    "isin",
    "open",
    "high",
    "low",
    "close",
    "volume"
]


def standardize_types(df):

    text_columns = ["isin"]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip() # removes trailing and leading whitespaces
            .str.upper()
        )
    
    price_columns = ["open", "high", "low", "close"]

    for column in price_columns:
        df[column] = pd.to_numeric( 
            df[column], 
            errors="raise"
        ).astype("float64")
    
    # "pd.to_numeric()" converts numeric strings into actual numbers.  
    
    volume = pd.to_numeric(
        df["volume"],
        errors="raise"
    )

    if volume.isna().any():
        raise ValueError("Missing volume values")

    if (volume % 1 != 0).any():
        raise ValueError("Non-integer volume values")

    df["volume"] = volume.astype("int64")  
    # checking for fractional values before converting to integer

    return df


def parse_bhavcopy(day):
    
    file_path = download.get_bhavcopy_path(day)
    _, file_format = download.get_bhavcopy_info(day)

    # since we dont need url, we can just NOT store it locally for now and use _

    if not file_path.exists():
        raise FileNotFoundError(f"Bhavcopy not found for {day}")

    df = pd.read_csv(file_path, compression="zip")
    # df is a DATAFRAME constructed in RAM. pandas opens the ZIP archive, reads the CSV and makes df
    # original ZIP remains untouched

    if file_format == "legacy":
        column_mapping = LEGACY_COLUMNS
        date_format = "%d-%b-%Y"
        
    else:
        column_mapping = UDIFF_COLUMNS
        date_format = "%Y-%m-%d"

    missing_columns = set(column_mapping) - set(df.columns)
    # checking for missing columns since sets dont have duplicates
    # a set converted from a dictionary contains only the keys of the dict

    if missing_columns:
        raise ValueError(f"{day}: Missing columns {missing_columns}")

    df = df[list(column_mapping)].rename(columns=column_mapping)
    # equivalent to 
    # df = df[list(column_mapping)] selects the columns we need
    # df = df.rename(columns=column_mapping)

    df = df[df["series"] == "EQ"].copy()
    # .copy() creates an independent dataframe so that we can safely modify its columns

    df["date"] = pd.to_datetime(
        df["date"],
        format=date_format,
        errors="raise"
    )
    # changes the format of dates from string to 'date_format'
    # ie, from 05-JUL-2024 to 2024-07-05

    if df.empty:
        raise ValueError(f"No EQ records found for {day}")

    if not df["date"].eq(pd.Timestamp(day)).all():
        # .eq() performs element-wise equality comparison
        raise ValueError(f"Incorrect trading date in {file_path.name}")

    df = df[STANDARD_COLUMNS]
    df = standardize_types(df)
    df = df.reset_index(drop=True)
    # drop=true prevents old indices from becoming an additional column

    return df


def save_parser_logs(validation_reports, parsing_errors):

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if validation_reports:
        validation_df = pd.concat(
            validation_reports,
            ignore_index=True
        )
    else:
        validation_df = pd.DataFrame(
            columns=["date", "isin", "check"]
        )

    validation_df["action"] = "FLAGGED"

    validation_df.to_csv(
        LOG_DIR / "validation_issues.csv",
        index=False
    )

    errors_df = pd.DataFrame(
        parsing_errors,
        columns=["date", "error_type", "details"]
    )

    errors_df.to_csv(
        LOG_DIR / "parsing_errors.csv",
        index=False
    )
    
    
def parse_date_range(start_date, end_date):

    holidays = download.load_calendar("holidays.csv")
    special_sessions = download.load_calendar("special_sessions.csv")

    successful = []
    validation_reports = []
    parsing_errors = []

    for day in download.generate_dates(start_date, end_date):

        day_type, reason = download.classifying_day(
            day, holidays, special_sessions
        )

        if day_type not in ("TRADING_DAY"):
            continue

        try:
            df = parse_bhavcopy(day)
            issues = validation.validate_bhavcopy(df)

            if not issues.empty:
                validation_reports.append(issues)

            successful.append(df)

            print(
                f"{day}: Parsed {len(df)} rows, "
                f"{len(issues)} validation issues"
            )

        except Exception as e:

            parsing_errors.append({
                "date": day,
                "error_type": type(e).__name__,
                "details": str(e)
            })

            print(f"{day}: FAILED - {e}")

    save_parser_logs(validation_reports, parsing_errors)

    if not successful:
        raise ValueError("No Bhavcopies successfully parsed")

    combined_df = pd.concat(successful, ignore_index=True)
    # cuz every iteration produces a different dataframe per day
    # more efficient than repeatedly concatenating an increasingly large dataframe

    return combined_df


if __name__ == "__main__":

    df = parse_date_range(
        date(2024, 7, 1),
        date(2024, 7, 31)
    )

    print("\nCombined DataFrame:")
    print(df.head())

    print("\nTotal observations:", len(df))

    print("Unique dates:", df["date"].nunique())

    print("Unique ISINs:", df["isin"].nunique())

    print("\nData types:")
    print(df.dtypes)

    print("\nMemory usage (MB):")
    print(
        df.memory_usage(deep=True).sum() / 1024**2
    )