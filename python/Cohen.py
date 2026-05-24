import pandas as pd
import numpy as np
import plotly.graph_objects as go

# 1. 데이터 불러오기
df = pd.read_csv("HalfYearly_Genre_Analysis.csv")

# 2. HalfYear 문자열을 날짜로 변환
def halfyear_to_date(s):
    year, half = s.split("-")
    year = int(year)
    month = 1 if half == "H1" else 7
    return pd.Timestamp(year=year, month=month, day=1)

df["HalfYear_dt"] = df["HalfYear"].apply(halfyear_to_date)

# 3. 반기별 시장 전체 합 계산
halfyear_totals = (
    df.groupby("HalfYear", as_index=False)
      .agg(
          Market_Supply_Total=("Supply_Count", "sum"),
          Market_Review_Total=("Total_Reviews", "sum")
      )
)

# 원본 df에 반기별 전체 합 붙이기
df = df.merge(halfyear_totals, on="HalfYear", how="left")

# 4. 장르 목록
genres = sorted(df["Genre"].unique())

# 5. Cohen's h 계산 함수
def cohens_h(p1, p2):
    p1 = np.clip(p1, 0, 1)
    p2 = np.clip(p2, 0, 1)
    return 2 * (np.arcsin(np.sqrt(p1)) - np.arcsin(np.sqrt(p2)))

# 6. 두 점 사이의 0 교차점 계산
def interpolate_zero_crossing(x0, y0, x1, y1):
    t = -y0 / (y1 - y0)
    delta = x1 - x0
    x_cross = x0 + pd.to_timedelta(delta.total_seconds() * t, unit="s")
    return x_cross

fig = go.Figure()
default_genre = genres[0]

genre_trace_ranges = {}
trace_start = 0

