import pandas as pd
from datetime import datetime
import os

def sort_and_split_news_links(input_file, output_dir):
    """
    뉴스 링크를 정렬하고 월별로 분할하여 저장합니다.
    
    Args:
        input_file (str): 입력 CSV 파일 경로
        output_dir (str): 출력 디렉토리 경로
    """
    # 출력 디렉토리 생성
    os.makedirs(output_dir, exist_ok=True)
    
    # CSV 파일 읽기
    print(f"📖 {input_file} 파일 읽는 중...")
    df = pd.read_csv(input_file)
    
    # 날짜 형식 변환 (YYYY.MM.DD -> YYYYMMDD)
    print("📅 날짜 형식 변환 중...")
    df['date'] = df['date'].str.replace('.', '')
    
    # 날짜 기준으로 정렬
    print("📊 날짜 기준 정렬 중...")
    df_sorted = df.sort_values('date')
    
    year = input_file.split('_')[-1].split('.')[0]

    # 정렬된 전체 데이터 저장 (원본 파일과 같은 위치에)
    sorted_file = os.path.join(os.path.dirname(input_file), f'news_links_sorted_{year}.csv')
    df_sorted.to_csv(sorted_file, index=False)
    print(f"✅ 정렬 완료: {sorted_file}에 저장되었습니다.")
    
    # 날짜 컬럼을 datetime 형식으로 변환 (YYYYMMDD 형식)
    df_sorted['date'] = pd.to_datetime(df_sorted['date'], format='%Y%m%d')
    
    # 월별로 그룹화하여 저장
    print("📅 월별 파일 분할 중...")
    for month in range(1, 13):
        # 해당 월의 데이터만 필터링
        month_data = df_sorted[df_sorted['date'].dt.month == month]
        
        if not month_data.empty:
            # 월별 파일명 생성 (예: news_content_2022-01.csv)
            year = df_sorted['date'].dt.year.iloc[0]  # 첫 번째 행의 연도 사용
            filename = f'news_content_{year}-{month:02d}.csv'
            filepath = os.path.join(output_dir, filename)
            
            # CSV 파일로 저장
            month_data.to_csv(filepath, index=False)
            print(f"✅ {year}년 {month}월 데이터가 {filepath}에 저장되었습니다. (링크 수: {len(month_data)})")

if __name__ == "__main__":
    # 2022년 데이터 처리
    # input_file = 'data/global_economy/raw_news/news_links_2022.csv'
    # output_dir = 'data/global_economy/raw_news/2022'
    # sort_and_split_news_links(input_file, output_dir)
    
    # 2024년 데이터 처리
    input_file = 'data/keyword_news/QQQ/QQQ_content_2024.csv'
    output_dir = 'data/keyword_news/QQQ/raw_news/2024'
    sort_and_split_news_links(input_file, output_dir) 