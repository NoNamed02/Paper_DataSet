from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
PAPER_CODE_DIR = BASE_DIR.parent


def halfyear_sort_key(value: str) -> tuple[int, int]:
    year, half = value.split("-")
    return int(year), 0 if half == "H1" else 1


def halfyear_to_date(value: str) -> pd.Timestamp:
    year, half = value.split("-")
    month = 1 if half == "H1" else 7
    return pd.Timestamp(year=int(year), month=month, day=1)


def resolve_data_path(path: str = "HalfYearly_Genre_Analysis.csv") -> Path:
    candidate = Path(path)
    if candidate.is_absolute() and candidate.exists():
        return candidate

    local_candidate = BASE_DIR / path
    if local_candidate.exists():
        return local_candidate

    parent_candidate = PAPER_CODE_DIR / path
    if parent_candidate.exists():
        return parent_candidate

    raise FileNotFoundError(f"Could not find data file: {path}")


def load_halfyear_data(path: str = "HalfYearly_Genre_Analysis.csv") -> pd.DataFrame:
    df = pd.read_csv(resolve_data_path(path))
    df["HalfYear_dt"] = df["HalfYear"].apply(halfyear_to_date)
    df = df.sort_values(["Genre", "HalfYear_dt"]).reset_index(drop=True)

    market = (
        df.groupby("HalfYear", as_index=False)
        .agg(
            Market_Supply_Total=("Supply_Count", "sum"),
            Market_Review_Total=("Total_Reviews", "sum"),
        )
    )

    df = df.merge(market, on="HalfYear", how="left")
    df["CI"] = np.log1p(df["Total_Reviews"]) - np.log1p(df["Supply_Count"])
    df["Market_CI"] = np.log1p(df["Market_Review_Total"]) - np.log1p(df["Market_Supply_Total"])
    df["RCI"] = df["CI"] - df["Market_CI"]
    df["Momentum"] = df.groupby("Genre")["RCI"].diff()

    return df


def cohens_h(review_prop: pd.Series, supply_prop: pd.Series) -> pd.Series:
    review_prop = np.clip(review_prop.astype(float), 0.0, 1.0)
    supply_prop = np.clip(supply_prop.astype(float), 0.0, 1.0)
    return 2 * (np.arcsin(np.sqrt(review_prop)) - np.arcsin(np.sqrt(supply_prop)))