for genre in genres:
    genre_df = df[df["Genre"] == genre].copy()
    genre_df = genre_df.sort_values("HalfYear_dt").reset_index(drop=True)

    # 7. 각 반기 시장 전체 대비 장르 비중 계산
    genre_df["Supply_Prop"] = np.where(
        genre_df["Market_Supply_Total"] == 0,
        0.0,
        genre_df["Supply_Count"] / genre_df["Market_Supply_Total"]
    )

    genre_df["Review_Prop"] = np.where(
        genre_df["Market_Review_Total"] == 0,
        0.0,
        genre_df["Total_Reviews"] / genre_df["Market_Review_Total"]
    )

    # 8. Cohen's h 계산
    # 수요 비중 - 공급 비중 방향
    genre_df["Cohens_h"] = cohens_h(
        genre_df["Review_Prop"],
        genre_df["Supply_Prop"]
    )

    is_visible = (genre == default_genre)

    # 9. 선분 단위 trace 생성
    for i in range(len(genre_df) - 1):
        x0 = genre_df.loc[i, "HalfYear_dt"]
        x1 = genre_df.loc[i + 1, "HalfYear_dt"]
        y0 = genre_df.loc[i, "Cohens_h"]
        y1 = genre_df.loc[i + 1, "Cohens_h"]

        # 둘 다 양수 또는 0 -> 블루오션 쪽
        if y0 >= 0 and y1 >= 0:
            fig.add_trace(go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line=dict(color="red", width=3),
                hoverinfo="skip",
                showlegend=False,
                visible=is_visible
            ))

        # 둘 다 음수 -> 레드오션 쪽
        elif y0 < 0 and y1 < 0:
            fig.add_trace(go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line=dict(color="blue", width=3),
                hoverinfo="skip",
                showlegend=False,
                visible=is_visible
            ))

        # 부호가 바뀌는 경우
        else:
            x_cross = interpolate_zero_crossing(x0, y0, x1, y1)

            if y0 >= 0:
                fig.add_trace(go.Scatter(
                    x=[x0, x_cross],
                    y=[y0, 0],
                    mode="lines",
                    line=dict(color="red", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                    visible=is_visible
                ))
                fig.add_trace(go.Scatter(
                    x=[x_cross, x1],
                    y=[0, y1],
                    mode="lines",
                    line=dict(color="blue", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                    visible=is_visible
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=[x0, x_cross],
                    y=[y0, 0],
                    mode="lines",
                    line=dict(color="blue", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                    visible=is_visible
                ))
                fig.add_trace(go.Scatter(
                    x=[x_cross, x1],
                    y=[0, y1],
                    mode="lines",
                    line=dict(color="red", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                    visible=is_visible
                ))

    # 10. 점(marker)
    marker_colors = np.where(genre_df["Cohens_h"] >= 0, "red", "blue")

    customdata = np.stack([
        genre_df["Supply_Count"],
        genre_df["Total_Reviews"],
        genre_df["Supply_Prop"],
        genre_df["Review_Prop"],
        genre_df["Market_Supply_Total"],
        genre_df["Market_Review_Total"]
    ], axis=-1)

    fig.add_trace(go.Scatter(
        x=genre_df["HalfYear_dt"],
        y=genre_df["Cohens_h"],
        mode="markers",
        marker=dict(
            color=marker_colors,
            size=9,
            line=dict(color="black", width=0.5)
        ),
        customdata=customdata,
        text=genre_df["HalfYear"],
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Cohen's h: %{y:.3f}<br>"
            "장르 출시 수: %{customdata[0]:,}<br>"
            "장르 리뷰 수: %{customdata[1]:,}<br>"
            "시장 내 출시 비중: %{customdata[2]:.4f}<br>"
            "시장 내 리뷰 비중: %{customdata[3]:.4f}<br>"
            "반기 전체 출시 수: %{customdata[4]:,}<br>"
            "반기 전체 리뷰 수: %{customdata[5]:,}"
            "<extra></extra>"
        ),
        showlegend=False,
        visible=is_visible
    ))

    trace_end = len(fig.data)
    genre_trace_ranges[genre] = (trace_start, trace_end)
    trace_start = trace_end

# 11. 드롭다운 버튼
buttons = []
total_traces = len(fig.data)

for genre in genres:
    visibility = [False] * total_traces
    start, end = genre_trace_ranges[genre]

    for i in range(start, end):
        visibility[i] = True

    buttons.append(dict(
        label=genre,
        method="update",
        args=[
            {"visible": visibility},
            {"title": f"<b>{genre} 장르 반기별 Cohen's h (시장 내 리뷰 비중 vs 출시 비중)</b>"}
        ]
    ))

# 12. 기준선
shape_lines = [
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=0, y1=0,
         line=dict(color="black", width=2, dash="solid")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=0.2, y1=0.2,
         line=dict(color="gray", width=1, dash="dot")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=-0.2, y1=-0.2,
         line=dict(color="gray", width=1, dash="dot")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=0.5, y1=0.5,
         line=dict(color="gray", width=1, dash="dash")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=-0.5, y1=-0.5,
         line=dict(color="gray", width=1, dash="dash")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=0.8, y1=0.8,
         line=dict(color="gray", width=1, dash="longdash")),
    dict(type="line", xref="paper", x0=0, x1=1, yref="y", y0=-0.8, y1=-0.8,
         line=dict(color="gray", width=1, dash="longdash")),
]

# 13. x축 tick 설정
all_dates = sorted(df["HalfYear_dt"].unique())
tickvals = all_dates
ticktext = [f"{d.year}-H1" if d.month == 1 else f"{d.year}-H2" for d in all_dates]

# 14. 레이아웃
fig.update_layout(
    title=f"<b>{default_genre} 장르 반기별 Cohen's h (시장 내 리뷰 비중 vs 출시 비중)</b>",
    title_font_size=20,
    updatemenus=[dict(
        active=0,
        buttons=buttons,
        x=0.0,
        xanchor="left",
        y=1.15,
        yanchor="top",
        bgcolor="white",
        bordercolor="gray"
    )],
    xaxis=dict(
        title="Half Year (6 Months)",
        tickmode="array",
        tickvals=tickvals,
        ticktext=ticktext,
        tickangle=45
    ),
    yaxis=dict(
        title="Cohen's h",
        zeroline=False
    ),
    hovermode="closest",
    shapes=shape_lines,
    annotations=[
        dict(x=1.01, y=0.2, xref="paper", yref="y", text="small", showarrow=False),
        dict(x=1.01, y=0.5, xref="paper", yref="y", text="medium", showarrow=False),
        dict(x=1.01, y=0.8, xref="paper", yref="y", text="large", showarrow=False),
        dict(x=1.01, y=-0.2, xref="paper", yref="y", text="-small", showarrow=False),
        dict(x=1.01, y=-0.5, xref="paper", yref="y", text="-medium", showarrow=False),
        dict(x=1.01, y=-0.8, xref="paper", yref="y", text="-large", showarrow=False),
    ],
    margin=dict(t=120, r=100)
)

fig.show()