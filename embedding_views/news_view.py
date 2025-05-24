from sentence_transformers import SentenceTransformer
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime

class TextViewEmbedder:
    """
    뉴스 데이터를 SBERT로 임베딩하여 날짜별로 평균 임베딩 벡터를 생성하는 클래스
    """
    def __init__(self, model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2'):
        """
        Args:
            model_name (str): 사용할 SBERT 모델 이름
        """
        self.model = SentenceTransformer(model_name)
        self.date_embeddings: Dict[str, np.ndarray] = {}  # 날짜별 임베딩 벡터 저장
        self.embedding_dim = self.model.get_sentence_embedding_dimension()  # SBERT 모델의 임베딩 차원
        
    def fit(self, df: pd.DataFrame) -> None:
        """
        DataFrame에서 뉴스 데이터를 읽어 날짜별로 임베딩 벡터를 생성
        
        Args:
            df (pd.DataFrame): 'date'와 'content' 컬럼을 포함한 DataFrame
        """
        # 1. 날짜별로 데이터 그룹화
        grouped = df.groupby('date')
        
        # 2. 각 날짜별로 임베딩 생성
        for date, group in grouped:
            # 해당 날짜의 모든 뉴스 본문을 리스트로 수집
            texts = group['content'].tolist()
            
            # SBERT로 임베딩 (배치 처리)
            embeddings = self.model.encode(texts, show_progress_bar=True)
            
            # 평균 임베딩 벡터 계산
            avg_embedding = np.mean(embeddings, axis=0)
            
            # 날짜별 임베딩 저장
            self.date_embeddings[date] = avg_embedding
    
    def get_embeddings(self, start_date: Optional[datetime] = None, 
                      end_date: Optional[datetime] = None) -> Dict[str, np.ndarray]:
        """
        특정 기간의 임베딩 벡터들을 반환
        
        Args:
            start_date (datetime, optional): 시작 날짜
            end_date (datetime, optional): 종료 날짜
            
        Returns:
            Dict[str, np.ndarray]: 날짜별 임베딩 벡터 딕셔너리
        """
        if start_date is None and end_date is None:
            return self.date_embeddings
            
        filtered_embeddings = {}
        for date, embedding in self.date_embeddings.items():
            if start_date and date < start_date:
                continue
            if end_date and date > end_date:
                continue
            filtered_embeddings[date] = embedding
            
        return filtered_embeddings
    
    def get_embedding_dimension(self) -> int:
        """
        임베딩 벡터의 차원을 반환
        """
        return self.embedding_dim

    def get_window_embeddings(self, 
                            start_date: datetime,
                            window_size: int,
                            target_dates: List[datetime]) -> np.ndarray:
        """
        특정 날짜의 윈도우 임베딩을 반환
        Args:
            start_date: 윈도우 시작 날짜
            window_size: 윈도우 크기
            target_dates: 주가 데이터의 날짜 리스트
        Returns:
            np.ndarray: 윈도우 임베딩 벡터
        """
        # 윈도우 기간의 임베딩 벡터들을 수집
        window_embeddings = []
        for i in range(window_size):
            current_date = start_date - pd.Timedelta(days=i)
            if current_date in self.date_embeddings:
                window_embeddings.append(self.date_embeddings[current_date])
            else:
                # 임베딩이 없는 날짜는 0 벡터로 채움
                window_embeddings.append(np.zeros(self.embedding_dim))
                
        return np.array(window_embeddings)

    def save_embeddings(self, path: str) -> None:
        """임베딩 저장"""
        np.save(path, self.date_embeddings)

    def load_embeddings(self, path: str) -> None:
        """임베딩 로드"""
        self.date_embeddings = np.load(path, allow_pickle=True).item()
