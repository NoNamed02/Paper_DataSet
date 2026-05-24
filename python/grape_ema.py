import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. 데이터 불러오기
df = pd.read_csv("HalfYearly_Genre_Analysis.csv")

# 2. HalfYear를 시간순 정렬 가능한 날짜로 변환
def halfyear_to_date(value):
    year, half = value.split("-")
    month = 1 if half == "H1" else 7
    return pd.Timestamp(year=int(year), month=month, day=1)

df["HalfYear_dt"] = df["HalfYear"].apply(halfyear_to_date)

# 3. 장르 목록
genres = sorted(df["Genre"].unique())
default_genre = genres[0]

# EMA span: 반기 3개 기준으로 완만하게 스무딩
EMA_SPAN = 3

# 4. 2행 서브플롯 생성
fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.12,
    subplot_titles=("출시수 EMA", "리뷰수 EMA")
)

# 5. 장르별 trace 추가
for genre in genres:
    genre_df = df[df["Genre"] == genre].copy()
    genre_df = genre_df.sort_values("HalfYear_dt").reset_index(drop=True)

    genre_df["Supply_EMA"] = genre_df["Supply_Count"].ewm(
        span=EMA_SPAN, adjust=False
    ).mean()
    genre_df["Review_EMA"] = genre_df["Total_Reviews"].ewm(
        span=EMA_SPAN, adjust=False
    ).mean()

    is_visible = genre == default_genre

    fig.add_trace(
        go.Scatter(
            x=genre_df["HalfYear"],
            y=genre_df["Supply_EMA"],
            name=f"{genre} 출시수 EMA",
            mode="lines+markers",
            line=dict(width=3, color="#1f77b4"),
            marker=dict(size=7),
            visible=is_visible,
            customdata=genre_df[["Supply_Count"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "출시수 EMA: %{y:.2f}<br>"
                "출시수 원본: %{customdata[0]:,}"
                "<extra></extra>"
            ),
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Scatter(
            x=genre_df["HalfYear"],
            y=genre_df["Review_EMA"],
            name=f"{genre} 리뷰수 EMA",
            mode="lines+markers",
            line=dict(width=3, color="#d62728"),
            marker=dict(size=7),
            visible=is_visible,
            customdata=genre_df[["Total_Reviews"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "리뷰수 EMA: %{y:,.2f}<br>"
                "리뷰수 원본: %{customdata[0]:,}"
                "<extra></extra>"
            ),
        ),
        row=2,
        col=1,
    )

# 6. 드롭다운 버튼 생성
buttons = []
trace_count_per_genre = 2
total_traces = len(genres) * trace_count_per_genre

for i, genre in enumerate(genres):
    visibility = [False] * total_traces
    visibility[i * trace_count_per_genre] = True
    visibility[i * trace_count_per_genre + 1] = True

    buttons.append(
        dict(
            label=genre,
            method="update",
            args=[
                {"visible": visibility},
                {"title": f"<b>{genre} 장르 반기별 EMA 추세</b>"},
            ],
        )
    )

# 7. 레이아웃 설정
fig.update_layout(
    title=f"<b>{default_genre} 장르 반기별 EMA 추세</b>",
    title_font_size=20,
    updatemenus=[
        dict(
            active=0,
            buttons=buttons,
            x=0.0,
            xanchor="left",
            y=1.12,
            yanchor="top",
            bgcolor="white",
            bordercolor="gray",
        )
    ],
    hovermode="x unified",
    legend=dict(
        x=0.01,
        y=1.0,
        bgcolor="rgba(255, 255, 255, 0.5)",
    ),
    margin=dict(t=120, b=80),
    height=800,
)

fig.update_yaxes(title_text="출시수 EMA", row=1, col=1, color="#1f77b4")
fig.update_yaxes(title_text="리뷰수 EMA", row=2, col=1, color="#d62728")
fig.update_xaxes(title_text="Half Year (6 Months)", tickangle=45, row=2, col=1)

# 8. 결과 출력
fig.show()
