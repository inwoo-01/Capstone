import pandas as pd
from datetime import datetime
import os

def sort_news_links(input_file='news/news_links_2023.csv', output_file='news/news_links_sorted_2023.csv'):
    # CSV 파일 읽기
    df = pd.read_csv(input_file)
    
    # 날짜 기준으로 정렬
    df_sorted = df.sort_values('date')
    
    # 정렬된 데이터 저장
    df_sorted.to_csv(output_file, index=False)
    print(f"정렬 완료: {output_file}에 저장되었습니다.")

if __name__ == "__main__":
    sort_news_links()

# CSV 파일 읽기
df = pd.read_csv('data/investing_news_links_sp500.csv')

# 날짜 컬럼을 datetime 형식으로 변환
df['date'] = pd.to_datetime(df['date'])

# 월별로 그룹화
for month in range(1, 13):
    # 해당 월의 데이터만 필터링
    month_data = df[df['date'].dt.month == month]
    
    if not month_data.empty:
        # 월별 파일명 생성 (예: 2023_01.csv)
        filename = f'data/2023_{month:02d}.csv'
        
        # CSV 파일로 저장
        month_data.to_csv(filename, index=False)
        print(f'{month}월 데이터가 {filename}에 저장되었습니다.') 