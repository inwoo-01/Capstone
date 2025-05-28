import torch
import numpy as np
import pandas as pd
from transformers import BertTokenizer, BertForSequenceClassification
from tqdm import tqdm
from collections import defaultdict


class NewsSentimentAnalyzer:
    def __init__(self, model_name="beomi/kcbert-base", model_path="kcbert.pt", max_len=256, stride=128):
        self.model_name = model_name
        self.max_len = max_len
        self.stride = stride
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # 사전 학습된 토크나이저 및 모델 로드
        self.tokenizer = BertTokenizer.from_pretrained(model_name)
        self.model = BertForSequenceClassification.from_pretrained(model_name, num_labels=3)
        self.model.load_state_dict(torch.load(model_path, map_location=self.device)) # 저장된 가중치 불러오기
        self.model.to(self.device)
        self.model.eval()

    # 전처리
    def clean_dataframe(self, df, text_column="content", date_column="date"):
        df = df[df["content"].notna() & (df["content"].str.strip() != "")]
        df[date_column] = pd.to_datetime(df[date_column])
        return df
    
    # 텍스트를 stride 방식으로 chunk 분할
    def chunk_text(self, text):
        tokens = self.tokenizer.tokenize(text)
        chunks = []
        for i in range(0, len(tokens), self.stride):
            chunk_tokens = tokens[i:i + self.max_len]
            chunk_text = self.tokenizer.convert_tokens_to_string(chunk_tokens)
            chunks.append(chunk_text)
            if i + self.max_len >= len(tokens): # 마지막 범위 조절
                break
        return chunks, tokens

    # 감정 예측 (chunk별 분석 후 평균)
    def predict_sentiment(self, text):
        chunks, tokens = self.chunk_text(text)

        if not chunks:
            return 1, [0.33, 0.33, 0.33]  # 빈 텍스트 예외 처리: 중립 반환

        # 추가로 앞 128 토큰만 추출해서 분석에 포함
        # chuck_text로 진행할 시 0~128 토큰은 한 번만 포함됨
        first_128_tokens = tokens[:128]
        first_128_text = self.tokenizer.convert_tokens_to_string(first_128_tokens)
        chunks.append(first_128_text)

        # 모델 입력
        inputs = self.tokenizer(chunks, return_tensors="pt", padding=True, truncation=True, max_length=self.max_len)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        # 모델 추론
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()

        # 평균 확률 계산 및 예측 클래스 반환
        avg_prob = np.mean(probs, axis=0)
        pred_class = int(np.argmax(avg_prob))
        return pred_class, avg_prob.tolist()

    # 예측 라벨을 -1(부정), 0(중립), 1(긍정)으로 변환
    def map_label(self, label):
        return {0: -1, 1: 0, 2: 1}[label]

    # 감정 분포를 기반으로 가중 점수 계산 (-1 ~ 1), 가중합 방식
    def weighted_score(self, probs):
        weights = [-1, 0, 1]
        return sum(p * w for p, w in zip(probs, weights))

    def analyze_dataframe(self, df, text_column="content", date_column = "date"):
        sentiments = []
        prob_list = []

        for text in tqdm(df[text_column].tolist(), desc="Stride 기반 감정 예측 중"):
            pred_class, prob = self.predict_sentiment(text)
            sentiments.append(pred_class)
            prob_list.append(prob)

        df["pred_label"] = sentiments
        df["pred_probs"] = prob_list
        df["label"] = df["pred_label"].map(self.map_label)
        df["pred_score"] = df["pred_probs"].apply(self.weighted_score)
        df.drop(columns="pred_label", inplace=True)

        # 날짜별 감정 점수
        sentiment_scores = defaultdict(list)
        for date, score in zip(df[date_column], df["pred_score"]) :
            date_str = date.strftime("%Y-%m-%d")
            sentiment_scores[date_str].append(score)

        # 날짜별 평균 감정 점수
        sentiment_scores_avg = {
            date: float(np.mean(scores)) for date, scores in sentiment_scores.items()
        }

        return df, sentiment_scores, sentiment_scores_avg

    