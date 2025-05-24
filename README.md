# Capstone 프로젝트

## 프로젝트 소개
이 저장소는 뉴스 데이터 임베딩, 감정점수 계산, 데이터 윈도우 생성 등 시계열 예측을 위한 데이터 전처리 및 실험 코드를 포함합니다.

---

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
