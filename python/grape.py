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

# 3. 모든 장르의 '출시수'와 '리뷰수' 데이터를 미리 그래프에 추가
for genre in genres:
    genre_df = df[df['Genre'] == genre]

    # 공급(출시수) 선 - 좌측 Y축
    fig.add_trace(go.Scatter(
        x=genre_df['HalfYear'],
        y=genre_df['Supply_Count'],
        name=f'{genre} 출시수 (공급)',
        mode='lines+markers',
        line=dict(width=3, color='#1f77b4'),
        yaxis='y',
        visible=(genre == default_genre)
    ))

    # 수요(총 리뷰수) 선 - 우측 Y축
    fig.add_trace(go.Scatter(
        x=genre_df['HalfYear'],
        y=genre_df['Total_Reviews'],
        name=f'{genre} 리뷰수 (수요)',
        mode='lines+markers',
        line=dict(width=3, color='#d62728'),
        yaxis='y2',
        visible=(genre == default_genre)
    ))

# 4. 장르를 선택할 수 있는 드롭다운(Dropdown) 버튼 생성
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
            {"title": f"<b>인디 게임 트렌드: {genre} 장르 (2013-2025)</b>"}
        ]
    )
    buttons.append(button)

# 5. 그래프 레이아웃 및 이중 축(Dual-axis) 설정
fig.update_layout(
    title=f"<b>인디 게임 트렌드: {default_genre} 장르 (2013-2025)</b>",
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
        title=dict(
            text='<b>출시수 (Supply)</b>',
            font=dict(color='#1f77b4')
        ),
        tickfont=dict(color='#1f77b4')
    ),
    yaxis2=dict(
        title=dict(
            text='<b>총 리뷰수 (Demand)</b>',
            font=dict(color='#d62728')
        ),
        tickfont=dict(color='#d62728'),
        overlaying='y',
        side='right'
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