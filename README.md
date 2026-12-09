# 뉴스 감성 분석 기반 주가 예측 프로젝트

> 경제 뉴스의 비정형 텍스트를 정량화하여 금융 시계열 예측에 활용하는 졸업작품

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 프로젝트 유형 | 대학 졸업작품 · 4인 팀 프로젝트 |
| 개발 시기 | 2025년 상반기 (저장소 최종 개발 기록: 2025년 6월) |
| 분석 데이터 | 2022~2024년 경제 뉴스 및 ETF 가격 데이터 |
| 분석 대상 | QQQ, SPY, XLF |
| 담당자 | 최인우 (inwoo-01) |
| 핵심 담당 | 한국어·영어 뉴스 감성 분석 및 일별 감성 점수 데이터 구축 |

기존 가격 데이터만을 활용하는 시계열 예측에 경제 뉴스의 정보를 추가할 수 있도록, 뉴스 수집·전처리·감성 분석·특성 추출 파이프라인을 구성했습니다. 최종적으로 LSTM 기반 주가 예측에 뉴스 감성 정보를 활용하는 것을 목표로 했습니다.

## 2. 기술 스택

| 구분 | 기술 |
|---|---|
| Language | Python |
| Deep Learning / NLP | PyTorch, Hugging Face Transformers, KcBERT, FinBERT |
| Text Embedding (팀 구현) | Sentence Transformers |
| Data Processing | Pandas, NumPy |
| Data Collection (팀 구현) | Selenium, BeautifulSoup, Requests |
| Experiment | Jupyter Notebook |
| Collaboration | Git, GitHub, Pull Request |

## 3. 시스템 구조

```mermaid
flowchart TD
    A["경제 뉴스 수집 (2022~2024)"] --> B["뉴스 정제 및 전처리"]
    B --> C["언어 구분"]
    C --> D["한국어: KcBERT"]
    C --> E["영어: FinBERT"]
    D --> F["청크별 확률 집계 및 라벨 통일"]
    E --> F
    F --> G["기사별 감성 점수"]
    G --> H["일별 평균 감성 점수"]
    B --> I["뉴스 임베딩 (팀 구현)"]
    J["QQQ / SPY / XLF 가격 데이터"] -.-> K["시계열 입력 구성"]
    H -.-> K
    I -.-> K
    K -.-> L["LSTM 기반 주가 예측"]
```

실선은 저장소에서 확인할 수 있는 데이터 처리 및 특성 추출 단계이며, 점선은 후속 예측을 위한 설계 단계입니다. 현재 기본 브랜치에는 최종 LSTM 학습·평가 코드가 포함되어 있지 않지만, 별도 시연영상의 두 번째 사례에서 LSTM 학습 및 평가 과정을 확인할 수 있습니다.

## 4. 담당 업무 및 기술적 문제 해결

### 4.1 한국어·영어 뉴스 감성 분석

단일 모델로 언어가 혼재된 뉴스 데이터를 처리하는 대신, 기사 언어에 따라 적합한 감성 분석 모델을 선택하도록 구현했습니다.

- 한국어: `beomi/kcbert-base` 기반 3-class 감성 분류 모델 및 학습된 가중치 로드
- 영어: `ProsusAI/finbert` 기반 금융 뉴스 감성 분류
- 모델별 출력 라벨 순서를 부정·중립·긍정으로 통일
- CUDA 사용 가능 여부에 따른 추론 디바이스 선택

핵심 코드: [sentiment_classification.ipynb](views/text_views/sentiment_classification.ipynb)

### 4.2 Sliding Window 기반 장문 뉴스 처리

긴 뉴스 기사를 단순 절단할 경우 후반부 정보가 손실될 수 있으므로, 토큰 단위의 중첩 청크로 분할하여 분석했습니다.

| 설정 | 값 |
|---|---|
| Window length | 256 tokens |
| Stride | 128 tokens |
| Aggregation | 청크별 Softmax 확률 평균 |

```text
Chunk 1: tokens   0 ~ 255
Chunk 2: tokens 128 ~ 383
Chunk 3: tokens 256 ~ 511
...
```

기사 앞부분 128개 토큰을 별도 청크로 추가해 초반부 정보도 반영했습니다. 각 청크의 예측 확률을 평균하여 기사 단위 감성 분포를 산출합니다. 실제 모델 입력에는 특수 토큰과 최대 길이 제한에 따른 절단이 적용됩니다.

### 4.3 확률 기반 연속형 감성 점수

단순한 긍정·중립·부정 라벨 대신 각 클래스의 확률을 활용하여 감성의 방향과 강도를 하나의 수치로 표현했습니다.

```text
Sentiment Score = (-1 × P_negative) + (0 × P_neutral) + (1 × P_positive)
                = P_positive - P_negative
```

감성 점수 범위는 -1~1입니다. 예를 들어 부정 0.2, 중립 0.1, 긍정 0.7인 경우 감성 점수는 +0.5입니다. 이는 계산 방식 설명을 위한 예시이며 실제 모델 평가 결과가 아닙니다.

### 4.4 일별 감성 특성 구축

기사별 감성 점수를 날짜별로 집계하고 평균값을 산출하여 가격 데이터와 결합할 수 있는 형태로 구성했습니다. QQQ, SPY, XLF 관련 뉴스에 대해 감성 분석 결과를 저장했습니다.

