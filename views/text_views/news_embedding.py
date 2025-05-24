from sentence_transformers import SentenceTransformer
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime

class NewsEmbedder:
    def __init__(self, model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2'):
        self.model = SentenceTransformer(model_name)
        self.date_embeddings: Dict[str, np.ndarray] = {}  # 날짜별 임베딩 벡터 저장
        self.embedding_dim = self.model.get_sentence_embedding_dimension()  # SBERT 모델의 임베딩 차원
        
    def fit(self, df: pd.DataFrame) -> None:
        """
        DataFrame에서 뉴스 데이터를 읽어 날짜별로 임베딩 벡터를 생성
        
        Args:
            df (pd.DataFrame): date,url,title,content 컬럼을 포함한 DataFrame
        """
        print('Fitting News Embeddings...')

        df = df[['date', 'content']]
        
        # 날짜별로 그룹화
        grouped = df.groupby('date')
        
        # 각 날짜별로 임베딩 생성
        for date, data in grouped:
            texts = data['content'].tolist()
            
            # 임베딩
            embeddings = self.model.encode(texts, show_progress_bar=True)
            
            # 단순 평균 임베딩
            # [TODO] Weighted Mean Pooling 적용
            avg_embedding = np.mean(embeddings, axis=0)
            
            # 날짜별 임베딩 저장
            self.date_embeddings[date] = avg_embedding

            # for test
            break
    
    def get_embeddings(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict[str, np.ndarray]:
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
    
    # 임베딩 벡터 차원 수 반환
    def get_embedding_dimension(self) -> int:
        return self.embedding_dim

    # 임베딩 저장
    def save_embeddings(self, path: str) -> None:
        np.save(path, self.date_embeddings)

    # 임베딩 로드
    def load_embeddings(self, path: str) -> None:
        self.date_embeddings = np.load(path, allow_pickle=True).item()

if __name__ == "__main__":
    df = pd.read_csv('data/global_economy/2023_news/news_content_2023-01.csv')

    embedder = NewsEmbedder()
    embedder.fit(df)
    embedder.save_embeddings('data/embeddings/global_economy/2023_news/news_embeddings_2023-01.npy')