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
 ┣ 📂archive
 ┃ ┣ 📂bigkinds2022~2024
 ┃ ┣ 📜.DS_Store
 ┃ ┗ 📜investing_news_links_sp500.csv
 ┣ 📂global_economy
 ┃ ┣ 📂archive
 ┃ ┃ ┗ 📜news_representative_2023.csv
 ┃ ┣ 📂embedded_news  🔔 임베딩 완료된 뉴스
 ┃ ┃ ┣ 📂2022
 ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-01.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-02.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-03.npy
 ┃ ┃ ┃ ┣ 📜news_embeddings_2023-04.npy
 ┃ ┃ ┃ ┗ 📜news_embeddings_2023-05.npy
 ┃ ┃ ┣ 📂2024
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┣ 📂raw_news  🔔 원본 뉴스 (연도 폴더는 월별로 나누어 content까지 추출한 것) ✅ 수집완료
 ┃ ┃ ┣ 📂2022  ✅ 수집완료
 ┃ ┃ ┣ 📂2023  ✅ 수집완료
 ┃ ┃ ┣ 📂2024  ✅ 수집완료
 ┃ ┃ ┣ 📜.DS_Store
 ┃ ┃ ┣ 📜news_links_2022.csv
 ┃ ┃ ┣ 📜news_links_2023.csv
 ┃ ┃ ┣ 📜news_links_2024.csv
 ┃ ┃ ┣ 📜news_links_sorted_2022.csv
 ┃ ┃ ┗ 📜news_links_sorted_2024.csv
 ┃ ┣ 📂sentiment  🔔 감정 점수
 ┃ ┃ ┣ 📂2022
 ┃ ┃ ┣ 📂2023
 ┃ ┃ ┣ 📂2024
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┗ 📜.DS_Store
 ┣ 📂keyword_news
 ┃ ┣ 📂QQQ
 ┃ ┃ ┣ 📂embedded_news
 ┃ ┃ ┃ ┣ 📂2022
 ┃ ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📂2024
 ┃ ┃ ┃ ┗ 📜.DS_Store
 ┃ ┃ ┣ 📂raw_news
 ┃ ┃ ┃ ┣ 📂2022
 ┃ ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📂2024
 ┃ ┃ ┃ ┗ 📜.DS_Store
 ┃ ┃ ┣ 📂sentiment
 ┃ ┃ ┃ ┣ 📂2022
 ┃ ┃ ┃ ┣ 📂2023
 ┃ ┃ ┃ ┣ 📂2024
 ┃ ┃ ┃ ┗ 📜.DS_Store
 ┃ ┃ ┣ 📜.DS_Store
 ┃ ┃ ┣ 📜QQQ_content_2022.csv
 ┃ ┃ ┣ 📜QQQ_content_2023.csv
 ┃ ┃ ┣ 📜QQQ_content_2024.csv
 ┃ ┃ ┣ 📜QQQ_links_2022.csv
 ┃ ┃ ┣ 📜QQQ_links_2023.csv
 ┃ ┃ ┗ 📜QQQ_links_2024.csv
 ┃ ┣ 📂SPY
 ┃ ┃ ┣ 📜SPY_content_2022.csv
 ┃ ┃ ┣ 📜SPY_content_2023.csv
 ┃ ┃ ┣ 📜SPY_content_2024.csv
 ┃ ┃ ┣ 📜SPY_links_2022.csv
 ┃ ┃ ┣ 📜SPY_links_2023.csv
 ┃ ┃ ┗ 📜SPY_links_2024.csv
 ┃ ┣ 📂XLF
 ┃ ┃ ┣ 📜XLF_content_2022.csv
 ┃ ┃ ┣ 📜XLF_content_2023.csv
 ┃ ┃ ┣ 📜XLF_content_2024.csv
 ┃ ┃ ┣ 📜XLF_links_2022.csv
 ┃ ┃ ┣ 📜XLF_links_2023.csv
 ┃ ┃ ┗ 📜XLF_links_2024.csv
 ┃ ┣ 📂archive
 ┃ ┃ ┗ 📜.DS_Store
 ┃ ┗ 📜.DS_Store
 ┣ 📂stock
 ┃ ┣ 📂archive
 ┃ ┣ 📜.DS_Store
 ┃ ┣ 📜qqq_stock.csv
 ┃ ┣ 📜spy_stock.csv
 ┃ ┗ 📜xlf_stock.csv
 ┗ 📜.DS_Store
```