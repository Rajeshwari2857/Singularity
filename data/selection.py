import pandas as pd
import numpy as np
from pathlib import Path
import download

REFERENCE_DIR = Path(__file__).resolve().parent / "reference"

MIN_COMPANIES = 50
RANDOM_SEED = 42
# in order to ensure tht the order of selection of random numbers stays constant for a given set of companies

SOURCE_PATH = REFERENCE_DIR / "nifty500_2019_12_source.csv"
CONSTITUENTS_PATH = REFERENCE_DIR / "nifty500_2019_12.csv"
COMPANIES_PATH = REFERENCE_DIR / "companies.csv"


def load_constituents():

    df = pd.read_csv(CONSTITUENTS_PATH, dtype="string")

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

    merged.to_csv(CONSTITUENTS_PATH, index=False)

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

    df = load_constituents()

    allocations = calculate_allocations(df)

    companies = select_companies(df, allocations)

    expected_count = allocations["selected_companies"].sum()

    if len(companies) != expected_count:
        raise ValueError("Incorrect sample size")

    if len(companies) < MIN_COMPANIES:
        raise ValueError("Insufficient companies selected")

    if companies["isin"].duplicated().any():
        raise ValueError("Duplicate selected companies")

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

if __name__ == "__main__":

    df = prepare_constituents()

    print("\nFirst five records:")
    print(df.head())

    print("\nColumns:")
    print(df.columns.tolist())

    # final_companies()