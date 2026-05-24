import numpy as np
import pandas as pd

from analysis_utils import cohens_h, load_halfyear_data


RNG_SEED = 42
N_PERMUTATIONS = 10000
TIMESERIES_OUTPUT = "cohen_h_timeseries.csv"
TRANSITION_OUTPUT = "cohen_transition_table.csv"
SIGNIFICANCE_OUTPUT = "cohen_blue_red_significance.csv"


def permutation_test_mean_diff(
    a: np.ndarray, b: np.ndarray, n_permutations: int = N_PERMUTATIONS, seed: int = RNG_SEED
) -> tuple[float, float]:
    if len(a) == 0 or len(b) == 0:
        return np.nan, np.nan

    observed = float(np.mean(a) - np.mean(b))
    pooled = np.concatenate([a, b])
    rng = np.random.default_rng(seed)
    count = 0

    for _ in range(n_permutations):
        rng.shuffle(pooled)
        perm_a = pooled[: len(a)]
        perm_b = pooled[len(a) :]
        if abs(np.mean(perm_a) - np.mean(perm_b)) >= abs(observed):
            count += 1

    p_value = (count + 1) / (n_permutations + 1)
    return observed, p_value


def bootstrap_ci(
    values: np.ndarray, n_bootstrap: int = 5000, seed: int = RNG_SEED
) -> tuple[float, float]:
    if len(values) == 0:
        return np.nan, np.nan

    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_bootstrap):
        sample = rng.choice(values, size=len(values), replace=True)
        draws.append(np.mean(sample))

    low, high = np.percentile(draws, [2.5, 97.5])
    return float(low), float(high)


def build_timeseries(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Supply_Prop"] = np.where(
        df["Market_Supply_Total"] == 0, 0.0, df["Supply_Count"] / df["Market_Supply_Total"]
    )
    df["Review_Prop"] = np.where(
        df["Market_Review_Total"] == 0, 0.0, df["Total_Reviews"] / df["Market_Review_Total"]
    )
    df["Cohens_h"] = cohens_h(df["Review_Prop"], df["Supply_Prop"])
    df["Ocean_State"] = np.where(df["Cohens_h"] >= 0, "Blue", "Red")
    df["Prev_h"] = df.groupby("Genre")["Cohens_h"].shift(1)
    df["Prev_State"] = df.groupby("Genre")["Ocean_State"].shift(1)
    df["Delta_h"] = df["Cohens_h"] - df["Prev_h"]
    df["Abs_Delta_h"] = df["Delta_h"].abs()
    return df


def transition_table(timeseries: pd.DataFrame) -> pd.DataFrame:
    transitions = timeseries.dropna(subset=["Prev_State"]).copy()
    transitions["Transition"] = transitions["Prev_State"] + "->" + transitions["Ocean_State"]
    summary = (
        transitions.groupby("Transition", as_index=False)
        .agg(
            Count=("Transition", "size"),
            Mean_Delta_h=("Delta_h", "mean"),
            Mean_Abs_Delta_h=("Abs_Delta_h", "mean"),
        )
        .sort_values("Transition")
    )
    return summary


def significance_table(timeseries: pd.DataFrame) -> pd.DataFrame:
    transitions = timeseries.dropna(subset=["Prev_State", "Delta_h"]).copy()

    blue_delta = transitions.loc[transitions["Prev_State"] == "Blue", "Delta_h"].to_numpy()
    red_delta = transitions.loc[transitions["Prev_State"] == "Red", "Delta_h"].to_numpy()
    blue_abs = transitions.loc[transitions["Prev_State"] == "Blue", "Abs_Delta_h"].to_numpy()
    red_abs = transitions.loc[transitions["Prev_State"] == "Red", "Abs_Delta_h"].to_numpy()

    signed_diff, signed_p = permutation_test_mean_diff(blue_delta, red_delta)
    abs_diff, abs_p = permutation_test_mean_diff(blue_abs, red_abs)
    blue_ci = bootstrap_ci(blue_delta)
    red_ci = bootstrap_ci(red_delta)
    blue_abs_ci = bootstrap_ci(blue_abs)
    red_abs_ci = bootstrap_ci(red_abs)

    rows = [
        {
            "Metric": "Signed Delta_h",
            "Blue_N": len(blue_delta),
            "Red_N": len(red_delta),
            "Blue_Mean": np.mean(blue_delta) if len(blue_delta) else np.nan,
            "Blue_CI95_Low": blue_ci[0],
            "Blue_CI95_High": blue_ci[1],
            "Red_Mean": np.mean(red_delta) if len(red_delta) else np.nan,
            "Red_CI95_Low": red_ci[0],
            "Red_CI95_High": red_ci[1],
            "Mean_Diff_Blue_minus_Red": signed_diff,
            "Permutation_p": signed_p,
        },
        {
            "Metric": "Absolute Delta_h",
            "Blue_N": len(blue_abs),
            "Red_N": len(red_abs),
            "Blue_Mean": np.mean(blue_abs) if len(blue_abs) else np.nan,
            "Blue_CI95_Low": blue_abs_ci[0],
            "Blue_CI95_High": blue_abs_ci[1],
            "Red_Mean": np.mean(red_abs) if len(red_abs) else np.nan,
            "Red_CI95_Low": red_abs_ci[0],
            "Red_CI95_High": red_abs_ci[1],
            "Mean_Diff_Blue_minus_Red": abs_diff,
            "Permutation_p": abs_p,
        },
    ]

    return pd.DataFrame(rows)


def main() -> None:
    df = load_halfyear_data()
    timeseries = build_timeseries(df)
    transitions = transition_table(timeseries)
    significance = significance_table(timeseries)

    timeseries[
        [
            "Genre",
            "HalfYear",
            "Supply_Count",
            "Total_Reviews",
            "Supply_Prop",
            "Review_Prop",
            "Cohens_h",
            "Ocean_State",
            "Prev_State",
            "Delta_h",
            "Abs_Delta_h",
        ]
    ].to_csv(TIMESERIES_OUTPUT, index=False, encoding="utf-8-sig")
    transitions.to_csv(TRANSITION_OUTPUT, index=False, encoding="utf-8-sig")
    significance.to_csv(SIGNIFICANCE_OUTPUT, index=False, encoding="utf-8-sig")

    print("[Transition summary]")
    print(transitions.to_string(index=False))
    print()
    print("[Blue vs Red significance]")
    print(significance.to_string(index=False))
    print()
    print(f"Saved: {TIMESERIES_OUTPUT}")
    print(f"Saved: {TRANSITION_OUTPUT}")
    print(f"Saved: {SIGNIFICANCE_OUTPUT}")


if __name__ == "__main__":
    main()
