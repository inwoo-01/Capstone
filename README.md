# Capstone 프로젝트

## 1. 개발 환경 준비

### 1) Python 가상환경 만들기 (추천)
```bash
python -m venv venv
source venv/bin/activate  # (Windows는 venv\\Scripts\\activate)
```

### 2) 필수 패키지 설치
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 2. 폴더 구조 

- `views/` : 임베딩, 감정점수 등 각종 뷰 관련 코드
- `data/` : 데이터 파일
- `news/` : 뉴스 수집 및 전처리 코드
- `requirements.txt` : 필요한 패키지 목록

---

## 3. data
 ```
 📦data
 ┣ 📂archive  → 기타
 ┃ ┣ 📂bigkinds2022~2024
 ┃ ┣ 📜.DS_Store
 ┃ ┗ 📜investing_news_links_sp500.csv
 ┣ 📂global_economy  → naver 글로벌 경제 기사
 ┃ ┣ 📂archive  → 기타
 ┃ ┃ ┣ 📜news_links_2023.csv
 ┃ ┃ ┣ 📜news_links_2024.csv
 ┃ ┃ ┗ 📜news_representative_2023.csv
 ┃ ┣ 📂embedded_news  → 임베딩된 뉴스
 ┃ ┃ ┣ 📂2022
 ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-01.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-02.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-03.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-04.npy
 ┃ ┃ ┃ ┗ 📜news_embeddings_2023-05.npy
 ┃ ┃ ┣ 📂2024
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┣ 📂raw_news  → 원본 뉴스
 ┃ ┃ ┣ 📂2022
 ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📜news_content_2023-01.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-02.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-03.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-04.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-05.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-06.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-07.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-08.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-09.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-10.csv
 ┃ ┃ ┃ ┣ 📜news_content_2023-11.csv
 ┃ ┃ ┃ ┗ 📜news_content_2023-12.csv
 ┃ ┃ ┣ 📂2024
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┣ 📜.DS_Store
 ┃ ┣ 📜news_content_2023.csv  → 1년치 (date,url,title,content)
 ┃ ┣ 📜news_links_sorted_2023.csv  → 1년치 (date,url)
 ┃ ┗ 📜news_links_sorted_2024.csv
 ┣ 📂keyword_news  → 민성씨 키워드 뉴스
 ┃ ┣ 📂QQQ
 ┃ ┃ ┣ 📂embedded_news  → 임베딩된 뉴스
 ┃ ┃ ┃ ┣ 📂2022
 ┃ ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📂2024
 ┃ ┃ ┃ ┗ 📜.DS_Store
 ┃ ┃ ┣ 📂raw_news  → 원본 뉴스 (월별로 나누어서 저장)
 ┃ ┃ ┃ ┣ 📂2022
 ┃ ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📂2024
 ┃ ┃ ┃ ┗ 📜.DS_Store
 ┃ ┃ ┣ 📜.DS_Store
 ┃ ┃ ┣ 📜QQQ_content_2022.csv
 ┃ ┃ ┣ 📜QQQ_links_2022.csv
 ┃ ┃ ┗ 📜QQQ_representative_2022.csv
 ┃ ┣ 📂archive
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┗ 📜.DS_Store
 ┣ 📂stock  → 주가 데이터 (2022~2024)
 ┃ ┣ 📂archive  → 기타
 ┃ ┃ ┣ 📜qqq_stock_2020~2024.csv
 ┃ ┃ ┣ 📜spy_stock_2020~2024.csv
 ┃ ┃ ┗ 📜xlf_stock_2020~2024.csv
 ┃ ┣ 📜.DS_Store
 ┃ ┣ 📜qqq_stock.csv
 ┃ ┣ 📜spy_stock.csv
 ┃ ┗ 📜xlf_stock.csv
 ┗ 📜.DS_Store
```