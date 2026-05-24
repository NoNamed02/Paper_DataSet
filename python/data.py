import pandas as pd
import glob

# 1. 분리된 모든 장르별 CSV 파일 읽어오기 및 하나의 데이터프레임으로 병합
# (파일이 있는 디렉토리에서 실행하거나, 경로를 수정해주세요)
file_list = glob.glob("IndieGameDetailList_*_Fixed.csv")

# 빈 리스트를 만들어 각 데이터를 담은 후 병합합니다.
df_list = []
for file in file_list:
    try:
        temp_df = pd.read_csv(file)
        df_list.append(temp_df)
    except Exception as e:
        print(f"{file} 읽기 오류: {e}")

# 모든 데이터를 하나로 합치기
df = pd.concat(df_list, ignore_index=True)

# 2. YearMonth 컬럼을 활용하여 6개월(상/하반기) 단위 구분 생성
# '2024-05' -> '2024-H1' (상반기), '2024-09' -> '2024-H2' (하반기)
df['Year'] = df['YearMonth'].str[:4]
df['Month'] = df['YearMonth'].str[5:7].astype(int)

# 월이 6 이하이면 H1, 크면 H2를 부여하여 새로운 컬럼 생성
df['HalfYear'] = df['Year'] + '-' + df['Month'].apply(lambda x: 'H1' if x <= 6 else 'H2')

# 3. 장르(Genre) 및 6개월 단위(HalfYear)로 그룹화하여 집계
# - 공급수(출시수): AppID의 개수(count)
# - 총 리뷰수: TotalReviews의 합계(sum)
# 만약 이전 대화에서 논의한 '중앙값(Median)'이 필요하다면 'TotalReviews': ['sum', 'median'] 으로 수정할 수 있습니다.
summary_df = df.groupby(['Genre', 'HalfYear']).agg(
    Supply_Count=('AppID', 'count'),        # 공급수 (출시된 게임 수)
    Total_Reviews=('TotalReviews', 'sum')   # 리뷰수 (전체 리뷰의 합)
).reset_index()

# 4. 보기 편하게 장르와 시계열 순으로 정렬
summary_df = summary_df.sort_values(by=['Genre', 'HalfYear'])

# 5. 결과를 CSV 파일로 저장 (한글 깨짐 방지를 위해 utf-8-sig 사용)
output_filename = "HalfYearly_Genre_Analysis.csv"
summary_df.to_csv(output_filename, index=False, encoding='utf-8-sig')

print(f"데이터 집계가 완료되었습니다. 결과가 '{output_filename}'로 저장되었습니다.")