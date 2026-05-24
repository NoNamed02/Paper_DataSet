import pandas as pd
import matplotlib.pyplot as plt

# 1. 데이터 불러오기
df = pd.read_csv("HalfYearly_Genre_Analysis.csv")

# 2. 반기(HalfYear)별로 모든 장르의 출시수와 리뷰수 합산 (전체 시장 트렌드)
trend_df = df.groupby('HalfYear').agg({
    'Supply_Count': 'sum',
    'Total_Reviews': 'sum'
}).reset_index()

# 3. 그래프 그리기 준비 (크기 설정)
fig, ax1 = plt.subplots(figsize=(14, 7))

# 4. 첫 번째 선 그래프: 출시수 (좌측 Y축)
color1 = 'tab:blue'
ax1.set_xlabel('Half Year (6 Months)', fontsize=12)
ax1.set_ylabel('Supply Count (Number of Games)', color=color1, fontsize=12)
line1 = ax1.plot(trend_df['HalfYear'], trend_df['Supply_Count'], color=color1, marker='o', linewidth=2, label='Total Supply (Games)')
ax1.tick_params(axis='y', labelcolor=color1)
ax1.tick_params(axis='x', rotation=45) # X축 라벨 겹침 방지를 위해 45도 회전
ax1.grid(True, linestyle='--', alpha=0.6)

# 5. 두 번째 선 그래프: 총 리뷰수 (우측 Y축 보조축 생성)
ax2 = ax1.twinx()  
color2 = 'tab:red'
ax2.set_ylabel('Total Reviews', color=color2, fontsize=12)
line2 = ax2.plot(trend_df['HalfYear'], trend_df['Total_Reviews'], color=color2, marker='s', linewidth=2, label='Total Reviews (Demand)')
ax2.tick_params(axis='y', labelcolor=color2)

# 6. 범례(Legend) 하나로 합치기
lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left', fontsize=11)

# 7. 그래프 제목 및 출력
plt.title('Indie Game Market Trend: Supply vs Demand (2013-2025)', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.show()