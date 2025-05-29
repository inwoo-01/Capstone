import torch
import numpy as np
import pandas as pd
from transformers import BertTokenizer, BertForSequenceClassification
from tqdm import tqdm
from collections import defaultdict
import logging
from typing import Tuple, List, Dict, Union, Optional

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NewsSentimentAnalyzer:
    """
    뉴스 텍스트의 감정을 분석하는 클래스입니다.
    BERT 모델을 사용하여 텍스트의 감정을 부정(-1), 중립(0), 긍정(1)으로 분류합니다.
    """
    
    def __init__(self, model_name: str = "beomi/kcbert-base", model_path: str = "kcbert.pt", max_len: int = 256, stride: int = 128):
        """
        Args:
            model_name (str): 사용할 BERT 모델의 이름
            model_path (str): 학습된 모델 가중치 파일 경로
            max_len (int): 입력 시퀀스의 최대 길이
            stride (int): 텍스트 분할 시 사용할 스트라이드 값
        """
        self.model_name = model_name
        self.max_len = max_len
        self.stride = stride
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")

        try:
            # 사전 학습된 토크나이저 및 모델 로드
            self.tokenizer = BertTokenizer.from_pretrained(model_name)
            self.model = BertForSequenceClassification.from_pretrained(model_name, num_labels=3)
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            self.model.to(self.device)
            self.model.eval()
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise

    # 🚫 굳이 필요 없을 수도 있음
    def clean_dataframe(self, df: pd.DataFrame, text_column: str = "content", date_column: str = "date") -> pd.DataFrame:
        """
        데이터프레임을 전처리합니다.

        Args:
            df (pd.DataFrame): 전처리할 데이터프레임
            text_column (str): 텍스트가 있는 컬럼명
            date_column (str): 날짜가 있는 컬럼명

        Returns:
            pd.DataFrame: 전처리된 데이터프레임
        """
        df = df[df[text_column].notna() & (df[text_column].str.strip() != "")]
        df[date_column] = pd.to_datetime(df[date_column])
        logger.info(f"Cleaned dataframe: {len(df)} rows remaining")
        return df
    
    def chunk_text(self, text: str) -> Tuple[List[str], List[str]]:
        """
        텍스트를 stride 방식으로 chunk 분할합니다.

        Args:
            text (str): 분할할 텍스트

        Returns:
            Tuple[List[str], List[str]]: 분할된 텍스트 청크와 토큰 리스트
        """
        tokens = self.tokenizer.tokenize(text)
        chunks = []
        for i in range(0, len(tokens), self.stride):
            chunk_tokens = tokens[i:i + self.max_len]
            chunk_text = self.tokenizer.convert_tokens_to_string(chunk_tokens)
            chunks.append(chunk_text)
            if i + self.max_len >= len(tokens):
                break
        logger.debug(f"Text chunked into {len(chunks)} chunks")
        return chunks, tokens

    def predict_sentiment(self, text: str) -> Tuple[int, List[float]]:
        """
        텍스트의 감정을 예측합니다.

        Args:
            text (str): 분석할 텍스트

        Returns:
            Tuple[int, List[float]]: 예측된 클래스와 확률 분포
        """
        chunks, tokens = self.chunk_text(text)

        if not chunks:
            logger.warning("Empty text received, returning neutral sentiment")
            return 1, [0.33, 0.33, 0.33]

        first_128_tokens = tokens[:128]
        first_128_text = self.tokenizer.convert_tokens_to_string(first_128_tokens)
        chunks.append(first_128_text)

        try:
            inputs = self.tokenizer(chunks, return_tensors="pt", padding=True, truncation=True, max_length=self.max_len)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()

            avg_prob = np.mean(probs, axis=0)
            pred_class = int(np.argmax(avg_prob))
            logger.debug(f"Predicted class: {pred_class}, Probabilities: {avg_prob.tolist()}")
            return pred_class, avg_prob.tolist()
        except Exception as e:
            logger.error(f"Error in sentiment prediction: {str(e)}")
            raise

    def map_label(self, label: int) -> int:
        """
        예측 라벨을 -1(부정), 0(중립), 1(긍정)으로 변환합니다.

        Args:
            label (int): 원본 라벨

        Returns:
            int: 변환된 라벨
        """
        return {0: -1, 1: 0, 2: 1}[label]

    def weighted_score(self, probs: List[float]) -> float:
        """
        감정 분포를 기반으로 가중 점수를 계산합니다.

        Args:
            probs (List[float]): 각 클래스의 확률 분포

        Returns:
            float: -1에서 1 사이의 가중 점수
        """
        weights = [-1, 0, 1]
        return sum(p * w for p, w in zip(probs, weights))

    def analyze_dataframe(self, df: pd.DataFrame, text_column: str = "content", date_column: str = "date") -> Tuple[pd.DataFrame, Dict[str, List[float]], Dict[str, float]]:
        """
        데이터프레임의 모든 텍스트에 대해 감정 분석을 수행합니다.

        Args:
            df (pd.DataFrame): 분석할 데이터프레임
            text_column (str): 텍스트가 있는 컬럼명
            date_column (str): 날짜가 있는 컬럼명

        Returns:
            Tuple[pd.DataFrame, Dict[str, List[float]], Dict[str, float]]: 
                - 분석 결과가 추가된 데이터프레임
                - 날짜별 감정 점수 리스트
                - 날짜별 평균 감정 점수
        """
        sentiments = []
        prob_list = []

        logger.info("Starting sentiment analysis on dataframe")
        for text in tqdm(df[text_column].tolist(), desc="Stride 기반 감정 예측 중"):
            pred_class, prob = self.predict_sentiment(text)
            sentiments.append(pred_class)
            prob_list.append(prob)

        # 컬럼명을 더 명확하게 수정
        df["raw_sentiment_label"] = sentiments  # 원본 라벨 (0, 1, 2)
        df["sentiment_probabilities"] = prob_list  # [부정, 중립, 긍정] 확률
        df["sentiment_label"] = df["raw_sentiment_label"].map(self.map_label)  # 변환된 라벨 (-1, 0, 1)
        df["sentiment_score"] = df["sentiment_probabilities"].apply(self.weighted_score)  # 가중 감정 점수
        df.drop(columns="raw_sentiment_label", inplace=True)  # 임시 컬럼 삭제

        # 날짜별 감정 점수 계산
        sentiment_scores = defaultdict(list)
        for date, score in zip(df[date_column], df["sentiment_score"]):
            date_str = date.strftime("%Y-%m-%d")
            sentiment_scores[date_str].append(score)

        # 날짜별 평균 감정 점수 계산
        sentiment_scores_avg = {
            date: float(np.mean(scores)) for date, scores in sentiment_scores.items()
        }

        logger.info(f"Analysis completed. Processed {len(df)} texts")
        return df, sentiment_scores, sentiment_scores_avg

if __name__ == "__main__":
    df = pd.read_csv("data/global_economy/raw_news/2023/news_content_2023-01.csv")

    analyzer = NewsSentimentAnalyzer(model_path="views/text_views/model/kcbert.pt")
    df, sentiment_scores, sentiment_scores_avg = analyzer.analyze_dataframe(df)