### 4.5 LSTM 기반 주가 예측 실험 (시연영상 확인)

졸업작품 시연영상의 두 번째 사례(`LSTM을 이용한 주가 예측입니다`로 시작)에서 LSTM을 활용한 주가 시계열 예측 실험을 소개했습니다.

- **모델**: LSTM 기반 주가 예측 모델
- **데이터 분할**: 훈련 18개월, 검증 6개월, 테스트 12개월
- **전처리**: 훈련 데이터 기준으로 -1~1 범위 정규화 후 검증·테스트 데이터에 적용
- **과적합 대응**: `EarlyStopping`을 이용해 검증 손실이 개선되지 않을 때 학습을 중단하고, `ReduceLROnPlateau`로 학습률 조정
- **평가·관찰**: 손실(MSE) 및 예측 종가와 실제 종가의 움직임을 비교. 손실이 감소하더라도 상승·하락 방향을 정확히 예측하기 어렵다는 한계를 확인
- **개선 아이디어**: 주가 데이터에 뉴스 감성 분석 결과를 결합해 방향 예측 성능을 개선하는 접근 검토

위 내용은 **시연영상의 두 번째 사례**를 근거로 한 실험 설명입니다. 현재 공개용 저장소의 기본 브랜치에서는 해당 LSTM 학습·평가 소스 코드와 재현 가능한 모델 결과를 확인할 수 없으므로, 코드를 저장소에 포함한 것으로 서술하지 않습니다. 영상에는 다른 사례도 포함되어 있으며, 이 항목은 두 번째 LSTM 사례만 다룹니다.

## 5. 주요 산출물 및 코드

| 파일 또는 경로 | 설명 |
|---|---|
| [sentiment_classification.ipynb](views/text_views/sentiment_classification.ipynb) | 다국어 감성 분석 실험 및 결과 생성 |
| [sentiment.py](views/text_views/sentiment.py) | KcBERT 기반 감성 분석 클래스 |
| [news_embedding.py](views/text_views/news_embedding.py) | 다국어 뉴스 임베딩 및 날짜별 평균 벡터 (팀 구현) |
| [data_window.py](views/window/data_window.py) | 시계열 입력 윈도우 구성 초안 |
| `news/` | 뉴스 수집 및 전처리 코드 |
| `data/global_economy/` | 글로벌 경제 뉴스 및 분석 데이터 |
| `data/keyword_news/` | ETF 키워드별 뉴스 및 분석 데이터 |
| `data/stock/` | ETF 가격 데이터 |

주요 기여 기록:
- [2025.06.02 — 한국어·영어 분류 감성 분석](https://github.com/inwoo-01/Capstone/commit/e7633100b43d6b45755656d82d62327d93864274)
- [2025.06.05 — QQQ, SPY 감성 분석](https://github.com/inwoo-01/Capstone/commit/ef54f10269d19ca2228d4c936d09a8de7b69bcd4)
- [2025.06.06 — XLF 감성 분석](https://github.com/inwoo-01/Capstone/commit/2d3d26e5285302b719eb9d28247bb40dda1a06d5)

## 6. 개발 환경

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows (Git Bash)
source venv/Scripts/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

주요 기록 버전: PyTorch 2.6.0, Transformers 4.49.0, Pandas 2.2.1, NumPy 1.26.4.

현재 의존성 목록은 추가 보완이 필요하며, KcBERT 분류 가중치(`kcbert.pt`)는 별도로 확보해야 합니다. 따라서 위 명령만으로 전체 실험을 즉시 재현할 수 있는 상태는 아닙니다.

## 7. 결과 및 한계

- 다국어 뉴스 감성 분석 파이프라인과 ETF별 일별 감성 점수 데이터를 구축했습니다.
- 장문 텍스트 처리, 모델별 출력 체계 통일, 확률 기반 특성 추출을 경험했습니다.
- 시연영상의 두 번째 LSTM 사례에서는 예측 종가와 실제 종가의 변화를 비교했고, MSE 손실 개선만으로 상승·하락 방향을 충분히 예측하기 어렵다는 한계를 확인했습니다. 시연 내용을 통해 예측 지연(Lag) 가능성도 검토할 수 있으나, 정량적 성능 향상은 주장하지 않습니다. 해당 학습 코드는 현재 기본 브랜치에서 재현할 수 없습니다.
- 시계열 입력 윈도우 통합 및 웹 프론트엔드·백엔드는 미완성 상태입니다.

## 8. 향후 개선 방향

- 기사별 추론을 배치 추론으로 전환하고 처리 시간 측정
- 특수 토큰 길이 및 청크 중첩을 고려한 확률 집계 개선
- 뉴스 발표 시점과 거래일 정렬, 데이터 누수 방지
- 가격 정보만 사용하는 기준 모델과 뉴스 특성을 추가한 모델 비교
- MAE, RMSE, 방향 예측 정확도 및 예측 지연 분석
- 재현 가능한 모델 학습·평가 환경과 테스트 구축

---

본 저장소는 팀 졸업작품의 개발 기록이며, 개인 담당 범위와 팀 구현을 구분하여 기술했습니다. 뉴스 데이터 및 팀 코드의 외부 공개 권한과 인증정보 정리는 별도 검토가 필요합니다.
