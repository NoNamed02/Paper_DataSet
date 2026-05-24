import pandas as pd
import plotly.graph_objects as go

# 1. 데이터 불러오기
df = pd.read_csv("HalfYearly_Genre_Analysis.csv")

# 장르 목록 추출 및 알파벳 순 정렬
genres = sorted(df['Genre'].unique())

# 2. 그래프 객체 생성
fig = go.Figure()

# 처음에는 첫 번째 장르만 보이게 설정
default_genre = genres[0]

# 3. 모든 장르의 정규화된 '출시수'와 '리뷰수' 데이터를 미리 그래프에 추가
for genre in genres:
    genre_df = df[df['Genre'] == genre].copy()

    # 0 기준 정규화: 각 장르별 최대값으로 나눔
    supply_max = genre_df['Supply_Count'].max()
    review_max = genre_df['Total_Reviews'].max()

    # 0으로 나누는 경우 방지
    if supply_max == 0:
        genre_df['Supply_norm'] = 0
    else:
        genre_df['Supply_norm'] = genre_df['Supply_Count'] / supply_max

    if review_max == 0:
        genre_df['Review_norm'] = 0
    else:
        genre_df['Review_norm'] = genre_df['Total_Reviews'] / review_max

    # 공급(출시수) 선
    fig.add_trace(go.Scatter(
        x=genre_df['HalfYear'],
        y=genre_df['Supply_norm'],
        name=f'{genre} 출시수 (공급)',
        mode='lines+markers',
        line=dict(width=3, color='#1f77b4'),
        visible=(genre == default_genre),
        customdata=genre_df[['Supply_Count']],
        hovertemplate=(
            '<b>%{x}</b><br>'
            '출시수(정규화): %{y:.3f}<br>'
            '출시수(원본): %{customdata[0]:,}'
            '<extra></extra>'
        )
    ))

    # 수요(총 리뷰수) 선
    fig.add_trace(go.Scatter(
        x=genre_df['HalfYear'],
        y=genre_df['Review_norm'],
        name=f'{genre} 리뷰수 (수요)',
        mode='lines+markers',
        line=dict(width=3, color='#d62728'),
        visible=(genre == default_genre),
        customdata=genre_df[['Total_Reviews']],
        hovertemplate=(
            '<b>%{x}</b><br>'
            '리뷰수(정규화): %{y:.3f}<br>'
            '리뷰수(원본): %{customdata[0]:,}'
            '<extra></extra>'
        )
    ))

# 4. 장르 선택 드롭다운 버튼 생성
buttons = []
for i, genre in enumerate(genres):
    visibility = [False] * (len(genres) * 2)
    visibility[i * 2] = True
    visibility[i * 2 + 1] = True

    button = dict(
        label=genre,
        method="update",
        args=[
            {"visible": visibility},
            {"title": f"<b>인디 게임 트렌드 정규화 비교: {genre} 장르 (2013-2025)</b>"}
        ]
    )
    buttons.append(button)

# 5. 그래프 레이아웃 설정
fig.update_layout(
    title=f"<b>인디 게임 트렌드 정규화 비교: {default_genre} 장르 (2013-2025)</b>",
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
        title='Half Year (6 Months)',
        tickangle=45
    ),
    yaxis=dict(
        title='정규화 값 (0 ~ 1)',
        range=[0, 1],
        tickformat='.1f'
    ),
    hovermode="x unified",
    legend=dict(
        x=0.01,
        y=0.95,
        bgcolor='rgba(255, 255, 255, 0.5)'
    ),
    margin=dict(t=100)
)

# 6. 결과 출력
fig.show()