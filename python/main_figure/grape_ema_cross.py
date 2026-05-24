import pandas as pd
import plotly.graph_objects as go

from analysis_utils import halfyear_to_date, resolve_data_path


EMA_SPAN = 3


def normalize(series: pd.Series) -> pd.Series:
    max_value = series.max()
    if pd.isna(max_value) or max_value == 0:
        return pd.Series(0.0, index=series.index)
    return series / max_value


def crossing_points(genre_df: pd.DataFrame) -> pd.DataFrame:
    diff = genre_df["Review_EMA_Norm"] - genre_df["Supply_EMA_Norm"]
    prev_diff = diff.shift(1)
    crossing_mask = prev_diff.notna() & (diff * prev_diff < 0)

    if not crossing_mask.any():
        return pd.DataFrame(columns=["HalfYear_dt", "Cross_Y", "Label"])

    rows = []
    for idx in genre_df.index[crossing_mask]:
        y0 = prev_diff.loc[idx]
        y1 = diff.loc[idx]
        x0 = genre_df.loc[idx - 1, "HalfYear_dt"]
        x1 = genre_df.loc[idx, "HalfYear_dt"]
        t = -y0 / (y1 - y0)
        x_cross = x0 + (x1 - x0) * t
        supply_y = genre_df.loc[idx - 1, "Supply_EMA_Norm"] + (
            genre_df.loc[idx, "Supply_EMA_Norm"] - genre_df.loc[idx - 1, "Supply_EMA_Norm"]
        ) * t
        direction = "Demand > Supply" if diff.loc[idx] > 0 else "Supply > Demand"
        rows.append({"HalfYear_dt": x_cross, "Cross_Y": supply_y, "Label": direction})

    return pd.DataFrame(rows)


df = pd.read_csv(resolve_data_path("HalfYearly_Genre_Analysis.csv"))
df["HalfYear_dt"] = df["HalfYear"].apply(halfyear_to_date)
genres = sorted(df["Genre"].unique())
default_genre = genres[0]

fig = go.Figure()

for genre in genres:
    genre_df = df[df["Genre"] == genre].copy()
    genre_df = genre_df.sort_values("HalfYear_dt").reset_index(drop=True)

    genre_df["Supply_EMA"] = genre_df["Supply_Count"].ewm(span=EMA_SPAN, adjust=False).mean()
    genre_df["Review_EMA"] = genre_df["Total_Reviews"].ewm(span=EMA_SPAN, adjust=False).mean()
    genre_df["Supply_EMA_Norm"] = normalize(genre_df["Supply_EMA"])
    genre_df["Review_EMA_Norm"] = normalize(genre_df["Review_EMA"])

    visible = genre == default_genre
    crossings = crossing_points(genre_df)

    fig.add_trace(
        go.Scatter(
            x=genre_df["HalfYear_dt"],
            y=genre_df["Supply_EMA_Norm"],
            name=f"{genre} Supply EMA",
            mode="lines+markers",
            line=dict(color="#1f77b4", width=3),
            marker=dict(size=7),
            visible=visible,
            customdata=genre_df[["Supply_Count", "Supply_EMA"]],
            hovertemplate=(
                "<b>%{x|%Y-%m}</b><br>"
                "Normalized Supply EMA: %{y:.3f}<br>"
                "Supply Count: %{customdata[0]:,}<br>"
                "Supply EMA: %{customdata[1]:.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=genre_df["HalfYear_dt"],
            y=genre_df["Review_EMA_Norm"],
            name=f"{genre} Demand EMA",
            mode="lines+markers",
            line=dict(color="#d62728", width=3),
            marker=dict(size=7),
            visible=visible,
            customdata=genre_df[["Total_Reviews", "Review_EMA"]],
            hovertemplate=(
                "<b>%{x|%Y-%m}</b><br>"
                "Normalized Demand EMA: %{y:.3f}<br>"
                "Total Reviews: %{customdata[0]:,}<br>"
                "Demand EMA: %{customdata[1]:.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=crossings["HalfYear_dt"],
            y=crossings["Cross_Y"],
            name=f"{genre} Cross",
            mode="markers",
            marker=dict(color="#111111", size=11, symbol="diamond"),
            visible=visible,
            text=crossings["Label"],
            hovertemplate=(
                "<b>Cross Point</b><br>"
                "%{x|%Y-%m-%d}<br>"
                "%{text}<br>"
                "Normalized level: %{y:.3f}"
                "<extra></extra>"
            ),
        )
    )

buttons = []
trace_per_genre = 3
for i, genre in enumerate(genres):
    visible = [False] * (len(genres) * trace_per_genre)
    for offset in range(trace_per_genre):
        visible[i * trace_per_genre + offset] = True

    buttons.append(
        dict(
            label=genre,
            method="update",
            args=[
                {"visible": visible},
                {"title": f"<b>{genre} Genre EMA Cross Trend</b>"},
            ],
        )
    )

fig.update_layout(
    title=f"<b>{default_genre} Genre EMA Cross Trend</b>",
    title_font_size=20,
    updatemenus=[
        dict(
            active=0,
            buttons=buttons,
            x=0.0,
            xanchor="left",
            y=1.15,
            yanchor="top",
            bgcolor="white",
            bordercolor="gray",
        )
    ],
    xaxis=dict(title="Half Year (6 Months)", tickformat="%Y-H%q", tickangle=45),
    yaxis=dict(title="Normalized EMA (0-1)", range=[0, 1.05]),
    hovermode="x unified",
    legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.6)"),
    margin=dict(t=110, b=90),
)

fig.show()
