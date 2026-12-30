import pandas as pd
import numpy as np
from pathlib import Path
import download
from datetime import date

REFERENCE_DIR = Path(__file__).resolve().parent / "reference"

MIN_COMPANIES = 50
RANDOM_SEED = 42
# in order to ensure tht the order of selection of random numbers stays constant for a given set of companies

SOURCE_PATH = REFERENCE_DIR / "nifty500_2019_12_source.csv"
COMPANIES_PATH = REFERENCE_DIR / "companies.csv"


def validate_constituents(df):
    
    required_columns = [
        "company_name",
        "isin",
        "sector"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    for column in required_columns:
        df[column] = df[column].str.strip()

    df["isin"] = df["isin"].str.upper()

    if df.isna().any().any() or df.eq("").any().any():
        #  .isna() checks for misisng values
        # first .any() checks if each column contains a missing value and second one checks if any column failed that check
        # "" checks for empty strings as theyre not treated as a missing value by pandas
        raise ValueError("Missing constituent information")

    if df["isin"].duplicated().any():
        raise ValueError("Duplicate ISINs found")

    if len(df) != 501:
        raise ValueError(
            f"Expected 501 constituents, found {len(df)}"
        )

    return df.sort_values("isin").reset_index(drop=True)
    # Sorting by ISIN ensures that changing the original CSV's row order does not affect our random selection


def prepare_constituents():

    constituents = pd.read_csv(
        SOURCE_PATH,
        dtype="string"
    )

    mapping = download.load_isin_mapping()

    constituents["ticker"] = (
        constituents["ticker"].str.strip().str.upper()
    )

    mapping["ticker"] = (
        mapping["ticker"].str.strip().str.upper()
    )

    merged = constituents.merge(
        mapping,
        on="ticker",
        how="left",
        validate="one_to_one",
        indicator=True
    )

    unmatched = merged[
        merged["_merge"] == "left_only"
    ]

    print("Total constituents:", len(constituents))

    print("Matched constituents:",
          len(merged) - len(unmatched))

    print("Unmatched constituents:", len(unmatched))

    print("\nUnmatched records:")

    print(unmatched[["ticker", "company_name"]])

    if not unmatched.empty:
        raise ValueError(
            "Some constituents could not be mapped to ISINs"
        )

    if merged["isin"].isna().any():
        raise ValueError("Missing ISIN values")

    if merged["isin"].duplicated().any():
        raise ValueError("Duplicate ISINs found")

    merged = merged[
        ["company_name", "isin", "sector"]
    ].copy()

    return merged


def calculate_allocations(df):

    sector_counts = df["sector"].value_counts().sort_index()
    # "value_counts()" counts the no of companies in each sector

    allocations = pd.DataFrame(
        {"available_companies": sector_counts}
    )

    allocations["proportion"] = allocations["available_companies"] / len(df)
    allocations["ideal_allocation"] = allocations["proportion"] * MIN_COMPANIES
    
    allocations["selected_companies"] = (
    allocations["available_companies"] * MIN_COMPANIES
        + len(df) - 1
    ) // len(df)# np.ceil() applies the ceiling function to every element of the column

    return allocations


def select_companies(df, allocations):

    rng = np.random.default_rng(RANDOM_SEED)
    # rng is random number generator, the first no is 42, and if the next no is 38 for iteration 1, it will stay 38 for every iteration.
    # this also prevents us from getting an entirely new set of companies every time we run it

    selected_groups = []

    for sector, group in df.groupby("sector", sort=True):
        # pandas divides the original dataframe into smaller dataframes acc to sector
        count = int(
            allocations.loc[sector, "selected_companies"]
        )

        selected = group.sample(
            n=count, #selects the no of companies
            replace=False, # prevents duplication of companies
            random_state=rng #
        )

        selected_groups.append(selected)

    companies = pd.concat(
        selected_groups,
        ignore_index=True
    )

    return companies.sort_values(
        ["sector", "isin"]
    ).reset_index(drop=True)
    
    
def final_companies():

    df = prepare_constituents()
    df = validate_constituents(df)
    allocations = calculate_allocations(df)

    companies = select_companies(df, allocations)

    expected_count = allocations["selected_companies"].sum()

    if len(companies) != expected_count:
        raise ValueError("Incorrect sample size")

    if len(companies) < MIN_COMPANIES:
        raise ValueError("Insufficient companies selected")

    if companies["isin"].duplicated().any():
        raise ValueError("Duplicate selected companies")
    
    if df["company_name"].duplicated().any():
        raise ValueError("Duplicate company names found")

    if set(companies["sector"]) != set(df["sector"]):
        raise ValueError("Some sectors are missing")

    companies.to_csv(COMPANIES_PATH, index=False)

    allocations.to_csv(
        REFERENCE_DIR / "sector_allocations.csv"
    )

    print("\nSector allocations:")
    print(allocations)

    print("\nTotal companies selected:", len(companies))
    print("Random seed:", RANDOM_SEED)

    return companies


def investigate_unmatched():

    file_path = download.get_bhavcopy_path(
        date(2019, 12, 31)
    )

    df = pd.read_csv(
        file_path,
        compression="zip",
        dtype="string"
    )

    matches = df[
        df["SYMBOL"].str.contains(
            "NETWORK",
            case=False,
            na=False
        )
    ]

    print(matches[
        ["SYMBOL", "SERIES", "ISIN", "CLOSE"]
    ])
    
    
def investigate_historical_isin():

    for day in download.generate_dates(
        date(2020, 1, 1),
        date(2020, 1, 10)
    ):

        file_path = download.get_bhavcopy_path(day)

        if not file_path.exists():
            continue

        df = pd.read_csv(
            file_path,
            compression="zip",
            dtype="string"
        )

        matches = df[
            df["SYMBOL"] == "NETWORK18"
        ]

        if not matches.empty:

            print(day)

            print(matches[
                ["SYMBOL", "SERIES", "ISIN"]
            ])
            
            
def investigate_historical_isin():

    for day in download.generate_dates(
        date(2020, 1, 1),
        date(2020, 1, 10)
    ):

        file_path = download.get_bhavcopy_path(day)

        if not file_path.exists():
            continue

        df = pd.read_csv(
            file_path,
            compression="zip",
            dtype="string"
        )

        matches = df[
            df["SYMBOL"] == "NETWORK18"
        ]

        if not matches.empty:

            print(day)

            print(matches[
                ["SYMBOL", "SERIES", "ISIN"]
            ])

            
if __name__ == "__main__":

    companies = final_companies()

    print("\nSelected companies:")
    print(companies.to_string(index=False))
