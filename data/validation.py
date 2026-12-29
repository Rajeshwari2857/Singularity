import pandas as pd
import numpy as np


def validate_bhavcopy(df):

    issues = []
    checks = {
        "MISSING_VALUES":
            df.isna().any(axis=1),
            # df.isan() checks individual cell and returns a boolean value
            # axis=1 operation performed across columns of each row, one missing value makes the entire check fail

        "INVALID_ISIN":
            ~df["isin"].str.fullmatch(
                r"[A-Z]{2}[A-Z0-9]{9}[0-9]",
                na=False
            ),
            # ~ reverses boolean values so we perform operation on invalid ISIN values

        "NON_FINITE_PRICE":
            ~np.isfinite(
                df[["open", "high", "low", "close"]]
            ).all(axis=1),

        "NON_POSITIVE_PRICE":
            (df[["open", "high", "low", "close"]] <= 0)
            .any(axis=1),

        "NEGATIVE_VOLUME":
            df["volume"] < 0,

        "INVALID_OHLC":
            (
                (df["low"] > df["open"]) |
                (df["low"] > df["close"]) |
                (df["high"] < df["open"]) |
                (df["high"] < df["close"]) |
                (df["low"] > df["high"])
            ),

        "DUPLICATE_RECORD":
            df.duplicated(
                subset=["date", "isin"],
                keep=False
            )
            # each combination of date and ISIN should be unique
    }

    for check_name, mask in checks.items():

        invalid_rows = df.loc[
            mask, ["date", "isin"]
        ].copy()
        # .loc[] allows us to select both rows and columns
        # mask selects the rows that failed the check
        # ["date", "isin"] selects the columns needed to identify those observations

        invalid_rows["check"] = check_name

        issues.append(invalid_rows)

    return pd.concat(issues, ignore_index=True)