import pandas as pd
from datetime import date
from download import get_bhavcopy_path, get_bhavcopy_info, download_bhavcopy


legacy_path = get_bhavcopy_path(date(2024, 7, 5))
udiff_path = get_bhavcopy_path(date(2024, 7, 8))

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
    
    file_path = get_bhavcopy_path(day)
    _, file_format = get_bhavcopy_info(day)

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
if __name__ == "__main__":

    legacy_df = parse_bhavcopy(date(2023, 11, 6))
    udiff_df = parse_bhavcopy(date(2025, 7, 8))

    print("LEGACY:")
    print(legacy_df.head())
    print(legacy_df.shape)
    print(legacy_df.dtypes)

    print("\nUDIFF:")
    print(udiff_df.head())
    print(udiff_df.shape)
    print(udiff_df.dtypes)

    print("\nMatching columns:")
    print(legacy_df.columns.equals(udiff_df.columns))

    print("\nMatching data types:")
    print(legacy_df.dtypes.equals(udiff_df.dtypes))