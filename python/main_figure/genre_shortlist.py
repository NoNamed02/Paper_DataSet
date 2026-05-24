import numpy as np
import pandas as pd

from analysis_utils import load_halfyear_data


LATEST_HALFYEAR = "2025-H2"
OUTPUT_8 = "genre_shortlist_8.csv"
OUTPUT_6 = "genre_shortlist_6.csv"


def classify_quadrant(rci: float, momentum: float) -> str:
    if rci >= 0 and momentum >= 0:
        return "Blue Ocean"
    if rci >= 0 and momentum < 0:
        return "Maturing"
    if rci < 0 and momentum >= 0:
        return "Recovering"
    return "Red Ocean"


def build_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    latest = df[df["HalfYear"] == LATEST_HALFYEAR].copy()
    latest = latest.dropna(subset=["Momentum"]).copy()
    latest["Quadrant"] = latest.apply(
        lambda row: classify_quadrant(row["RCI"], row["Momentum"]), axis=1
    )
    latest["Distance"] = np.sqrt(latest["RCI"] ** 2 + latest["Momentum"] ** 2)
    latest["Abs_RCI"] = latest["RCI"].abs()
    latest["Abs_Momentum"] = latest["Momentum"].abs()
    return latest.sort_values(["Quadrant", "Distance"], ascending=[True, False])


def select_balanced(snapshot: pd.DataFrame, counts: dict[str, int]) -> pd.DataFrame:
    frames = []
    for quadrant, count in counts.items():
        subset = snapshot[snapshot["Quadrant"] == quadrant].nlargest(count, "Distance")
        frames.append(subset)

    result = pd.concat(frames, ignore_index=True)
    return result[
        [
            "Genre",
            "HalfYear",
            "Quadrant",
            "RCI",
            "Momentum",
            "CI",
            "Supply_Count",
            "Total_Reviews",
            "Distance",
        ]
    ].sort_values(["Quadrant", "Distance"], ascending=[True, False])


def main() -> None:
    df = load_halfyear_data()
    snapshot = build_snapshot(df)

    shortlist_8 = select_balanced(
        snapshot,
        {
            "Blue Ocean": 2,
            "Maturing": 2,
            "Recovering": 2,
            "Red Ocean": 2,
        },
    )
    shortlist_6 = select_balanced(
        snapshot,
        {
            "Blue Ocean": 2,
            "Maturing": 1,
            "Recovering": 1,
            "Red Ocean": 2,
        },
    )

    shortlist_8.to_csv(OUTPUT_8, index=False, encoding="utf-8-sig")
    shortlist_6.to_csv(OUTPUT_6, index=False, encoding="utf-8-sig")

    print("[8-genre shortlist]")
    print(shortlist_8.to_string(index=False))
    print()
    print("[6-genre shortlist]")
    print(shortlist_6.to_string(index=False))
    print()
    print(f"Saved: {OUTPUT_8}")
    print(f"Saved: {OUTPUT_6}")


if __name__ == "__main__":
    main()
