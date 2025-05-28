import pandas as pd
import os
from datetime import datetime

# CSV 파일 읽기
df = pd.read_csv('news/news_content_2023.csv')

# 날짜 컬럼을 datetime 형식으로 변환 (YYYYMMDD 형식)
df['date'] = pd.to_datetime(df['date'], format='%Y%m%d')

# 월별로 그룹화
monthly_groups = df.groupby(df['date'].dt.strftime('%Y-%m'))

# 결과를 저장할 디렉토리 생성
output_dir = 'news/monthly'
os.makedirs(output_dir, exist_ok=True)

# 각 월별로 CSV 파일 저장
for month, group in monthly_groups:
    output_file = os.path.join(output_dir, f'news_content_{month}.csv')
    # 원본 컬럼 순서 유지하면서 저장
    group[['date', 'url', 'title', 'content']].to_csv(output_file, index=False)
    print(f'{month} 데이터가 {output_file}에 저장되었습니다.')



###  TtTTTTTTTTTT